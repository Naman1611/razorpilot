
import uuid

from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.db.session import Base


class IncidentAuditLog(Base):
    __tablename__ = "incident_audit_logs"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    incident_id = Column(
        UUID(as_uuid=True),
        ForeignKey("incidents.id"),
        nullable=False,
    )

    action = Column(String(100), nullable=False)

    old_status = Column(String(30), nullable=True)

    new_status = Column(String(30), nullable=True)

    actor = Column(String(100), nullable=False, default="system")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
