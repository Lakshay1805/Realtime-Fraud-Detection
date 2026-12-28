
import uuid
import time

from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session

from api.database.connection import SessionLocal, get_db
from api.database.crud import (
    get_transaction,
    create_transaction as save_transaction
)
from api.schemas.transactions import Transaction
from api.services.transactions import transaction_processing
from api.services.simulation_clock import simulation_clock

from api.metrics import (
    sql_insert_latency,
    api_request_latency,
    api_requests
)

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)


@router.post("/", status_code=status.HTTP_202_ACCEPTED)
def create_transaction(transaction: Transaction):
    api_requests.inc()
    request_start = time.perf_counter()

    try:
        event_id = str(uuid.uuid4())

        data = transaction.model_dump()
        data["event_id"] = event_id
        data["step"] = simulation_clock.get_current_step()

        # Measure SQL insertion latency
        sql_start = time.perf_counter()

        with SessionLocal() as db:
            try:
                save_transaction(db, data)
            except Exception:
                db.rollback()
                raise

        sql_insert_latency.observe(
            time.perf_counter() - sql_start
        )

        # DB session is now closed.
        # Publish transaction to Kafka.
        result = transaction_processing(data)

        return {
            "event_id": event_id,
            "status": "processing",
            "message": "Transaction submitted successfully"
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process transaction: {str(e)}"
        )

    finally:
        api_request_latency.observe(
            time.perf_counter() - request_start
        )

@router.get("/{event_id}")
def get_prediction(
    event_id: str,
    db: Session = Depends(get_db)
):
    transaction = get_transaction(db, event_id)

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    return {
        "event_id": transaction.event_id,
        "status": transaction.status,
        "prediction": transaction.prediction,
        "fraud_probability": transaction.fraud_probability,
        "model_version": transaction.model_version
    }
