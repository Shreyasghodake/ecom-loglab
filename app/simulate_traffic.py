"""
simulate_traffic.py
Generates realistic log traffic including errors, warnings, and normal flow
Run this to populate your logs before demoing the triage agent
"""

import requests
import random
import time
import json
import logging
from datetime import datetime

BASE_URL = "http://localhost:5000"

# Test scenarios - mix of good and bad requests
LOGIN_SCENARIOS = [
    {"user_id": "user_001", "password": "abc123"},   # success
    {"user_id": "user_002", "password": "xyz789"},   # success
    {"user_id": "user_003", "password": "pass111"},  # KeyError - missing email
    {"user_id": "user_004", "password": "pass222"},  # None hash comparison
    {"user_id": "user_999", "password": "hacker"},   # user not found
]

ORDER_SCENARIOS = [
    # Valid order
    {"userId": "user_001", "items": [{"productId": "prod_001", "quantity": 1}]},
    # Out of stock
    {"userId": "user_002", "items": [{"productId": "prod_002", "quantity": 2}]},
    # Product doesn't exist
    {"userId": "user_001", "items": [{"productId": "prod_999", "quantity": 1}]},
    # Empty items
    {"userId": "user_001", "items": []},
]

PAYMENT_SCENARIOS = [
    {"orderId": "ORD-ABCD1234", "userId": "user_001", "amount": 999.99},  # may timeout
    {"orderId": "ORD-EFGH5678", "userId": "user_002", "amount": 149.99},
    {"orderId": "ORD-NULL0000", "userId": "user_003", "amount": None},     # null amount
    {"orderId": "ORD-NEG00001", "userId": "user_001", "amount": -10.00},   # negative amount
]


def simulate(n_requests=50):
    print(f"\n{'='*50}")
    print(f"Starting traffic simulation: {n_requests} requests")
    print(f"Timestamp: {datetime.utcnow().isoformat()}Z")
    print(f"{'='*50}\n")

    for i in range(n_requests):
        endpoint = random.choice(["login", "order", "payment"])

        try:
            if endpoint == "login":
                scenario = random.choice(LOGIN_SCENARIOS)
                r = requests.post(
                    f"{BASE_URL}/api/login",
                    json={"user_id": scenario["user_id"], "password": scenario["password"]},
                    timeout=5
                )
                print(f"[{i+1}] LOGIN  user={scenario['user_id']} → {r.status_code}")

            elif endpoint == "order":
                scenario = random.choice(ORDER_SCENARIOS)
                r = requests.post(f"{BASE_URL}/api/orders", json=scenario, timeout=5)
                print(f"[{i+1}] ORDER  user={scenario['userId']} → {r.status_code}")

            elif endpoint == "payment":
                scenario = random.choice(PAYMENT_SCENARIOS)
                r = requests.post(f"{BASE_URL}/api/payments", json=scenario, timeout=10)
                print(f"[{i+1}] PAY    order={scenario['orderId']} → {r.status_code}")

        except requests.exceptions.ConnectionError:
            print(f"[{i+1}] ⚠️  Server not running. Start with: python -m app.main")
            break
        except Exception as e:
            print(f"[{i+1}] Error: {e}")

        time.sleep(random.uniform(0.1, 0.5))

    print(f"\n✅ Simulation complete. Check logs/app.log and logs/errors.log")


if __name__ == "__main__":
    simulate(n_requests=100)
