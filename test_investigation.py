
from app.db.session import SessionLocal
from app.services.investigation_service import run_investigation

db = SessionLocal()

try:
    result = run_investigation(
        db=db,
        method="UPI",
        window_minutes=1440,
        baseline_hours=168,
    )

    print("\nRAW INVESTIGATION RESULTS:\n")
    from pprint import pprint
    pprint(result)

finally:
    db.close()
