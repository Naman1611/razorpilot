
from typing import Literal

from pydantic import BaseModel


class IncidentStatusUpdate(BaseModel):
    status: Literal[
        "OPEN",
        "INVESTIGATING",
        "RESOLVED",
    ]
