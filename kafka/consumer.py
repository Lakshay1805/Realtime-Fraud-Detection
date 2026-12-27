
import json
import joblib
import pandas as pd
import time
import faulthandler
faulthandler.enable()

from confluent_kafka import Consumer
import multiprocessing as mp
from prometheus_client import start_http_server

from ml.feature_engineering import live_feature_pipeline

from kafka.config import (
    BOOTSTRAP_SERVER,
    CONSUMER_GROUP_ID,
    AUTO_OFFSET_RESET,
)

from kafka.producer import publish_messages_batch

from kafka.metrics import (
    transactions_processed,
    transaction_errors,
    inference_latency,
    end_to_end_latency,
    feature_eng_latency,
    sql_update_latency,
    prediction_publish_latency,
    transaction_consumer_processing_latency,
    prediction_consumer_processing_latency,

    # NEW: Kafka queue-wait metrics
    transaction_queue_wait,
    prediction_queue_wait,

    # NEW: Kafka offset-commit metrics
    transaction_offset_commit_latency,
    prediction_offset_commit_latency,
    sql_commit_latency,
    sql_refresh_latency
)

from api.database.connection import SessionLocal
from api.database.crud import bulk_update_transaction_predictions



with open("artifacts/model.pkl", "rb") as f:
    model = joblib.load(f)

with open("artifacts/Threshold.pkl", "rb") as f:
    threshold = joblib.load(f)



def transaction_consumer():
    print("Transaction consumer: entering consume loop", flush=True)

    config = {
        "bootstrap.servers": BOOTSTRAP_SERVER,
        "group.id": CONSUMER_GROUP_ID,
        "auto.offset.reset": AUTO_OFFSET_RESET,
        "enable.auto.commit": False,
        "fetch.min.bytes": 1,
        "fetch.wait.max.ms": 5,
    }

    consumer = Consumer(config)
    consumer.subscribe(["transactions"])

    print("Transaction consumer started...")

    start_http_server(8001)

    try:
        while True:

            msgs = consumer.consume(
                num_messages=128,
                timeout=0.005,
            )
            print(f"Transaction consumer: received {len(msgs)} messages", flush=True)

            if not msgs:
                continue

            processing_start = time.perf_counter()

            try:
                now = time.time()

                valid_records = []
                event_ids = []

                # 1. Decode the batch
                for msg in msgs:

                    if msg.error():
                        raise RuntimeError(
                            f"Kafka transaction message error: {msg.error()}"
                        )

                    try:
                        transaction = json.loads(
                            msg.value().decode("utf-8")
                        )

                        event_id = transaction["event_id"]
                        published_at = transaction["published_at"]

                        transaction_queue_wait.observe(
                            now - published_at
                        )

                        model_data = {
                            key: value
                            for key, value in transaction.items()
                            if key not in ("event_id", "published_at")
                        }

                        event_ids.append(event_id)
                        valid_records.append(model_data)

                    except Exception as decode_err:
                        raise RuntimeError(
                            f"Malformed transaction message: {decode_err}"
                        ) from decode_err

                if not valid_records:
                    continue

                # 2. Batch feature engineering
                feature_start = time.perf_counter()
                print("Starting feature engineering", flush=True)
                input_df = live_feature_pipeline(
                    pd.DataFrame(valid_records)
                )
                print("Feature engineering completed", flush=True)

                feature_eng_latency.observe(
                    time.perf_counter() - feature_start
                )

                # 3. Batch model inference
                inference_start = time.perf_counter()
                print("Starting XGBoost inference", flush=True)
                probabilities = model.predict_proba(input_df)[:, 1]
                print("XGBoost inference completed", flush=True)
                inference_latency.observe(
                    time.perf_counter() - inference_start
                )

                if len(probabilities) != len(event_ids):
                    raise RuntimeError(
                        "Prediction count does not match transaction count"
                    )

                # 4. Build prediction messages
                predictions_batch = []

                for event_id, probability in zip(
                    event_ids,
                    probabilities,
                ):

                    prediction = int(probability >= threshold)

                    predictions_batch.append({
                        "event_id": event_id,
                        "fraud_probability": float(probability),
                        "prediction": prediction,
                        "threshold": float(threshold),
                        "model_version": "xgb-v1",
                    })

                # 5. Publish the entire batch and confirm delivery
                publish_messages_batch(
                    topic="predictions",
                    messages=predictions_batch,
                    latency_metric=prediction_publish_latency,
                )

                # 6. Commit input offsets only after successful delivery
                commit_start = time.perf_counter()

                consumer.commit(asynchronous=False)

                transaction_offset_commit_latency.observe(
                    time.perf_counter() - commit_start
                )

                transactions_processed.inc(len(valid_records))

                print(
                    f"Batch processed: {len(valid_records)} "
                    "predictions successfully published"
                )

            except Exception as e:
                transaction_errors.inc()
                print("Transaction batch processing error:", e)

                # Do not commit offsets here.
                # The batch will be available for reprocessing.

            finally:
                transaction_consumer_processing_latency.observe(
                    time.perf_counter() - processing_start
                )

    finally:
        consumer.close()


# =====================================================
# PREDICTION CONSUMER
# =====================================================

def prediction_consumer():

    config = {
        "bootstrap.servers": BOOTSTRAP_SERVER,
        "group.id": "prediction-storage-group",
        "auto.offset.reset": AUTO_OFFSET_RESET,
        "enable.auto.commit": False,
        "fetch.min.bytes": 1,
        "fetch.wait.max.ms": 5,
    }

    consumer = Consumer(config)
    consumer.subscribe(["predictions"])

    print("Prediction consumer started...")

    start_http_server(8002)

    try:
        while True:

            msgs = consumer.consume(
                num_messages=128,
                timeout=0.005,
            )

            if not msgs:
                continue

            processing_start = time.perf_counter()

            predictions_batch = []
            db = None

            try:
                now = time.time()

                # 1. Decode prediction messages
                for msg in msgs:

                    if msg.error():
                        raise RuntimeError(
                            f"Kafka prediction message error: {msg.error()}"
                        )

                    try:
                        prediction = json.loads(
                            msg.value().decode("utf-8")
                        )

                        prediction_queue_wait.observe(
                            now - prediction["published_at"]
                        )

                        predictions_batch.append(prediction)

                    except Exception as decode_err:
                        raise RuntimeError(
                            f"Malformed prediction message: {decode_err}"
                        ) from decode_err

                if not predictions_batch:
                    continue

                # 2. Open DB session only when there is work
                db = SessionLocal()

                # 3. Batch database update
                sql_start = time.perf_counter()

                end_latencies = bulk_update_transaction_predictions(
                    db=db,
                    predictions=predictions_batch,
                    commit_metric=sql_commit_latency,
                )

                sql_update_latency.observe(
                    time.perf_counter() - sql_start
                )

                # 4. Record end-to-end latency
                for latency in end_latencies:
                    end_to_end_latency.observe(latency)

                # 5. Commit Kafka offsets only after DB success
                commit_start = time.perf_counter()

                consumer.commit(asynchronous=False)

                prediction_offset_commit_latency.observe(
                    time.perf_counter() - commit_start
                )

                print(
                    f"Batch database updated: "
                    f"{len(predictions_batch)} rows"
                )

            except Exception as e:

                transaction_errors.inc()

                if db is not None:
                    db.rollback()

                print("Prediction storage error:", e)

                # No Kafka offset commit.
                # The batch can be processed again.

            finally:

                if db is not None:
                    db.close()

                prediction_consumer_processing_latency.observe(
                    time.perf_counter() - processing_start
                )

    finally:
        consumer.close()


# =====================================================
# START BOTH CONSUMERS
# =====================================================

if __name__ == "__main__":
    ctx = mp.get_context("spawn")
    transaction_process = ctx.Process(target=transaction_consumer)
    prediction_process = ctx.Process(target=prediction_consumer)

    transaction_process.start()
    prediction_process.start()

    print("Both consumer processes launched.", flush=True)

    transaction_process.join()
    print(
        "Transaction consumer exited with code:",
        transaction_process.exitcode,
        flush=True
    )

    prediction_process.join()
    print(
        "Prediction consumer exited with code:",
        prediction_process.exitcode,
        flush=True
    )
