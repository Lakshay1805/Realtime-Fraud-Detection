from prometheus_client import Histogram, Counter, make_asgi_app

api_requests = Counter(
    "api_requests_total",
    "Total API requests"
)

api_errors = Counter(
    "api_errors_total",
    "Total API errors"
)

api_request_latency = Histogram(
    "api_request_latency_seconds",
    "API request processing latency"
)
sql_insert_latency = Histogram(
    "sql_insert_latency_seconds",
    "Time taken to insert in sql"
)
transaction_publish_latency = Histogram(
    "transaction_publish_latency_seconds",
    "Time taken to publish transaction to kafka"
)

metrics_app = make_asgi_app()