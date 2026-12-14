from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.payment import Payment
from app.models.payment_event import PaymentEvent

router = APIRouter(
    prefix="/api/v1/analytics",
    tags=["Failure Investigation"],
)


@router.get("/failure-investigation")
def investigate_failure_codes(
    method: str = Query(default="UPI"),
    window_minutes: int = Query(default=60, ge=5, le=1440),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    start_time = now - timedelta(minutes=window_minutes)

    results = (
        db.query(
            PaymentEvent.failure_code,
            func.count(PaymentEvent.id).label("occurrences"),
        )
        .join(Payment, Payment.id == PaymentEvent.payment_id)
        .filter(
            Payment.method == method.upper(),
            Payment.status == "failed",
            Payment.created_at >= start_time,
            Payment.created_at < now,
            PaymentEvent.event_type == "payment.failed",
            PaymentEvent.failure_code.isnot(None),
        )
        .group_by(PaymentEvent.failure_code)
        .order_by(func.count(PaymentEvent.id).desc())
        .all()
    )

    total_failures = sum(row.occurrences for row in results)

    failure_breakdown = []

    for row in results:
        percentage = (
            round(row.occurrences / total_failures * 100, 2)
            if total_failures else 0
        )

        failure_breakdown.append({
            "failure_code": row.failure_code,
            "occurrences": row.occurrences,
            "percentage_of_failures": percentage,
        })

    return {
        "payment_method": method.upper(),
        "window_minutes": window_minutes,
        "total_failures": total_failures,
        "failure_breakdown": failure_breakdown,
    }