import pandas as pd 
import numpy as np
import joblib
import os

from ml.feature_engineering import full_feature_pipeline
from ml.preprocessing import full_process_pipeline
from sklearn.metrics import recall_score, precision_score, f1_score, confusion_matrix

EXP_MODEL = "artifacts/model_exp.pkl"
FINAL_MODEL = "artifacts/model.pkl"
THRESHOLD_FILE = "artifacts/Threshold.pkl"
os.makedirs("artifacts", exist_ok=True)

model = joblib.load(EXP_MODEL)

train_df = pd.read_csv("data/train.csv")
val_df = pd.read_csv("data/validation.csv")

train_df = full_feature_pipeline(train_df)
val_df = full_feature_pipeline(val_df)

train_x = train_df.drop(columns="isFraud")
train_y = train_df['isFraud']

val_x = val_df.drop(columns="isFraud")
val_y = val_df['isFraud']


if not os.path.exists(FINAL_MODEL) or not os.path.exists(THRESHOLD_FILE):
    model.fit(train_x, train_y)
    y_val_prob = model.predict_proba(val_x)[:, 1]

    thresholds = np.arange(0.1, 0.91, 0.01)

    best_threshold = 0.5
    best_f1 = 0

    for threshold in thresholds:

        y_val_pred = (y_val_prob >= threshold).astype(int)

        score = f1_score(val_y, y_val_pred)

        if score > best_f1:
            best_f1 = score
            best_threshold = threshold

    joblib.dump(best_threshold , THRESHOLD_FILE)
    joblib.dump(model , FINAL_MODEL)
    print(f"Best f1 score : {best_f1}")
    print(f"Best threshold : {best_threshold}")
else:
    final_model = joblib.load(FINAL_MODEL)
    threshold = joblib.load(THRESHOLD_FILE)

    # print("Validation rows:", len(val_y))
    # print("Fraud cases:", (val_y == 1).sum())
    # print("Non-fraud cases:", (val_y == 0).sum())
    # print("Fraud rate:", val_y.mean())

    # train_prob = final_model.predict_proba(train_x)[:, 1]
    # train_pred = (train_prob >= threshold).astype(int)

    y_val_prob = final_model.predict_proba(val_x)[:, 1]
    y_val_pred = (y_val_prob >= threshold).astype(int)

    # print(f"Validation recall: {recall_score(val_y, y_val_pred):.4f}")
    # print(f"Validation precision: {precision_score(val_y, y_val_pred):.4f}")
    # print(f"Train F1: {f1_score(train_y, train_pred):.4f}")
    # print(f"Validation F1: {f1_score(val_y, y_val_pred):.4f}")
    # print(f"Saved threshold: {threshold:.2f}")
    tn, fp, fn, tp = confusion_matrix(val_y, y_val_pred).ravel()

    print(f"True Positives: {tp}")
    print(f"False Negatives: {fn}")
    print(f"False Positives: {fp}")
    print(f"True Negatives: {tn}")