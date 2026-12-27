from pydantic import BaseModel, Field
from typing import Literal, Annotated


from typing import Annotated, Literal
from pydantic import BaseModel, Field, field_validator
import re


class Transaction(BaseModel):

    type: Literal[
        "CASH_IN",
        "CASH_OUT",
        "DEBIT",
        "PAYMENT",
        "TRANSFER"
    ]

    amount: Annotated[
        float,
        Field(gt=0, description="Transaction amount must be positive")
    ]

    oldbalanceOrg: Annotated[
        float,
        Field(ge=0, description="Origin account's balance before transaction")
    ]

    oldbalanceDest: Annotated[
        float,
        Field(ge=0, description="Destination account's balance before transaction")
    ]

    nameDest: Annotated[
        str,
        Field(
            min_length=2,
            max_length=20,
            examples=["C89238322", "M8272618387"],
            description="Destination ID: C for customer or M for merchant, followed by digits."
        )
    ]

    @field_validator("nameDest")
    @classmethod
    def validate_name_dest(cls, value):
        if not re.fullmatch(r"[CM]\d+", value):
            raise ValueError(
                "nameDest must start with C or M followed by digits"
            )
        return value
