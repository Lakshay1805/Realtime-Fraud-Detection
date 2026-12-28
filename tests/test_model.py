import numpy as np
import pandas as pd

from ml.inference import predict_transaction


class MockModel:

    def predict_proba(self, features):
        return np.array([
            [0.10, 0.90],
            [0.60, 0.40],
            [0.17, 0.83]
        ])


def test_predict_transaction():

    features = pd.DataFrame({
        "step": [1, 2, 3],
        "type": ["TRANSFER", "CASH_OUT", "PAYMENT"],
        "amount": [1000.0, 500.0, 800.0],
        "oldbalanceOrg": [2000.0, 0.0, 1000.0],
        "oldbalanceDest": [500.0, 100.0, 200.0],
        "nameDest": ["C123", "M456", "C789"]
    })

    model = MockModel()
    threshold = 0.83

    probabilities, predictions = predict_transaction(
        model, threshold, features
    )

    assert np.allclose(probabilities, [0.90, 0.40, 0.83])
    assert predictions.tolist() == [True, False, True]


