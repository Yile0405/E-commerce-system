from __future__ import annotations

import sys
from typing import Dict, List, Optional, Tuple

from cart import CartManager
from orders import OrderManager
from products import ProductCatalog
from users import UserManager


def clear_screen() -> None:
    # Keep it simple & cross-platform: just print newlines
    print("\n" * 3)


def prompt_choice(prompt: str, valid: List[str]) -> str:
    while True:
        choice = input(prompt).strip()
        if choice in valid:
            return choice
        print("Invalid choice. Try again.")


def prompt_int(prompt: str, min_val: Optional[int] = None, max_val: Optional[int] = None) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            n = int(raw)
        except ValueError:
            print("Please enter a valid integer.")
            continue
        if min_val is not None and n < min_val:
            print(f"Value must be >= {min_val}.")
            continue
        if max_val is not None and n > max_val:
            print(f"Value must be <= {max_val}.")
            continue
        return n


def money(x: float) -> str:
    return f"{x:.2f}"


def show_products(products: List[Dict]) -> None:
    if not products:
        print("(No products found.)")
        return
    print("-" * 60)
    print(f"{'ID':<8} {'Name':<25} {'Price':>10} {'Stock':>8}")
    print("-" * 60)
    for p in products:
        pid = p.get("product_id", "")
        name = p.get("name", "")
        price = float(p.get("price", 0))
        stock = int(p.get("stock", 0))
        print(f"{pid:<8} {name:<25} {money(price):>10} {stock:>8}")
    print("-" * 60)


def show_product_details(p: Dict) -> None:
    print("-" * 60)
    print(f"Product ID: {p.get('product_id','')}")
    print(f"Name      : {p.get('name','')}")
    print(f"Price     : {money(float(p.get('price',0)))}")
    print(f"Stock     : {int(p.get('stock',0))}")
    desc = p.get("description", "")
    if desc:
        print(f"Desc      : {desc}")
    print("-" * 60)


def view_cart(username: str, cart_mgr: CartManager, catalog: ProductCatalog) -> Tuple[Dict[str, int], float]:
    cart = cart_mgr.get_cart(username)
    if not cart:
        print("(Your cart is empty.)")
        return {}, 0.0

    print("-" * 70)
    print(f"{'Product':<28} {'Qty':>5} {'Unit':>10} {'Subtotal':>12}")
    print("-" * 70)
    total = 0.0
    for pid, qty in cart.items():
        p = catalog.get(pid)
        if p is None:
            name = f"{pid} (missing)"
            unit = 0.0
        else:
            name = p.get("name", pid)
            unit = float(p.get("price", 0.0))
        subtotal = unit * int(qty)
        total += subtotal
        print(f"{name:<28} {int(qty):>5} {money(unit):>10} {money(subtotal):>12}")
    print("-" * 70)
    print(f"{'TOTAL':>55} {money(total):>12}")
    print("-" * 70)
    return cart, total


def browse_products(username: str, cart_mgr: CartManager, catalog: ProductCatalog) -> None:
    while True:
        clear_screen()
        products = catalog.list_all()
        show_products(products)
        print("Options: ")
        print("1) View product details")
        print("2) Add product to cart")
        print("0) Back")
        choice = prompt_choice("Choose: ", ["1", "2", "0"])

        if choice == "0":
            return

        if choice == "1":
            pid = input("Enter product ID: ").strip()
            p = catalog.get(pid)
            if p is None:
                print("Product not found.")
                input("Press Enter...")
                continue
            show_product_details(p)
            input("Press Enter...")

        if choice == "2":
            pid = input("Enter product ID: ").strip()
            p = catalog.get(pid)
            if p is None:
                print("Product not found.")
                input("Press Enter...")
                continue
            stock = int(p.get("stock", 0))
            qty = prompt_int(f"Quantity (1-{stock}): ", min_val=1, max_val=max(stock, 1))
            ok, msg = cart_mgr.add_item(username, pid, qty, available_stock=stock)
            print(msg)
            input("Press Enter...")


def search_products(username: str, cart_mgr: CartManager, catalog: ProductCatalog) -> None:
    while True:
        clear_screen()
        kw = input("Enter keyword to search (or empty to go back): ").strip()
        if not kw:
            return
        matches = catalog.search_by_name(kw)
        show_products(matches)
        if not matches:
            input("Press Enter...")
            continue

        print("Options: ")
        print("1) View product details")
        print("2) Add product to cart")
        print("0) New search / Back")
        choice = prompt_choice("Choose: ", ["1", "2", "0"])

        if choice == "0":
            continue

        pid = input("Enter product ID: ").strip()
        p = catalog.get(pid)
        if p is None:
            print("Product not found.")
            input("Press Enter...")
            continue

        if choice == "1":
            show_product_details(p)
            input("Press Enter...")
        else:
            stock = int(p.get("stock", 0))
            qty = prompt_int(f"Quantity (1-{stock}): ", min_val=1, max_val=max(stock, 1))
            ok, msg = cart_mgr.add_item(username, pid, qty, available_stock=stock)
            print(msg)
            input("Press Enter...")


def cart_menu(username: str, cart_mgr: CartManager, catalog: ProductCatalog) -> None:
    while True:
        clear_screen()
        cart, total = view_cart(username, cart_mgr, catalog)
        print("Options:")
        print("1) Change quantity / Remove item")
        print("0) Back")
        choice = prompt_choice("Choose: ", ["1", "0"])
        if choice == "0":
            return

        if not cart:
            input("Press Enter...")
            continue

        pid = input("Enter product ID to modify: ").strip()
        if pid not in cart:
            print("That product is not in your cart.")
            input("Press Enter...")
            continue

        p = catalog.get(pid)
        available = int(p.get("stock", 0)) if p else 0

        print("Enter new quantity (0 to remove):")
        qty = prompt_int("New qty: ", min_val=0)
        ok, msg = cart_mgr.set_quantity(username, pid, qty, available_stock=available if available > 0 else 10**9)
        print(msg)
        input("Press Enter...")


def checkout(username: str, cart_mgr: CartManager, catalog: ProductCatalog, order_mgr: OrderManager) -> None:
    clear_screen()
    cart, total = view_cart(username, cart_mgr, catalog)
    if not cart:
        input("Press Enter...")
        return

    confirm = prompt_choice("Proceed to checkout? (y/n): ", ["y", "n"])
    if confirm == "n":
        return

    ok, msg, order = order_mgr.checkout(username, cart, catalog)
    print(msg)
    if ok:
        cart_mgr.clear(username)
        print("Cart cleared.")
        print("Receipt saved to receipts/ folder.")
    input("Press Enter...")


def order_history(username: str, order_mgr: OrderManager) -> None:
    clear_screen()
    orders = order_mgr.list_for_user(username)
    if not orders:
        print("(No orders yet.)")
        input("Press Enter...")
        return

    print("-" * 70)
    print(f"{'Order ID':<10} {'Timestamp':<20} {'Total':>10} {'Items':>8}")
    print("-" * 70)
    for o in orders:
        oid = o.get("order_id", "")
        ts = o.get("timestamp", "")
        total = float(o.get("total", 0.0))
        count = len(o.get("items", []))
        print(f"{oid:<10} {ts:<20} {money(total):>10} {count:>8}")
    print("-" * 70)
    input("Press Enter...")


def admin_products(catalog: ProductCatalog) -> None:
    while True:
        clear_screen()
        print("ADMIN: Add or Update Products")
        show_products(catalog.list_all())
        print("Options:")
        print("1) Upsert product")
        print("0) Back")
        choice = prompt_choice("Choose: ", ["1", "0"])
        if choice == "0":
            return

        pid = input("Product ID (e.g., P2001): ").strip()
        name = input("Name: ").strip()

        while True:
            raw_price = input("Price (e.g., 9.99): ").strip()
            try:
                price = float(raw_price)
                break
            except ValueError:
                print("Invalid price. Try again.")

        stock = prompt_int("Stock (0+): ", min_val=0)
        desc = input("Description (optional): ").strip()

        ok, msg = catalog.upsert_product(pid, name, price, stock, desc)
        print(msg)
        input("Press Enter...")


def store_menu(username: str, is_admin: bool) -> None:
    catalog = ProductCatalog()
    cart_mgr = CartManager()
    order_mgr = OrderManager()

    while True:
        clear_screen()
        print(f"Logged in as: {username} {'(ADMIN)' if is_admin else ''}")
        print("STORE MENU")
        print("1) Browse products")
        print("2) Search products")
        print("3) View cart")
        print("4) Checkout")
        print("5) View order history")
        if is_admin:
            print("6) Admin mode (products)")
            valid = ["1", "2", "3", "4", "5", "6", "0"]
        else:
            valid = ["1", "2", "3", "4", "5", "0"]
        print("0) Logout")

        choice = prompt_choice("Choose: ", valid)

        if choice == "0":
            return
        elif choice == "1":
            browse_products(username, cart_mgr, catalog)
        elif choice == "2":
            search_products(username, cart_mgr, catalog)
        elif choice == "3":
            cart_menu(username, cart_mgr, catalog)
        elif choice == "4":
            checkout(username, cart_mgr, catalog, order_mgr)
        elif choice == "5":
            order_history(username, order_mgr)
        elif choice == "6" and is_admin:
            admin_products(catalog)


def main() -> None:
    user_mgr = UserManager()

    while True:
        clear_screen()
        print("WELCOME MENU")
        print("1) Register")
        print("2) Login")
        print("0) Exit")

        choice = prompt_choice("Choose: ", ["1", "2", "0"])
        if choice == "0":
            print("Goodbye!")
            sys.exit(0)

        if choice == "1":
            username = input("Choose a username: ").strip()
            password = input("Choose a password (min 6 chars): ").strip()
            res = user_mgr.register(username, password)
            print(res.message)
            input("Press Enter...")

        if choice == "2":
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            res = user_mgr.login(username, password)
            print(res.message)
            if res.ok and res.username:
                input("Press Enter to continue...")
                store_menu(res.username, res.is_admin)
            else:
                input("Press Enter...")


if __name__ == "__main__":
    main()
