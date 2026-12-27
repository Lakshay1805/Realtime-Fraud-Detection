from ml.feature_engineering import full_feature_pipeline
from ml.preprocessing import full_process_pipeline

from sklearn.model_selection import train_test_split, cross_validate
from imblearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier
from imblearn.over_sampling import SMOTE


import pandas as pd
import numpy as np
import warnings
import os
import mlflow

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

df = pd.read_csv("data/Fraud.csv")

VAL_PATH = "data/validation.csv"
TEST_PATH = "data/test.csv"
TRAIN_PATH = "data/train.csv"

os.makedirs("data", exist_ok=True)

if os.path.exists(VAL_PATH) and os.path.exists(TEST_PATH) and os.path.exists(TRAIN_PATH):
    print("Validation and test files already exist. Loading them...")

    val_df = pd.read_csv(VAL_PATH)
    test_df = pd.read_csv(TEST_PATH)
    train_df = pd.read_csv(TRAIN_PATH)

    # Recreate training dataframe from the original dataset
    df = df[df["step"] <= 520].copy()

else:
    print("Creating chronological splits...")

    # Training: steps 1–520
    # Validation: steps 521–632
    # Test: steps 633–743

    val_df = df[(df["step"] >= 521) & (df["step"] <= 632)].copy()
    test_df = df[df["step"] >= 633].copy()

    train_df = df[df["step"] <= 520].copy()

    val_df.to_csv(VAL_PATH, index=False)
    test_df.to_csv(TEST_PATH, index=False)
    train_df.to_csv(TRAIN_PATH, index=False)

    print("Validation and test files saved!")

print("Train shape:", train_df.shape)
print("Validation shape:", val_df.shape)
print("Test shape:", test_df.shape)

df = full_feature_pipeline(train_df)

x = df.drop(columns="isFraud")
y = df['isFraud']

num_cols = x.select_dtypes(include="number").columns.to_list()
cat_cols = x.select_dtypes(include=["string", "object", "category"]).columns.to_list()

preprocessor = full_process_pipeline(num_cols, cat_cols)

x_sample, _, y_sample, _ = train_test_split(x, y, train_size=300000, stratify=y, random_state=42)

lor_pipeline = Pipeline([
    ("processor", preprocessor),
    ("class balancer", SMOTE()),
    ("model", LogisticRegression())
])

dt_pipeline = Pipeline([
    ("processor", preprocessor),
    ("class balancer", SMOTE()),
    ("model", DecisionTreeClassifier())
])

rf_pipeline = Pipeline([
    ("processor", preprocessor),
    ("class balancer", SMOTE()),
    ("model", RandomForestClassifier())
])

scale_pos_weight = len(y[y == 0]) / len(y[y == 1])

xgb_pipeline = Pipeline([
    ("processor", preprocessor),
    ("model", XGBClassifier(scale_pos_weight=scale_pos_weight, random_state=42,n_estimators=100))
])

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("Real-Time Fraud Detection")

models = [xgb_pipeline]
scoring = {
    "f1": "f1",
    "precision": "precision",
    "recall": "recall",
    "roc_auc": "roc_auc",
    "pr_auc": "average_precision"
}

for model in models :
    name = model.named_steps["model"].__class__.__name__
    result = cross_validate(
        model,
        x_sample,
        y_sample,
        scoring=scoring,
        cv=5
    )
    with mlflow.start_run(run_name=f"{name} (5cv without smote)"):
        mlflow.log_param("model_name ", name)

        for metric in scoring:
            values = result[f"test_{metric}"]
            mlflow.log_metric(f"{metric}_mean", values.mean())
            mlflow.log_metric(f"{metric}_std", values.std())
