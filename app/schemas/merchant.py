from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime


class MerchantCreate(BaseModel):
    name: str
    category: str | None = None


class MerchantResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    category: str | None
    created_at: datetime
