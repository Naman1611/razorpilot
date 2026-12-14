from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime


class PaymentCreate(BaseModel):
    merchant_id: UUID
    amount: int
    currency: str = "INR"
    method: str
    status: str


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    merchant_id: UUID
    amount: int
    currency: str
    method: str
    status: str
    created_at: datetime
