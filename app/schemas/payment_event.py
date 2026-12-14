from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime


class PaymentEventCreate(BaseModel):
    payment_id: UUID
    event_type: str
    failure_code: str | None = None


class PaymentEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    payment_id: UUID
    event_type: str
    failure_code: str | None
    created_at: datetime
