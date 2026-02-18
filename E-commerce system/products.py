from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from storage import load_json, save_json


PRODUCTS_FILE = "products.json"


@dataclass
class Product:
    product_id: str
    name: str
    price: float
    stock: int


class ProductCatalog:
    """
    Manages products and stock.

    Data format (products.json): list of dicts
    [
      {"product_id": "P1001", "name": "...", "price": 9.99, "stock": 30, "description": "..."}
    ]
    """

    def __init__(self) -> None:
        self._products: List[Dict] = load_json(PRODUCTS_FILE, default=[])
        if not isinstance(self._products, list):
            self._products = []

        # Seed with a small default catalog if empty (makes demo easier)
        if len(self._products) == 0:
            self._products = [
                {"product_id": "P1001", "name": "USB-C Cable", "price": 9.99, "stock": 30, "description": "1m braided cable"},
                {"product_id": "P1002", "name": "Wireless Mouse", "price": 19.99, "stock": 15, "description": "2.4GHz ergonomic mouse"},
                {"product_id": "P1003", "name": "Laptop Stand", "price": 24.50, "stock": 10, "description": "Adjustable aluminum stand"},
                {"product_id": "P1004", "name": "Notebook", "price": 3.20, "stock": 50, "description": "A5 grid notebook"},
            ]
            self._save()

    def _save(self) -> None:
        save_json(PRODUCTS_FILE, self._products)

    def list_all(self) -> List[Dict]:
        return sorted(self._products, key=lambda x: x.get("product_id", ""))

    def get(self, product_id: str) -> Optional[Dict]:
        for p in self._products:
            if p.get("product_id") == product_id:
                return p
        return None

    def search_by_name(self, keyword: str) -> List[Dict]:
        kw = keyword.strip().lower()
        if not kw:
            return []
        matches = []
        for p in self._products:
            name = str(p.get("name", "")).lower()
            if kw in name:
                matches.append(p)
        return sorted(matches, key=lambda x: x.get("product_id", ""))

    @staticmethod
    def validate_qty(qty: int) -> Tuple[bool, str]:
        if qty <= 0:
            return False, "Quantity must be greater than 0."
        return True, ""

    def can_purchase(self, product_id: str, qty: int) -> Tuple[bool, str]:
        ok, msg = self.validate_qty(qty)
        if not ok:
            return False, msg

        p = self.get(product_id)
        if p is None:
            return False, "Product not found."

        stock = int(p.get("stock", 0))
        if qty > stock:
            return False, f"Not enough stock. Available: {stock}"
        return True, ""

    def deduct_stock(self, product_id: str, qty: int) -> Tuple[bool, str]:
        p = self.get(product_id)
        if p is None:
            return False, "Product not found."

        stock = int(p.get("stock", 0))
        if qty > stock:
            return False, f"Not enough stock. Available: {stock}"

        p["stock"] = stock - qty
        self._save()
        return True, ""

    def upsert_product(self, product_id: str, name: str, price: float, stock: int, description: str = "") -> Tuple[bool, str]:
        product_id = product_id.strip()
        name = name.strip()
        if not product_id or not name:
            return False, "Product ID and name cannot be empty."
        if price < 0:
            return False, "Price cannot be negative."
        if stock < 0:
            return False, "Stock cannot be negative."

        existing = self.get(product_id)
        if existing:
            existing["name"] = name
            existing["price"] = float(price)
            existing["stock"] = int(stock)
            existing["description"] = description.strip()
            self._save()
            return True, "Product updated."
        else:
            self._products.append(
                {
                    "product_id": product_id,
                    "name": name,
                    "price": float(price),
                    "stock": int(stock),
                    "description": description.strip(),
                }
            )
            self._save()
            return True, "Product added."
