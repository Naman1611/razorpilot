
from datetime import datetime, timezone
import uuid


def generate_incident_report(investigation: dict) -> dict:
    spike = investigation["spike_analysis"]
    failure = investigation["failure_analysis"]
    merchant = investigation["merchant_analysis"]
    quality = investigation["data_quality"]

    recent = spike["recent"]
    baseline = spike["baseline"]

    # Determine provisional severity using deterministic rules.
    if not spike["sufficient_data"]:
        severity = "UNDETERMINED"
    elif not spike["is_spike"]:
        severity = "LOW"
    elif recent["failure_rate_percent"] >= 30:
        severity = "CRITICAL"
    elif recent["failure_rate_percent"] >= 15:
        severity = "HIGH"
    else:
        severity = "MEDIUM"

    # Identify the most frequent failure category.
    breakdown = failure["failure_breakdown"]

    top_failure = breakdown[0] if breakdown else None

    if top_failure:
        top_failure_summary = (
            f'{top_failure["failure_code"]} accounts for '
            f'{top_failure["percentage"]}% of recorded failures.'
        )
    else:
        top_failure_summary = "No failure-code events were recorded."

    # Build findings.
    findings = [
        (
            f'Failure rate increased from '
            f'{baseline["failure_rate_percent"]}% to '
            f'{recent["failure_rate_percent"]}%.'
        ),
        (
            f'{merchant["affected_merchant_count"]} merchants '
            f'experienced at least one failed payment.'
        ),
        top_failure_summary,
    ]

    # Build warnings.
    warnings = list(quality["warnings"])

    if not spike["sufficient_data"]:
        warnings.append(
            "Insufficient payment volume for reliable spike detection."
        )

    if quality["unmatched_failure_count"] > 0:
        warnings.append(
            "Some failed payments do not have matching failure events."
        )

    # Generate recommendations.
    recommendations = [
        "Compare current failure-code patterns with historical baselines.",
        "Inspect bank and payment-network evidence before assigning root cause.",
        "Monitor payment failure rates for the next 30 minutes.",
    ]

    if top_failure:
        recommendations.insert(
            0,
            f'Investigate the increase in {top_failure["failure_code"]}.'
        )

    # Construct incident report.
    return {
        "incident_id": str(uuid.uuid4()),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "incident_type": "PAYMENT_FAILURE_SPIKE",
        "payment_method": investigation["payment_method"],
        "status": investigation["status"],
        "severity": severity,
        "summary": (
            f'{investigation["payment_method"]} payment failures reached '
            f'{recent["failure_rate_percent"]}%, compared with a '
            f'baseline of {baseline["failure_rate_percent"]}%.'
        ),
        "impact": {
            "total_recent_payments": recent["total_payments"],
            "failed_payments": recent["failed_payments"],
            "failure_rate_percent": recent["failure_rate_percent"],
            "affected_merchants": merchant["affected_merchant_count"],
        },
        "findings": findings,
        "top_failure_category": top_failure,
        "data_quality": {
            "unmatched_failure_count": quality["unmatched_failure_count"],
            "warnings": warnings,
        },
        "recommendations": recommendations,
        "root_cause": {
            "status": "NOT_CONFIRMED",
            "explanation": (
                "Available payment statistics identify failure patterns "
                "but do not establish the underlying technical cause."
            ),
        },
    }
