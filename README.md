# Real-Time Fraud Detection System

**An end-to-end, event-driven fraud detection system built with FastAPI, Apache Kafka, XGBoost, PostgreSQL, Docker, Prometheus and Grafana.**

Detect fraudulent financial transactions through an asynchronous streaming pipeline, with real-time model inference, persistent prediction tracking, and infrastructure monitoring.

## 🚀 Key Highlights

| Achievement | Result |
|---|---:|
| Dataset size | 6.36 million transactions |
| Fraud cases | 8,213 |
| Fraud detection F1-score | **95.18%** |
| Fraud recall | **99.28%** |
| ROC-AUC | **99.99%** |
| Load test | **100 concurrent users** |
| Requests handled | **26,266** |
| API average response time | **137.65 ms** |
| API P95 response time | **220 ms** |
| Pipeline average E2E latency | **~128 ms** |
| Pipeline P95 E2E latency | **~240 ms** |

*Performance figures are from recorded local load tests. E2E latency figures are approximate historical Grafana measurements.*

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[React Frontend] --> B[FastAPI]
    B --> C[(PostgreSQL)]
    B --> D[Kafka: Transactions Topic]

    D --> E[Transaction Consumer]
    E --> F[Feature Engineering]
    F --> G[XGBoost Model]
    G --> H[Kafka: Predictions Topic]

    H --> I[Prediction Consumer]
    I --> C

    C --> J[Frontend Polling]
    J --> K[Fraud Prediction Result]

    B -.-> L[Prometheus]
    E -.-> L
    I -.-> L
    L --> M[Grafana Dashboards]
```

## ⚙️ How the Pipeline Works

1. **Transaction Submission:** The React frontend sends transaction details to the FastAPI backend.

2. **API Processing:** FastAPI validates the request, creates a transaction record in PostgreSQL with `processing` status, and publishes the transaction to Kafka. The API immediately returns `202 Accepted` with an event ID.

3. **Stream Processing:** The transaction consumer reads events from Kafka and performs feature engineering using the same feature pipeline used during model training.

4. **Fraud Inference:** The trained XGBoost model generates a fraud probability. A configurable decision threshold determines whether the transaction is classified as fraudulent or legitimate.

5. **Prediction Publishing:** The transaction consumer publishes the prediction and associated metadata to the Kafka predictions topic.

6. **Database Update:** A separate prediction consumer reads the prediction event and updates the corresponding PostgreSQL record with the prediction, fraud probability, model version, timestamp, and completed status.

7. **Result Retrieval:** The frontend polls the transaction status using its event ID and displays the final prediction and fraud probability.

8. **Monitoring:** Prometheus collects application and pipeline metrics, while Grafana visualizes latency, throughput, queue wait time, consumer processing and other performance indicators.

## 🧠 Machine Learning

**Model:** XGBoost Classifier

**Dataset:** PaySim-based financial transaction dataset containing approximately 6.36 million records.

The dataset is highly imbalanced, with fraudulent transactions representing approximately 0.13% of the data.

### Model Evaluation

| Metric | Score |
|---|---:|
| Accuracy | 99.86% |
| Precision | 91.41% |
| Recall | 99.28% |
| F1-score | **95.18%** |
| ROC-AUC | 99.99% |

**Confusion Matrix**

| | Predicted Legitimate | Predicted Fraud |
|---|---:|---:|
| Actual Legitimate | 88,098 | 116 |
| Actual Fraud | 9 | 1,235 |

The model uses a tuned classification threshold of **0.83** to balance precision and recall.

Feature engineering includes transaction amount transformations, origin balance ratios, account balance indicators and transaction type information.

The inference pipeline excludes post-transaction balance information to avoid relying on information unavailable at prediction time.

## ⚡ Performance & Load Testing

Load testing was performed using Locust to evaluate API responsiveness under concurrent traffic.

### Load Test: 100 Users, 10 Spawn Rate

| Metric | Result |
|---|---:|
| Concurrent users | 100 |
| Total requests | 26,266 |
| Average API response time | 137.65 ms |
| Median API response time | Not recorded |
| P95 API response time | 220 ms |
| Average E2E pipeline latency | ~128 ms |
| P95 E2E pipeline latency | ~240 ms |

**API latency vs E2E latency**

These measurements represent different stages of the system:

- **API response latency:** Time taken to accept a transaction, persist its initial record and publish the event to Kafka.
- **E2E latency:** Time taken for the transaction to pass through the asynchronous pipeline and have its final prediction persisted in PostgreSQL.

This separation helps identify bottlenecks beyond the API layer, including Kafka queue wait, inference and database updates.

## 📊 Monitoring & Observability

Prometheus and Grafana are integrated to monitor application and pipeline performance.

Key monitored components include:

- API request and processing latency.
- PostgreSQL insertion latency.
- Kafka transaction publishing latency.
- Consumer processing time.
- Feature engineering and model inference latency.
- Prediction publishing latency.
- Queue wait time.
- End-to-end transaction processing latency.

The monitoring setup helps identify performance bottlenecks across individual pipeline stages instead of relying only on API response times.

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, CSS |
| Backend | Python, FastAPI |
| Machine Learning | XGBoost, Scikit-learn, Pandas |
| Streaming | Apache Kafka |
| Database | PostgreSQL |
| Monitoring | Prometheus, Grafana |
| Load Testing | Locust |
| Containerization | Docker, Docker Compose |
| Experiment Tracking | MLflow |

## 🐳 Run Locally with Docker

### Prerequisites

- Docker Desktop
- Docker Compose

### 1. Clone the repository

```bash
git clone https://github.com/Lakshay1805/Realtime-Fraud-Detection.git
cd Realtime-Fraud-Detection
```

### 2. Configure environment variables

Create a `.env` file in the project root and configure the required environment variables.

Use the variable names and configuration in the Docker Compose file as a reference. Do not commit credentials or secrets.

### 3. Start the application

```bash
docker compose up --build -d
```

### 4. Initialize the database

```bash
docker compose exec api python -m api.database.init_db
```

### 5. Access the services

| Service | URL |
|---|---|
| Frontend | http://localhost:8080 |
| FastAPI | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

## 📁 Project Structure

```text
Realtime-Fraud-Detection/
│
├── api/
│   ├── database/
│   ├── routes/
│   ├── schemas/
│   ├── services/
│   ├── main.py
│   └── metrics.py
│
├── artifacts/
│   ├── model.pkl
│   └── Threshold.pkl
│
├── frontend/
│   ├── src/
│   ├── Dockerfile
│   └── package.json
│
├── kafka/
│   ├── config.py
│   ├── producer.py
│   ├── consumer.py
│   └── metrics.py
│
├── ml/
│   ├── feature_engineering.py
│   ├── preprocessing.py
│   ├── train.py
│   ├── model_experimentation.py
│   ├── hyperparameter_tuning.py
│   └── evaluate.py
│
├── notebooks/
├── prometheus/
├── Dockerfile
├── docker-compose.yaml
├── locustfile.py
├── requirements.txt
└── README.md
```

## 🎯 Engineering Highlights

- Designed an asynchronous, event-driven architecture using Kafka to decouple API requests from model inference.
- Implemented separate transaction and prediction consumers for independent processing stages.
- Integrated PostgreSQL for transaction lifecycle and prediction persistence.
- Built a reusable feature engineering pipeline shared between model training and production inference.
- Applied threshold tuning to handle severe class imbalance and improve fraud detection recall.
- Implemented stage-level observability using custom Prometheus metrics and Grafana dashboards.
- Containerized the application infrastructure using Docker Compose.
- Evaluated API performance under concurrent load using Locust.

## 🔮 Future Improvements

- Automated testing and CI/CD using GitHub Actions.
- Automated Docker image publishing and cloud deployment.
- Data and prediction drift monitoring.
- Model performance monitoring when ground-truth labels become available.
- Automated model version management and deployment.

---

**Built as an end-to-end machine learning engineering project, combining model development, backend engineering, event streaming, database persistence, observability and performance testing.**