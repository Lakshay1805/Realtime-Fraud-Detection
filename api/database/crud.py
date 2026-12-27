from datetime import datetime, timezone
import time

from api.database.models import Transaction


# 1. Insert a new transaction
def create_transaction(db, transaction_data):

    db_transaction = Transaction(**transaction_data)

    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)

    return db_transaction


# 2. Retrieve transaction using event_id
def get_transaction(db, event_id):

    return (
        db.query(Transaction)
        .filter(Transaction.event_id == event_id)
        .first()
    )


# 3. Update prediction details

def update_transaction_prediction(
    db,
    event_id,
    prediction,
    fraud_probability,
    model_version,
    commit_metric=None,
    refresh_metric=None
):

    transaction = get_transaction(db, event_id)

    if transaction is None:
        return None

    transaction.prediction = prediction
    transaction.fraud_probability = fraud_probability
    transaction.model_version = model_version
    transaction.status = "completed"


    transaction.predicted_at = datetime.now(timezone.utc)

    # NEW: Measure PostgreSQL commit duration
    commit_start = time.perf_counter()

    db.commit()

    if commit_metric is not None:
        commit_metric.observe(
            time.perf_counter() - commit_start
        )

    # NEW: Measure ORM refresh duration
    refresh_start = time.perf_counter()

    db.refresh(transaction)

    if refresh_metric is not None:
        refresh_metric.observe(
            time.perf_counter() - refresh_start
        )

    return transaction


def bulk_update_transaction_predictions(
    db,
    predictions: list[dict],
    commit_metric=None,
):
    predicted_at = datetime.now(timezone.utc)

    event_ids = [
        prediction["event_id"]
        for prediction in predictions
    ]

    # 1. Fetch all matching transactions in one query
    rows = (
        db.query(Transaction)
        .filter(Transaction.event_id.in_(event_ids))
        .all()
    )

    row_map = {
        row.event_id: row
        for row in rows
    }

    # 2. Make sure every prediction has a matching transaction
    missing_ids = [
        event_id
        for event_id in event_ids
        if event_id not in row_map
    ]

    if missing_ids:
        raise RuntimeError(
            f"{len(missing_ids)} transaction(s) not found in database"
        )

    # 3. Update ORM objects in memory
    end_to_end_latencies = []

    for prediction in predictions:

        row = row_map[prediction["event_id"]]

        row.prediction = prediction["prediction"]
        row.fraud_probability = prediction["fraud_probability"]
        row.model_version = prediction["model_version"]
        row.predicted_at = predicted_at
        row.status = "completed"

        # Calculate before commit to avoid post-commit ORM refreshes.
        latency = (
            predicted_at - row.created_at
        ).total_seconds()

        end_to_end_latencies.append(latency)

    # 4. One database commit for the entire batch
    commit_start = time.perf_counter()

    db.commit()

    if commit_metric is not None:
        commit_metric.observe(
            time.perf_counter() - commit_start
        )

    return end_to_end_latencies