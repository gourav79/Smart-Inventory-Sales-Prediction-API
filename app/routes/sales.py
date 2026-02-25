from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.entities import Product, Sale, User
from app.models.schemas import SaleCreate, SaleResponse
from app.services.dependencies import get_current_user


router = APIRouter(prefix="/sales", tags=["sales"])


@router.post("", response_model=SaleResponse, status_code=status.HTTP_201_CREATED)
def record_sale(
    payload: SaleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = db.query(Product).filter(Product.id == payload.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if product.stock < payload.quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient stock. Available: {product.stock}",
        )

    total_price = float(payload.quantity * product.price)
    sale = Sale(
        product_id=product.id,
        user_id=current_user.id,
        quantity=payload.quantity,
        total_price=total_price,
    )
    product.stock -= payload.quantity

    db.add(sale)
    db.commit()
    db.refresh(sale)
    return sale
