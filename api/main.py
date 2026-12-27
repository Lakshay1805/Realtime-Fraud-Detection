from contextlib import asynccontextmanager
from fastapi import FastAPI
from api.metrics import metrics_app
from api.routes.transactions import router as transaction_router
from kafka.producer import warmup_producer, producer
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    warmup_producer()
    yield
    producer.flush(5.0)


app = FastAPI(
    title="Real-Time Fraud Detection API",
    description="API for submitting transactions for real-time fraud detection",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/metrics", metrics_app)
app.include_router(transaction_router)


@app.get("/")
def home():
    return {"message": "Fraud Detection API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}

