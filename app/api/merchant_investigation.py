from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, case
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.payment import Payment
from app.models.merchant import Merchant

router = APIRouter(
    prefix="/api/v1/analytics",
    tags=["Merchant Investigation"],
)


@router.get("/affected-merchants")
def identify_affected_merchants(
    method: str = Query(default="UPI"),
    window_minutes: int = Query(default=60, ge=5, le=1440),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    start_time = now - timedelta(minutes=window_minutes)

    results = (
        db.query(
            Merchant.id,
            Merchant.name,
            func.count(Payment.id).label("total_payments"),
            func.sum(
                case(
                    (Payment.status == "failed", 1),
                    else_=0
                )
            ).label("failed_payments"),
        )
        .join(Payment, Payment.merchant_id == Merchant.id)
        .filter(
            Payment.method == method.upper(),
            Payment.created_at >= start_time,
            Payment.created_at < now,
        )
        .group_by(Merchant.id, Merchant.name)
        .order_by(func.count(Payment.id).desc())
        .all()
    )

    merchants = []

    for row in results:
        total = row.total_payments or 0
        failed = row.failed_payments or 0

        failure_rate = (
            round((failed / total) * 100, 2)
            if total else 0
        )

        merchants.append({
            "merchant_id": str(row.id),
            "merchant_name": row.name,
            "total_payments": total,
            "failed_payments": failed,
            "failure_rate_percent": failure_rate,
        })

    return {
        "payment_method": method.upper(),
        "window_minutes": window_minutes,
        "affected_merchants": len(merchants),
        "merchants": merchants,
    }