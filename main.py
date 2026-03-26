"""
E-Commerce API - Demo app for Automated Bug Triage Agent
Intentionally contains buggy paths to generate realistic error logs
"""

import logging
import traceback
import uuid
import random
import time
from datetime import datetime
from flask import Flask, request, jsonify
from app.logger import setup_logger
from app.database import FakeDB
from app.services import UserService, OrderService, PaymentService

app = Flask(__name__)
logger = setup_logger("main")
db = FakeDB()

user_service = UserService(db)
order_service = OrderService(db)
payment_service = PaymentService(db)


@app.route("/health")
def health():
    return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat()})


@app.route("/api/login", methods=["POST"])
def login():
    request_id = str(uuid.uuid4())[:8]
    data = request.get_json()
    user_id = data.get("user_id")
    password = data.get("password")

    logger.info(f"[{request_id}] Login attempt for userId={user_id}")

    try:
        user = user_service.authenticate(user_id, password)
        logger.info(f"[{request_id}] Login successful for userId={user_id}")
        return jsonify({"token": user["token"], "userId": user_id})

    except KeyError as e:
        logger.error(
            f"[{request_id}] Login failed - KeyError: missing field {e} "
            f"for userId={user_id}",
            exc_info=True
        )
        return jsonify({"error": "Login failed", "requestId": request_id}), 500

    except Exception as e:
        logger.critical(
            f"[{request_id}] Unexpected error during login for userId={user_id}: {e}",
            exc_info=True
        )
        return jsonify({"error": "Internal server error", "requestId": request_id}), 500


@app.route("/api/orders", methods=["POST"])
def create_order():
    request_id = str(uuid.uuid4())[:8]
    data = request.get_json()
    user_id = data.get("userId")
    items = data.get("items", [])

    logger.info(f"[{request_id}] Creating order for userId={user_id}, items={len(items)}")

    try:
        order = order_service.create(user_id, items)
        logger.info(f"[{request_id}] Order created orderId={order['id']} for userId={user_id}")
        return jsonify(order), 201

    except ValueError as e:
        logger.warning(
            f"[{request_id}] Order validation failed for userId={user_id}: {e}"
        )
        return jsonify({"error": str(e)}), 400

    except Exception as e:
        logger.error(
            f"[{request_id}] Order creation failed for userId={user_id}: {e}",
            exc_info=True
        )
        return jsonify({"error": "Order failed", "requestId": request_id}), 500


@app.route("/api/payments", methods=["POST"])
def process_payment():
    request_id = str(uuid.uuid4())[:8]
    data = request.get_json()
    order_id = data.get("orderId")
    user_id = data.get("userId")
    amount = data.get("amount")

    logger.info(
        f"[{request_id}] Payment initiated orderId={order_id} "
        f"userId={user_id} amount={amount}"
    )

    try:
        result = payment_service.charge(order_id, user_id, amount)
        logger.info(
            f"[{request_id}] Payment successful orderId={order_id} "
            f"transactionId={result['transactionId']}"
        )
        return jsonify(result)

    except TimeoutError as e:
        logger.error(
            f"[{request_id}] Payment gateway TIMEOUT orderId={order_id} "
            f"userId={user_id} after 30s: {e}"
        )
        return jsonify({"error": "Payment timeout", "requestId": request_id}), 504

    except Exception as e:
        logger.critical(
            f"[{request_id}] PAYMENT FAILURE orderId={order_id} "
            f"userId={user_id} amount={amount}: {e}",
            exc_info=True
        )
        return jsonify({"error": "Payment failed", "requestId": request_id}), 500


if __name__ == "__main__":
    app.run(debug=False, port=5000)
