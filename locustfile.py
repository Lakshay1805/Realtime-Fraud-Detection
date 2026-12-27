
import random
from locust import HttpUser, task, between


class FraudDetectionUser(HttpUser):
    wait_time = between(0.1, 0.5)

    @task
    def send_transaction(self):
        transaction_types = [
            "CASH_IN",
            "CASH_OUT",
            "TRANSFER",
            "DEBIT",
            "PAYMENT"
        ]

        amount = round(random.uniform(100, 100000), 2)

        payload = {
            "step": random.randint(1, 743),
            "type": random.choice(transaction_types),
            "amount": amount,
            "oldbalanceOrg": round(
                amount + random.uniform(100, 100000), 2
            ),
            "oldbalanceDest": round(
                random.uniform(0, 100000), 2
            ),
            "nameDest": f"C{random.randint(10000000, 99999999)}"
        }

        self.client.post(
            "http://127.0.0.1:8000/transactions",
            json=payload
        )
