from kafka.producer import publish_message
from api.metrics import transaction_publish_latency


def transaction_processing(data):

    publish_message(
        topic="transactions",
        message=data,
        latency_metric=transaction_publish_latency
    )

    return {
        "status": "accepted",
        "message": "Transaction sent for fraud detection"
    }