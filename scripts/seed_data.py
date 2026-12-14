import random
import uuid
from datetime import datetime, timedelta, timezone

from app.db.session import SessionLocal
from app.models.merchant import Merchant
from app.models.payment import Payment
from app.models.payment_event import PaymentEvent


RNG = random.Random(42)
NAMESPACE = uuid.UUID("a54f9a13-63d0-4f85-a40a-2e9a72a9b631")

MERCHANT_COUNT = 20
PAYMENT_COUNT = 5000

METHODS = ["UPI", "CARD", "NETBANKING", "WALLET"]

FAILURE_CODES = [
    "UPI_TIMEOUT",
    "BANK_DECLINED",
    "INSUFFICIENT_FUNDS",
    "NETWORK_ERROR",
]


def stable_id(value):
    return uuid.uuid5(NAMESPACE, value)


def seed_database():
    db = SessionLocal()

    try:
        now = datetime.now(timezone.utc)

        # Create deterministic merchant IDs.
        merchants = []
        for i in range(1, MERCHANT_COUNT + 1):
            merchant_id = stable_id(f"merchant-{i}")

            existing = db.get(Merchant, merchant_id)

            if existing:
                merchants.append(existing)
            else:
                merchant = Merchant(
                    id=merchant_id,
                    name=f"Demo Merchant {i:03d}",
                    category=RNG.choice(
                        ["E-commerce", "Travel", "Food", "Education"]
                    ),
                )
                db.add(merchant)
                merchants.append(merchant)

        db.flush()

        # Find existing synthetic payment IDs.
        payment_ids = [
            stable_id(f"payment-{i}")
            for i in range(PAYMENT_COUNT)
        ]

        existing_payments = set(
            db.query(Payment.id)
            .filter(Payment.id.in_(payment_ids))
            .all()
        )
        existing_payments = {row[0] for row in existing_payments}

        existing_events = {
            row[0] for row in db.query(PaymentEvent.id).all()
        }

        payment_count = 0
        event_count = 0

        for i in range(PAYMENT_COUNT):
            payment_id = stable_id(f"payment-{i}")

            if payment_id in existing_payments:
                continue

            # First 300 records simulate a recent UPI spike.
            if i < 300:
                method = "UPI"
                created_at = now - timedelta(
                    minutes=RNG.uniform(0, 60)
                )
                failure_probability = 0.35
            else:
                method = RNG.choices(
                    METHODS,
                    weights=[45, 30, 15, 10],
                )[0]

                created_at = now - timedelta(
                    seconds=RNG.uniform(3600, 7 * 24 * 3600)
                )

                failure_probability = (
                    0.08 if method == "UPI" else 0.05
                )

            if RNG.random() < 0.03:
                status = "pending"
            elif RNG.random() < failure_probability:
                status = "failed"
            else:
                status = "success"

            payment = Payment(
                id=payment_id,
                merchant_id=merchants[i % MERCHANT_COUNT].id,
                amount=RNG.randint(1000, 500000),
                currency="INR",
                method=method,
                status=status,
                created_at=created_at,
            )

            db.add(payment)
            payment_count += 1

            # Every payment gets a creation event.
            events = [
                (
                    "created",
                    "payment.created",
                    None,
                    created_at,
                )
            ]

            if status == "failed":
                failure_code = RNG.choice(FAILURE_CODES)

                events.append((
                    "terminal",
                    "payment.failed",
                    failure_code,
                    created_at + timedelta(seconds=RNG.randint(1, 20)),
                ))

            elif status == "success":
                events.append((
                    "terminal",
                    "payment.success",
                    None,
                    created_at + timedelta(seconds=RNG.randint(1, 20)),
                ))

            else:
                events.append((
                    "terminal",
                    "payment.processing",
                    None,
                    created_at + timedelta(seconds=1),
                ))

            for suffix, event_type, failure_code, event_time in events:
                event_id = stable_id(
                    f"event-{payment_id}-{suffix}"
                )

                if event_id in existing_events:
                    continue

                db.add(PaymentEvent(
                    id=event_id,
                    payment_id=payment_id,
                    event_type=event_type,
                    failure_code=failure_code,
                    created_at=event_time,
                ))

                existing_events.add(event_id)
                event_count += 1

        db.commit()

        print("Synthetic data seeding completed!")
        print(f"New payments inserted: {payment_count}")
        print(f"New events inserted: {event_count}")
        print(f"Merchants available: {MERCHANT_COUNT}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
