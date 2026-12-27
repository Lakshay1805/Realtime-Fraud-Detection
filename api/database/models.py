
from sqlalchemy import Column, String, Integer, Float, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime, timezone

Base = declarative_base()


class Transaction(Base):

    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)

    event_id = Column(String, unique=True, nullable=False, index=True)

    step = Column(Integer, nullable=False)
    type = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    oldbalanceOrg = Column(Float)
    nameDest = Column(String)
    oldbalanceDest = Column(Float)

    prediction = Column(Integer, nullable=True)
    fraud_probability = Column(Float, nullable=True)
    model_version = Column(String, nullable=True)

    status = Column(String, nullable=False, default="processing")

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    predicted_at = Column(DateTime(timezone=True), nullable=True)

