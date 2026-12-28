import pytest
import pandas as pd
import numpy as np

from ml.feature_engineering import feature_creation


def test_feature_creation_normal_transaction():

    df = pd.DataFrame({
        "nameDest": ["C12345"],
        "amount": [1000.0],
        "oldbalanceOrg": [4999.0],
        "oldbalanceDest": [2000.0]
    })

    result = feature_creation(df)

    assert result["destType"].iloc[0] == "C"

    assert result["orig_balance_zero"].iloc[0] == 0

    assert result["log_amount"].iloc[0] == pytest.approx(np.log1p(1000))

    assert result["amount_to_orig_balance"].iloc[0] == pytest.approx(0.2)


def test_feature_creation_zero_origin_balance():

    df = pd.DataFrame({
        "nameDest": ["C98765"],
        "amount": [500.0],
        "oldbalanceOrg": [0.0],
        "oldbalanceDest": [1000.0]
    })

    result = feature_creation(df)

    assert result["orig_balance_zero"].iloc[0] == 1
    assert result["amount_to_orig_balance"].iloc[0] == pytest.approx(500.0)

def test_feature_creation_multiple_transactions():

    df = pd.DataFrame({
        "nameDest": ["C123", "M456"],
        "amount": [1000.0, 500.0],
        "oldbalanceOrg": [4999.0, 0.0],
        "oldbalanceDest": [2000.0, 1000.0]
    })

    result = feature_creation(df)

    assert len(result) == 2
    assert result["destType"].tolist() == ["C", "M"]
    assert result["orig_balance_zero"].tolist() == [0, 1]