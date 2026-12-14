
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.investigation_service import run_investigation

router = APIRouter(
    prefix="/api/v1/investigations",
    tags=["Investigations"],
)


@router.get("/run")
def investigate_payments(
    method: str = Query(default="UPI"),
    window_minutes: int = Query(default=60, ge=5, le=1440),
    baseline_hours: int = Query(default=24, ge=1, le=168),
    db: Session = Depends(get_db),
):
    return run_investigation(
        db=db,
        method=method,
        window_minutes=window_minutes,
        baseline_hours=baseline_hours,
    )
