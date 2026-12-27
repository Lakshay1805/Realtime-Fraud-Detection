
import pandas as pd
import joblib

from ml.feature_engineering import full_feature_pipeline
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    accuracy_score
)

# 1. Load test dataset
df = pd.read_csv("data/test.csv")

# 2. Load finalized model and threshold
model = joblib.load("artifacts/model.pkl")
threshold = joblib.load("artifacts/Threshold.pkl")

# 3. Apply feature engineering
df = full_feature_pipeline(df)

# 4. Separate features and target
x = df.drop(columns=["isFraud"])
y = df["isFraud"]

# 5. Generate fraud probabilities
y_proba = model.predict_proba(x)[:, 1]

# 6. Apply saved threshold
y_pred = (y_proba >= threshold).astype(int)

# 7. Evaluation metrics
print("\n========== TEST SET EVALUATION ==========")

print(f"\nThreshold: {threshold:.4f}")
print(f"Test samples: {len(y)}")
print(f"Actual frauds: {y.sum()}")
print(f"Actual non-frauds: {(y == 0).sum()}")

print("\n--- Classification Report ---")
print(classification_report(
    y,
    y_pred,
    target_names=["Non-Fraud", "Fraud"],
    digits=4
))

print("\n--- Confusion Matrix ---")
cm = confusion_matrix(y, y_pred)
print(cm)

print("\n--- Individual Metrics ---")
print(f"Accuracy:  {accuracy_score(y, y_pred):.4f}")
print(f"Precision: {precision_score(y, y_pred, zero_division=0):.4f}")
print(f"Recall:    {recall_score(y, y_pred, zero_division=0):.4f}")
print(f"F1 Score:  {f1_score(y, y_pred, zero_division=0):.4f}")

print("\n--- Ranking Metrics ---")
print(f"ROC-AUC: {roc_auc_score(y, y_proba):.4f}")
print(f"PR-AUC:  {average_precision_score(y, y_proba):.4f}")

