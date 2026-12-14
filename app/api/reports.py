
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from uuid import UUID
from fastapi import HTTPException

from app.db.session import get_db
from app.models.incident import Incident
from app.services.investigation_service import run_investigation
from app.services.report_service import generate_incident_report
from app.models.incident_audit_log import IncidentAuditLog
from app.schemas.incident import IncidentStatusUpdate

router = APIRouter(
    prefix="/api/v1/reports",
    tags=["Incident Reports"],
)


@router.get("/incident")
def create_incident_report(
    method: str = Query(default="UPI"),
    window_minutes: int = Query(default=60, ge=5, le=1440),
    baseline_hours: int = Query(default=24, ge=1, le=168),
    db: Session = Depends(get_db),
):
    investigation = run_investigation(
        db=db,
        method=method,
        window_minutes=window_minutes,
        baseline_hours=baseline_hours,
    )

    report = generate_incident_report(investigation)

    incident = Incident(
        incident_type=report["incident_type"],
        payment_method=report["payment_method"],
        severity=report["severity"],
        status="OPEN",
        summary=report["summary"],
        report_data=report,
    )

    try:
        db.add(incident)
        db.commit()
        db.refresh(incident)
    except Exception:
        db.rollback()
        raise

    return {
        **report,
        "incident_id": str(incident.id),
        "incident_status": incident.status,
    }

@router.get("/history")
def get_incident_history(
    severity: str | None = None,
    payment_method: str | None = None,
    status: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Incident)

    if severity:
        query = query.filter(Incident.severity == severity.upper())

    if payment_method:
        query = query.filter(
            Incident.payment_method == payment_method.upper()
        )

    if status:
        query = query.filter(Incident.status == status.upper())

    incidents = (
        query
        .order_by(Incident.created_at.desc())
        .limit(limit)
        .all()
    )

    return {
        "total_returned": len(incidents),
        "incidents": [
            {
                "incident_id": str(incident.id),
                "incident_type": incident.incident_type,
                "payment_method": incident.payment_method,
                "severity": incident.severity,
                "incident_status": incident.status,
                "summary": incident.summary,
                "created_at": incident.created_at.isoformat(),
                "updated_at": incident.updated_at.isoformat(),
            }
            for incident in incidents
        ],
    }


@router.get("/{incident_id}/audit")
def get_incident_audit_history(
    incident_id: UUID,
    db: Session = Depends(get_db),
):
    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id)
        .first()
    )

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found",
        )

    logs = (
        db.query(IncidentAuditLog)
        .filter(IncidentAuditLog.incident_id == incident_id)
        .order_by(IncidentAuditLog.created_at.asc())
        .all()
    )

    return {
        "incident_id": str(incident.id),
        "total_events": len(logs),
        "audit_history": [
            {
                "action": log.action,
                "old_status": log.old_status,
                "new_status": log.new_status,
                "actor": log.actor,
                "created_at": log.created_at.isoformat(),
            }
            for log in logs
        ],
    }


@router.get("/{incident_id}")
def get_incident_report(
    incident_id: UUID,
    db: Session = Depends(get_db),
):
    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id)
        .first()
    )

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found",
        )

    return {
        **incident.report_data,
        "incident_id": str(incident.id),
        "incident_status": incident.status,
        "created_at": incident.created_at.isoformat(),
        "updated_at": incident.updated_at.isoformat(),
    }



@router.patch("/{incident_id}/status")
def update_incident_status(
    incident_id: UUID,
    payload: IncidentStatusUpdate,
    db: Session = Depends(get_db),
):
    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id)
        .first()
    )

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found",
        )

    old_status = incident.status
    new_status = payload.status

    if old_status == new_status:
        return {
            "incident_id": str(incident.id),
            "incident_status": incident.status,
            "message": "Incident status unchanged",
        }

    incident.status = new_status

    audit_log = IncidentAuditLog(
        incident_id=incident.id,
        action="STATUS_UPDATED",
        old_status=old_status,
        new_status=new_status,
        actor="demo_operator",
    )

    try:
        db.add(audit_log)
        db.commit()
        db.refresh(incident)
    except Exception:
        db.rollback()
        raise

    return {
        "incident_id": str(incident.id),
        "incident_status": incident.status,
        "message": "Incident status updated and audit log recorded",
        "updated_at": incident.updated_at.isoformat(),
    }



