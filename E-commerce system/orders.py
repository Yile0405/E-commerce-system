from __future__ import annotations

import datetime as _dt
from pathlib import Path
from typing import Dict, List, Tuple

from storage import load_json, save_json


ORDERS_FILE = "orders.json"
BASE_DIR = Path(__file__).resolve().parent
RECEIPTS_DIR = BASE_DIR / "receipts"


class OrderManager:
    """
    Order history and receipt export.

    Data format (orders.json): list of dicts
    [
      {
        "order_id": "O0001",
        "username": "alice",
        "items": [{"product_id":"P1002","name":"Wireless Mouse","qty":1,"unit_price":19.99}],
        "total": 19.99,
        "timestamp": "2026-02-10 18:12:44"
      }
    ]
    """

    def __init__(self) -> None:
        self._orders: List[Dict] = load_json(ORDERS_FILE, default=[])
        if not isinstance(self._orders, list):
            self._orders = []
        RECEIPTS_DIR.mkdir(parents=True, exist_ok=True)

    def _save(self) -> None:
        save_json(ORDERS_FILE, self._orders)

    def _next_order_id(self) -> str:
        max_num = 0
        for o in self._orders:
            oid = str(o.get("order_id", ""))
            if oid.startswith("O") and oid[1:].isdigit():
                max_num = max(max_num, int(oid[1:]))
        return f"O{max_num + 1:04d}"

    def list_for_user(self, username: str) -> List[Dict]:
        return [o for o in self._orders if o.get("username") == username]

    def export_receipt(self, order: Dict) -> Path:
        oid = order["order_id"]
        path = RECEIPTS_DIR / f"{oid}.txt"

        lines = []
        lines.append(f"Order ID: {oid}")
        lines.append(f"Username: {order['username']}")
        lines.append(f"Timestamp: {order['timestamp']}")
        lines.append("")
        lines.append("Items:")
        total = 0.0
        for it in order["items"]:
            name = it["name"]
            qty = int(it["qty"])
            unit = float(it["unit_price"])
            subtotal = qty * unit
            total += subtotal
            lines.append(f"- {name} | qty={qty} | unit={unit:.2f} | subtotal={subtotal:.2f}")
        lines.append("")
        lines.append(f"TOTAL: {total:.2f}")

        path.write_text("\n".join(lines), encoding="utf-8")
        return path

    def checkout(self, username: str, cart_items: Dict[str, int], product_catalog) -> Tuple[bool, str, Dict]:
        """
        cart_items: dict(product_id -> qty)
        product_catalog: ProductCatalog instance (duck-typed)
        """
        if not cart_items:
            return False, "Your cart is empty.", {}

        # 1) Re-validate all stock
        detailed_items = []
        total = 0.0

        for pid, qty in cart_items.items():
            p = product_catalog.get(pid)
            if p is None:
                return False, f"Product {pid} no longer exists.", {}
            stock = int(p.get("stock", 0))
            if qty > stock:
                return False, f"Not enough stock for {p.get('name','(unknown)')}. Available: {stock}, in cart: {qty}", {}

            unit_price = float(p.get("price", 0.0))
            total += unit_price * int(qty)
            detailed_items.append(
                {"product_id": pid, "name": p.get("name", ""), "qty": int(qty), "unit_price": unit_price}
            )

        # 2) Deduct stock (after validation)
        for it in detailed_items:
            ok, msg = product_catalog.deduct_stock(it["product_id"], it["qty"])
            if not ok:
                # Very rare here, but keep safe
                return False, msg, {}

        # 3) Create order record
        order_id = self._next_order_id()
        timestamp = _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        order = {
            "order_id": order_id,
            "username": username,
            "items": detailed_items,
            "total": round(total, 2),
            "timestamp": timestamp,
        }
        self._orders.append(order)
        self._save()

        # 4) Export receipt to text file
        self.export_receipt(order)

        return True, f"Checkout successful! Order ID: {order_id}", order
