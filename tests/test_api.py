import os

os.environ["DATABASE_URL"] = "sqlite:///./test.db"
from unittest.mock import MagicMock, patch
from api.database.connection import get_db
from api.database.crud import get_transaction
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Fraud Detection API is running"
    }


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}



def test_get_prediction():

    mock_transaction = MagicMock()

    mock_transaction.event_id = "test-event-123"
    mock_transaction.status = "completed"
    mock_transaction.prediction = 1
    mock_transaction.fraud_probability = 0.95
    mock_transaction.model_version = "xgb-v1"

    mock_db = MagicMock()

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    mock_db_result = mock_transaction

    # Mock the database lookup
    from unittest.mock import patch

    with patch(
        "api.routes.transactions.get_transaction",
        return_value=mock_db_result
    ):
        response = client.get("/transactions/test-event-123")

    assert response.status_code == 200
    assert response.json()["event_id"] == "test-event-123"
    assert response.json()["status"] == "completed"
    assert response.json()["prediction"] == 1
    assert response.json()["fraud_probability"] == 0.95
    assert response.json()["model_version"] == "xgb-v1"

    app.dependency_overrides.clear()

def test_get_prediction_not_found():

    mock_db = MagicMock()

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    with patch(
        "api.routes.transactions.get_transaction",
        return_value=None
    ):
        response = client.get("/transactions/unknown-event")

    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction not found"

    app.dependency_overrides.clear()