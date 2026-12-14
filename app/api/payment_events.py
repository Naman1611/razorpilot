from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.payment import Payment
from app.models.payment_event import PaymentEvent
from app.schemas.payment_event import (
    PaymentEventCreate,
    PaymentEventResponse,
)

router = APIRouter(prefix="/api/v1", tags=["Payment Events"])


@router.post(
    "/payments/{payment_id}/events",
    response_model=PaymentEventResponse,
    status_code=201,
)
def create_payment_event(
    payment_id: UUID,
    data: PaymentEventCreate,
    db: Session = Depends(get_db),
):
    if data.payment_id != payment_id:
        raise HTTPException(
            status_code=400,
            detail="Payment ID in URL and request body do not match",
        )

    payment = db.query(Payment).filter(
        Payment.id == payment_id
    ).first()

    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    event = PaymentEvent(
        payment_id=payment_id,
        event_type=data.event_type,
        failure_code=data.failure_code,
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    return event


@router.get(
    "/payments/{payment_id}/events",
    response_model=list[PaymentEventResponse],
)
def get_payment_events(
    payment_id: UUID,
    db: Session = Depends(get_db),
):
    payment = db.query(Payment).filter(
        Payment.id == payment_id
    ).first()

    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    return (
        db.query(PaymentEvent)
        .filter(PaymentEvent.payment_id == payment_id)
        .order_by(PaymentEvent.created_at.asc())
        .all()
    )
