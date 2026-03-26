"""
Business logic services - contains intentional bugs for demo purposes
Each bug class represents a real-world scenario the triage agent must handle
"""

import uuid
import random
import time
import logging
from app.logger import setup_logger

logger = setup_logger("services")


class UserService:
    def __init__(self, db):
        self.db = db

    def authenticate(self, user_id: str, password: str) -> dict:
        logger.debug(f"Fetching user record for userId={user_id}")
        user = self.db.get_user(user_id)

        if not user:
            logger.warning(f"User not found: userId={user_id}")
            raise ValueError(f"User {user_id} not found")

        # BUG: user_003 missing 'email' field - raises KeyError
        email = user["email"]  # <-- KeyError for user_003

        # BUG: user_004 has None password_hash - TypeError on comparison
        if user["password_hash"] != password:
            logger.warning(f"Invalid password for userId={user_id}")
            raise PermissionError("Invalid credentials")

        token = str(uuid.uuid4())
        logger.debug(f"Token generated for userId={user_id} email={email}")
        return {"token": token, "email": email}


class OrderService:
    def __init__(self, db):
        self.db = db

    def create(self, user_id: str, items: list) -> dict:
        if not items:
            raise ValueError("Order must contain at least one item")

        total = 0.0
        validated_items = []

        for item in items:
            product_id = item.get("productId")
            qty = item.get("quantity", 1)
            product = self.db.get_product(product_id)

            if not product:
                logger.error(f"Product not found: productId={product_id} userId={user_id}")
                raise ValueError(f"Product {product_id} does not exist")

            if product["stock"] < qty:
                # BUG-style scenario: out-of-stock not properly handled upstream
                logger.warning(
                    f"Insufficient stock: productId={product_id} "
                    f"requested={qty} available={product['stock']} userId={user_id}"
                )
                raise ValueError(f"Insufficient stock for {product['name']}")

            line_total = product["price"] * qty
            total += line_total
            validated_items.append({
                "productId": product_id,
                "name": product["name"],
                "quantity": qty,
                "unitPrice": product["price"],
                "lineTotal": line_total,
            })

        order = {
            "id": f"ORD-{str(uuid.uuid4())[:8].upper()}",
            "userId": user_id,
            "items": validated_items,
            "total": round(total, 2),
            "status": "pending",
        }

        return self.db.save_order(order)


class PaymentService:
    def __init__(self, db):
        self.db = db

    def charge(self, order_id: str, user_id: str, amount: float) -> dict:
        logger.debug(f"Initiating charge orderId={order_id} amount={amount}")

        # Simulate intermittent payment gateway timeout (30% of the time)
        if random.random() < 0.3:
            logger.error(
                f"Payment gateway TIMEOUT after 30s orderId={order_id} "
                f"userId={user_id} amount={amount}"
            )
            raise TimeoutError("Payment gateway did not respond within 30 seconds")

        # Simulate NullPointerEquivalent: None amount passed
        if amount is None:
            logger.critical(
                f"NULL amount received in payment orderId={order_id} userId={user_id}"
            )
            raise TypeError("Payment amount cannot be None")

        if amount <= 0:
            raise ValueError(f"Invalid payment amount: {amount}")

        time.sleep(0.1)  # Simulate network call

        transaction = {
            "transactionId": f"TXN-{str(uuid.uuid4())[:8].upper()}",
            "orderId": order_id,
            "userId": user_id,
            "amount": amount,
            "status": "success",
            "gateway": "stripe-mock",
        }

        logger.info(
            f"Payment processed transactionId={transaction['transactionId']} "
            f"orderId={order_id} amount={amount}"
        )

        return self.db.save_payment(transaction)
