
import uuid

from sqlalchemy import Column, String, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func

from app.db.session import Base


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    incident_type = Column(String(100), nullable=False)

    payment_method = Column(String(30), nullable=False)

    severity = Column(String(30), nullable=False)

    # Workflow status, separate from spike detection status.
    status = Column(
        String(30),
        nullable=False,
        default="OPEN",
    )

    summary = Column(String, nullable=False)

    # Stores the complete generated investigation report.
    report_data = Column(JSONB, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
