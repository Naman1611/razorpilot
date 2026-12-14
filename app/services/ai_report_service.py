
import json

from langchain_groq import ChatGroq



def generate_ai_report(investigation: dict, llm=None) -> dict:
    spike = investigation["spike_analysis"]
    recent = spike["recent"]
    baseline = spike["baseline"]

    verified_metrics = {
        "payment_method": investigation["payment_method"],
        "window_minutes": investigation["window_minutes"],
        "baseline_hours": investigation["baseline_hours"],
        "recent": recent,
        "baseline": baseline,
        "difference_percentage_points": spike["difference_percentage_points"],
        "relative_increase": spike["relative_increase"],
        "spike_detected": spike["is_spike"],
        "status": investigation["status"],
        "failure_analysis": investigation["failure_analysis"],
        "merchant_analysis": investigation["merchant_analysis"],
        "data_quality": investigation["data_quality"],
    }

    lines = [
        "## Investigation Summary",
        f"Payment method: {investigation['payment_method']}",
        f"Investigation window: {investigation['window_minutes']} minutes",
        f"Baseline: {investigation['baseline_hours']} hours",
        f"Status: {investigation['status']}",
        "",
        "## Verified Findings",
        f"Recent payments: {recent['total_payments']}",
        f"Recent failures: {recent['failed_payments']}",
        f"Recent failure rate: {recent['failure_rate_percent']}%",
        f"Baseline failure rate: {baseline['failure_rate_percent']}%",
        f"Difference: {spike['difference_percentage_points']} percentage points",
    ]

    if investigation["status"] == "INSUFFICIENT_DATA":
        lines.extend([
            "",
            "## Data Assessment",
            "Insufficient recent payment data for a reliable spike assessment.",
            "No conclusion about the presence or absence of a payment failure spike can be established.",
        ])
    else:
        lines.extend([
            "",
            "## Failure Patterns",
        ])

        for item in investigation["failure_analysis"]["failure_breakdown"]:
            lines.append(
                f"- {item['failure_code']}: "
                f"{item['occurrences']} occurrences "
                f"({item['percentage']}%)"
            )

        lines.extend([
            "",
            "## Merchant Impact",
            f"Affected merchants: {investigation['merchant_analysis']['affected_merchant_count']}",
            "",
            "## Root Cause Assessment",
            "UNCONFIRMED. Aggregated payment statistics and failure codes "
            "do not establish an underlying cause.",
        ])

    lines.extend([
        "",
        "## Recommendations",
        "- Examine individual failed payment records and their associated events.",
        "- Correlate failures with available timestamps, bank references, and gateway logs where those records exist.",
        "- Re-run the investigation after collecting additional evidence.",
        "",
        "## Data Quality",
        f"Unmatched failures: {investigation['data_quality']['unmatched_failure_count']}",
        "",
        "## Root Cause Status",
        "UNCONFIRMED",
    ])

    return {
        "verified_metrics": verified_metrics,
        "ai_interpretation": "\n".join(lines),
        "root_cause_status": "UNCONFIRMED",
    }

