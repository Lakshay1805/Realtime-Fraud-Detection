import atexit
import json
import time

from confluent_kafka import Producer
from kafka.config import (
    BOOTSTRAP_SERVER,
    BATCH_SIZE,
    LINGER_MS,
    COMPRESSION_TYPE,
    QUEUE_BUFFERING_MAX_KB,
    ACKS,
)

config = {
    "bootstrap.servers": BOOTSTRAP_SERVER,
    "batch.size": BATCH_SIZE,
    "acks": ACKS,
    "linger.ms": LINGER_MS,
    "compression.type": COMPRESSION_TYPE,
    "queue.buffering.max.kbytes": QUEUE_BUFFERING_MAX_KB
}

producer = Producer(config)
atexit.register(producer.flush)

def warmup_producer():
    """Establish broker TCP connection & cache metadata at startup."""
    producer.list_topics(timeout=5.0)

def publish_message(topic, message, latency_metric=None):
    payload = dict(message)
    payload["published_at"] = time.time()

    start = time.perf_counter()

    def delivery_callback(err, msg):
        if err is not None:
            # Log or increment error metric / route to fallback
            print(f"Kafka delivery failed for {topic}: {err}")
        elif latency_metric is not None:
            latency_metric.observe(time.perf_counter() - start)

    while True:
        try:
            producer.produce(
                topic=topic,
                value=json.dumps(payload).encode("utf-8"),
                on_delivery=delivery_callback,
            )
            break
        except BufferError:
            producer.poll(0.01)

    # Trigger callbacks for already-completed deliveries without blocking
    producer.poll(0)
    return True


def publish_messages_batch(
    topic: str,
    messages: list[dict],
    latency_metric=None,
    flush_timeout: float = 10.0,
):
    if not messages:
        return True

    delivery_errors = []
    delivery_latencies = []
    callback_count = 0

    def delivery_callback(err, msg, enqueue_time):
        nonlocal callback_count

        callback_count += 1

        if err is not None:
            delivery_errors.append(str(err))
        else:
            delivery_latencies.append(
                time.perf_counter() - enqueue_time
            )

    for message in messages:
        payload = dict(message)
        payload["published_at"] = time.time()

        enqueue_time = time.perf_counter()

        while True:
            try:
                producer.produce(
                    topic=topic,
                    value=json.dumps(payload).encode("utf-8"),
                    on_delivery=lambda err, msg, start=enqueue_time:
                        delivery_callback(err, msg, start),
                )
                break

            except BufferError:
                producer.poll(0.1)

    remaining = producer.flush(flush_timeout)

    if remaining > 0:
        raise TimeoutError(
            f"{remaining} message(s) were not delivered to {topic}"
        )

    if delivery_errors:
        raise RuntimeError(
            f"Kafka delivery failed: {delivery_errors[:5]}"
        )

    if callback_count != len(messages):
        raise RuntimeError(
            f"Expected {len(messages)} delivery callbacks, "
            f"received {callback_count}"
        )

    if latency_metric is not None:
        for latency in delivery_latencies:
            latency_metric.observe(latency)

    return True