
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.payment import Payment
from app.models.payment_event import PaymentEvent
from app.models.merchant import Merchant

from sqlalchemy import func, case


def run_investigation(
    db: Session,
    method: str = "UPI",
    window_minutes: int = 60,
    baseline_hours: int = 24,
):
    now = datetime.now(timezone.utc)
    recent_start = now - timedelta(minutes=window_minutes)
    baseline_start = recent_start - timedelta(hours=baseline_hours)

    method = method.upper()

    # 1. Recent payment statistics
    def calculate_window(start, end):
        result = (
            db.query(
                func.count(Payment.id).label("total"),
                func.sum(
                    case(
                        (Payment.status == "failed", 1),
                        else_=0,
                    )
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

        return {
            "total_payments": total,
            "failed_payments": failed,
            "failure_rate_percent": (
                round(failed / total * 100, 2) if total else 0
            ),
        }

    recent = calculate_window(recent_start, now)
    baseline = calculate_window(baseline_start, recent_start)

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

    # 2. Failure code analysis
    failure_rows = (
        db.query(
            PaymentEvent.failure_code,
            func.count(PaymentEvent.id).label("occurrences"),
        )
        .join(Payment, Payment.id == PaymentEvent.payment_id)
        .filter(
            Payment.method == method,
            Payment.status == "failed",
            Payment.created_at >= recent_start,
            Payment.created_at < now,
            PaymentEvent.event_type == "payment.failed",
            PaymentEvent.failure_code.isnot(None),
        )
        .group_by(PaymentEvent.failure_code)
        .order_by(func.count(PaymentEvent.id).desc())
        .all()
    )

    total_recorded_failures = sum(
        row.occurrences for row in failure_rows
    )

    failure_breakdown = [
        {
            "failure_code": row.failure_code,
            "occurrences": row.occurrences,
            "percentage": round(
                row.occurrences / total_recorded_failures * 100, 2
            ) if total_recorded_failures else 0,
        }
        for row in failure_rows
    ]

    # 3. Merchant impact analysis
    merchant_rows = (
        db.query(
            Merchant.id,
            Merchant.name,
            func.count(Payment.id).label("total"),
            func.sum(
                case(
                    (Payment.status == "failed", 1),
                    else_=0,
                )
            ).label("failed"),
        )
        .join(Payment, Payment.merchant_id == Merchant.id)
        .filter(
            Payment.method == method,
            Payment.created_at >= recent_start,
            Payment.created_at < now,
        )
        .group_by(Merchant.id, Merchant.name)
        .having(
            func.sum(
                case(
                    (Payment.status == "failed", 1),
                    else_=0,
                )
            ) > 0
        )
        .order_by(
            func.sum(
                case(
                    (Payment.status == "failed", 1),
                    else_=0,
                )
            ).desc()
        )
        .all()
    )

    affected_merchants = [
        {
            "merchant_id": str(row.id),
            "merchant_name": row.name,
            "total_payments": row.total,
            "failed_payments": row.failed,
            "failure_rate_percent": round(
                row.failed / row.total * 100, 2
            ),
        }
        for row in merchant_rows
    ]

    # 4. Data-quality check
    recorded_failure_events = sum(
        row.occurrences for row in failure_rows
    )

    payment_event_gap = (
        recent["failed_payments"] - recorded_failure_events
    )

    warnings = []

    if payment_event_gap != 0:
        warnings.append(
            f"Found {payment_event_gap} difference between failed "
            "payments and recorded failure events."
        )

    # 5. Unified result
    return {
        "investigation_time": now.isoformat(),
        "payment_method": method,
        "window_minutes": window_minutes,
        "baseline_hours": baseline_hours,
        "status": (
            "SPIKE_DETECTED"
            if is_spike
            else "INSUFFICIENT_DATA"
            if not sufficient_data
            else "NO_SPIKE_DETECTED"
        ),
        "spike_analysis": {
            "recent": recent,
            "baseline": baseline,
            "difference_percentage_points": difference,
            "relative_increase": relative_increase,
            "sufficient_data": sufficient_data,
            "is_spike": is_spike,
        },
        "failure_analysis": {
            "total_recorded_failures": total_recorded_failures,
            "failure_breakdown": failure_breakdown,
        },
        "merchant_analysis": {
            "affected_merchant_count": len(affected_merchants),
            "merchants": affected_merchants,
        },
        "data_quality": {
            "failed_payment_count": recent["failed_payments"],
            "recorded_failure_event_count": recorded_failure_events,
            "unmatched_failure_count": payment_event_gap,
            "warnings": warnings,
        },
    }
