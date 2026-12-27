
from prometheus_client import Counter, Histogram


# =====================================================
# EXISTING METRICS: KEEP NAMES UNCHANGED
# =====================================================

transactions_processed = Counter(
    "transactions_processed_total",
    "Total transactions processed"
)

transaction_errors = Counter(
    "transaction_errors_total",
    "Total transaction processing errors"
)

inference_latency = Histogram(
    "inference_latency_seconds",
    "Time taken for model inference"
)

end_to_end_latency = Histogram(
    "transaction_end_to_end_latency_seconds",
    "Time from transaction request to prediction persistence",
    buckets=(
        0.01, 0.025, 0.05, 0.1, 0.25,
        0.5, 1, 2, 5, 10, 20, 30, 45,
        60, 90, 120
    )
)

feature_eng_latency = Histogram(
    "feature_engineering_latency_seconds",
    "Time taken to convert raw data into featured data"
)

sql_update_latency = Histogram(
    "sql_update_latency_seconds",
    "Time taken to update prediction in SQL"
)

prediction_publish_latency = Histogram(
    "prediction_publish_latency_seconds",
    "Time taken to publish prediction to Kafka"
)

transaction_consumer_processing_latency = Histogram(
    "transaction_consumer_processing_latency_seconds",
    "Total transaction consumer processing time"
)

prediction_consumer_processing_latency = Histogram(
    "prediction_consumer_processing_latency_seconds",
    "Total prediction consumer processing time"
)


# =====================================================
# NEW METRICS: KAFKA QUEUE WAIT
# =====================================================

QUEUE_WAIT_BUCKETS = (
    0.001, 0.005, 0.01, 0.025, 0.05,
    0.1, 0.25, 0.5, 1, 2, 5, 10,
    30, 60, 120
)

transaction_queue_wait = Histogram(
    "transaction_queue_wait_seconds",
    "Time transactions wait in Kafka before consumption",
    buckets=QUEUE_WAIT_BUCKETS
)

prediction_queue_wait = Histogram(
    "prediction_queue_wait_seconds",
    "Time predictions wait in Kafka before consumption",
    buckets=QUEUE_WAIT_BUCKETS
)


# =====================================================
# NEW METRICS: KAFKA OFFSET COMMIT
# =====================================================

transaction_offset_commit_latency = Histogram(
    "transaction_offset_commit_latency_seconds",
    "Time taken to commit transaction consumer offset"
)

prediction_offset_commit_latency = Histogram(
    "prediction_offset_commit_latency_seconds",
    "Time taken to commit prediction consumer offset"
)



sql_commit_latency = Histogram(
    "sql_commit_latency_seconds",
    "Time taken to commit prediction transaction in PostgreSQL"
)

sql_refresh_latency = Histogram(
    "sql_refresh_latency_seconds",
    "Time taken to refresh prediction ORM object"
)