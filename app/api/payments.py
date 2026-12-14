from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.payment import Payment
from app.models.merchant import Merchant
from app.schemas.payment import PaymentCreate, PaymentResponse

router = APIRouter(prefix="/api/v1/payments", tags=["Payments"])


@router.post("/", response_model=PaymentResponse, status_code=201)
def create_payment(data: PaymentCreate, db: Session = Depends(get_db)):
    merchant = db.query(Merchant).filter(
        Merchant.id == data.merchant_id
    ).first()

    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")

    if data.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")

    payment = Payment(**data.model_dump())

    db.add(payment)
    db.commit()
    db.refresh(payment)

    return payment


@router.get("/", response_model=list[PaymentResponse])
def get_payments(
    merchant_id: UUID | None = None,
    status: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Payment)

    if merchant_id:
        query = query.filter(Payment.merchant_id == merchant_id)

    if status:
        query = query.filter(Payment.status == status)

    return query.order_by(Payment.created_at.desc()).limit(limit).all()


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(payment_id: UUID, db: Session = Depends(get_db)):
    payment = db.query(Payment).filter(
        Payment.id == payment_id
    ).first()

    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    return payment
