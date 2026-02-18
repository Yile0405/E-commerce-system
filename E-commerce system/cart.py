from __future__ import annotations

from typing import Dict, Tuple

from storage import load_json, save_json


CARTS_FILE = "carts.json"


class CartManager:
    """
    Manages carts per user.

    Data format (carts.json): dict mapping username -> dict(product_id -> qty)
    {
      "alice": {"P1001": 2, "P1002": 1},
      "bob": {}
    }
    """

    def __init__(self) -> None:
        self._carts: Dict[str, Dict[str, int]] = load_json(CARTS_FILE, default={})
        if not isinstance(self._carts, dict):
            self._carts = {}

    def _save(self) -> None:
        save_json(CARTS_FILE, self._carts)

    def get_cart(self, username: str) -> Dict[str, int]:
        cart = self._carts.get(username)
        if not isinstance(cart, dict):
            cart = {}
            self._carts[username] = cart
            self._save()
        return cart

    def add_item(self, username: str, product_id: str, qty: int, available_stock: int) -> Tuple[bool, str]:
        if qty <= 0:
            return False, "Quantity must be greater than 0."

        cart = self.get_cart(username)
        current = int(cart.get(product_id, 0))
        if current + qty > available_stock:
            return False, f"Cannot add that many. In cart: {current}, available: {available_stock}"

        cart[product_id] = current + qty
        self._carts[username] = cart
        self._save()
        return True, "Added to cart."

    def set_quantity(self, username: str, product_id: str, qty: int, available_stock: int) -> Tuple[bool, str]:
        cart = self.get_cart(username)
        if qty <= 0:
            # Interpret <=0 as remove
            return self.remove_item(username, product_id)

        if qty > available_stock:
            return False, f"Not enough stock. Available: {available_stock}"

        cart[product_id] = int(qty)
        self._carts[username] = cart
        self._save()
        return True, "Cart updated."

    def remove_item(self, username: str, product_id: str) -> Tuple[bool, str]:
        cart = self.get_cart(username)
        if product_id in cart:
            del cart[product_id]
            self._carts[username] = cart
            self._save()
            return True, "Removed from cart."
        return False, "Item not found in cart."

    def clear(self, username: str) -> None:
        self._carts[username] = {}
        self._save()
