from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case

from app.db.session import get_db
from app.models.payment import Payment
from app.models.payment_event import PaymentEvent


router = APIRouter(prefix="/api/v1/analytics", tags=["Analytics"])


@router.get("/payment-summary")
def payment_summary(db: Session = Depends(get_db)):
    total = db.query(func.count(Payment.id)).scalar() or 0

    successful = db.query(func.count(Payment.id)).filter(
        Payment.status == "success"
    ).scalar() or 0

    failed = db.query(func.count(Payment.id)).filter(
        Payment.status == "failed"
    ).scalar() or 0

    success_rate = round((successful / total) * 100, 2) if total else 0
    failure_rate = round((failed / total) * 100, 2) if total else 0

    return {
        "total_payments": total,
        "successful_payments": successful,
        "failed_payments": failed,
        "success_rate_percent": success_rate,
        "failure_rate_percent": failure_rate,
    }


@router.get("/failure-codes")
def failure_codes(db: Session = Depends(get_db)):
    results = (
        db.query(
            PaymentEvent.failure_code,
            func.count(PaymentEvent.id).label("occurrences"),
        )
        .filter(PaymentEvent.failure_code.isnot(None))
        .group_by(PaymentEvent.failure_code)
        .order_by(func.count(PaymentEvent.id).desc())
        .all()
    )

    return [
        {
            "failure_code": row.failure_code,
            "occurrences": row.occurrences,
        }
        for row in results
    ]


@router.get("/payment-methods")
def payment_method_analytics(db: Session = Depends(get_db)):
    results = (
        db.query(
            Payment.method,
            func.count(Payment.id).label("total"),
            func.sum(
                case((Payment.status == "success", 1), else_=0)
            ).label("successful"),
            func.sum(
                case((Payment.status == "failed", 1), else_=0)
            ).label("failed"),
        )
        .group_by(Payment.method)
        .all()
    )

    return [
        {
            "method": row.method,
            "total_payments": row.total,
            "successful_payments": row.successful,
            "failed_payments": row.failed,
            "failure_rate_percent": round(
                (row.failed / row.total) * 100, 2
            ) if row.total else 0,
        }
        for row in results
    ]
