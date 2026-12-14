
from langchain_core.tools import tool
from app.db.session import SessionLocal
from app.services.investigation_service import run_investigation


@tool
def investigate_payment_failures(
    method: str = "UPI",
    window_minutes: int = 60,
) -> dict:
    """
    Investigate payment failures using recent and historical data.

    The historical baseline is fixed at 168 hours (7 days).
    """

    method = method.upper()

    if method not in {"UPI", "CARD", "NETBANKING", "WALLET"}:
        return {"error": "Unsupported payment method."}

    if not 5 <= window_minutes <= 1440:
        return {"error": "window_minutes must be between 5 and 1440."}

    db = SessionLocal()

    try:
        result = run_investigation(
            db=db,
            method=method,
            window_minutes=window_minutes,
            baseline_hours=168,
        )
        return result

    except Exception:
        return {"error": "Investigation failed. Please try again."}

    finally:
        db.close()
