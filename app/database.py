"""Simple in-memory fake database used by the demo app and tests.

Provides a `FakeDB` with users, products, and simple save/get methods used by
`app.services`. This is intentionally minimal — it exists so the demo app can
run without external dependencies.
"""
from __future__ import annotations

import time
from typing import Dict, Any, Optional


class FakeDB:
    def __init__(self) -> None:
        # seed some users and products
        self.users: Dict[str, Dict[str, Any]] = {
            "user_001": {"email": "alice@example.com", "password_hash": "pass1"},
            "user_002": {"email": "bob@example.com", "password_hash": "pass2"},
            # user_003 intentionally missing 'email' to simulate a KeyError in demo
            "user_003": {"password_hash": "pass3"},
            # user_004 has None password_hash to simulate a TypeError when comparing
            "user_004": {"email": "eve@example.com", "password_hash": None},
        }

        self.products: Dict[str, Dict[str, Any]] = {
            "prod_001": {"name": "Widget", "price": 9.99, "stock": 10},
            "prod_002": {"name": "Gadget", "price": 19.99, "stock": 0},
        }

        self.orders: Dict[str, Dict[str, Any]] = {}
        self.payments: Dict[str, Dict[str, Any]] = {}

    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        return self.users.get(user_id)

    def get_product(self, product_id: str) -> Optional[Dict[str, Any]]:
        return self.products.get(product_id)

    def save_order(self, order: Dict[str, Any]) -> Dict[str, Any]:
        # store by id and add created timestamp
        order = dict(order)
        order.setdefault("created_at", time.time())
        self.orders[order["id"]] = order
        return order

    def save_payment(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        txn = dict(transaction)
        txn.setdefault("created_at", time.time())
        self.payments[txn["transactionId"]] = txn
        return txn


__all__ = ["FakeDB"]
