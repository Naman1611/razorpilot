from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.merchant import Merchant
from app.schemas.merchant import MerchantCreate, MerchantResponse

router = APIRouter(prefix="/api/v1/merchants", tags=["Merchants"])


@router.post("/", response_model=MerchantResponse, status_code=201)
def create_merchant(data: MerchantCreate, db: Session = Depends(get_db)):
    merchant = Merchant(
        name=data.name,
        category=data.category,
    )

    db.add(merchant)
    db.commit()
    db.refresh(merchant)

    return merchant


@router.get("/", response_model=list[MerchantResponse])
def get_merchants(db: Session = Depends(get_db)):
    return db.query(Merchant).order_by(Merchant.created_at.desc()).all()


@router.get("/{merchant_id}", response_model=MerchantResponse)
def get_merchant(merchant_id: str, db: Session = Depends(get_db)):
    merchant = db.query(Merchant).filter(
        Merchant.id == merchant_id
    ).first()

    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")

    return merchant
