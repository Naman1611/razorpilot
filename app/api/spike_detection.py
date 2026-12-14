from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, case
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.payment import Payment

router = APIRouter(
    prefix="/api/v1/analytics",
    tags=["Spike Detection"],
)


def calculate_window(db, method, start, end):
    result = (
        db.query(
            func.count(Payment.id).label("total"),
            func.coalesce(
                func.sum(
                    case((Payment.status == "failed", 1), else_=0)
                ), 0
            ).label("failed"),
        )
        .filter(
            Payment.method == method,
            Payment.created_at >= start,
            Payment.created_at < end,
        )
        .one()
    )

    total = result.total or 0
    failed = result.failed or 0

    rate = round((failed / total) * 100, 2) if total else 0

    return {
        "total_payments": total,
        "failed_payments": failed,
        "failure_rate_percent": rate,
    }


@router.get("/failure-spike")
def detect_failure_spike(
    method: str = Query(default="UPI"),
    window_minutes: int = Query(default=60, ge=5, le=1440),
    baseline_hours: int = Query(default=24, ge=1, le=168),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)

    recent_start = now - timedelta(minutes=window_minutes)
    baseline_end = recent_start
    baseline_start = baseline_end - timedelta(hours=baseline_hours)

    recent = calculate_window(
        db, method.upper(), recent_start, now
    )

    baseline = calculate_window(
        db, method.upper(), baseline_start, baseline_end
    )

    difference = round(
        recent["failure_rate_percent"]
        - baseline["failure_rate_percent"],
        2,
    )

    relative_increase = (
        round(
            recent["failure_rate_percent"]
            / baseline["failure_rate_percent"],
            2,
        )
        if baseline["failure_rate_percent"] > 0
        else None
    )

    sufficient_data = (
        recent["total_payments"] >= 20
        and baseline["total_payments"] >= 20
    )

    is_spike = (
        sufficient_data
        and difference >= 3
        and relative_increase is not None
        and relative_increase >= 1.5
    )

    return {
        "payment_method": method.upper(),
        "recent_window_minutes": window_minutes,
        "baseline_window_hours": baseline_hours,
        "recent": recent,
        "baseline": baseline,
        "difference_percentage_points": difference,
        "relative_increase": relative_increase,
        "sufficient_data": sufficient_data,
        "is_spike": is_spike,
        "status": (
            "SPIKE_DETECTED"
            if is_spike
            else "INSUFFICIENT_DATA"
            if not sufficient_data
            else "NO_SPIKE_DETECTED"
        ),
    }
