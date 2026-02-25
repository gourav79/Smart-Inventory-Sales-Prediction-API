from collections import defaultdict
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.entities import Product, Sale, User
from app.models.schemas import (
    LowStockItem,
    LowStockResponse,
    MonthlySalesItem,
    MonthlySalesResponse,
    PredictionItem,
    PredictionResponse,
)
from app.services.dependencies import get_current_user


router = APIRouter(prefix="/reports", tags=["reports"])


def month_key(value: datetime) -> str:
    return value.strftime("%Y-%m")


@router.get("/low-stock", response_model=LowStockResponse)
def low_stock_alert(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    products = (
        db.query(Product)
        .filter(Product.stock <= Product.low_stock_threshold)
        .order_by(Product.stock.asc())
        .all()
    )
    items = [
        LowStockItem(
            product_id=p.id,
            name=p.name,
            sku=p.sku,
            stock=p.stock,
            low_stock_threshold=p.low_stock_threshold,
        )
        for p in products
    ]
    return LowStockResponse(items=items)


@router.get("/monthly-sales", response_model=MonthlySalesResponse)
def monthly_sales_report(
    months: int = 6,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    months = max(1, min(months, 24))
    sales = db.query(Sale).order_by(Sale.sold_at.asc()).all()
    products = {p.id: p.name for p in db.query(Product).all()}

    bucket: dict[tuple[int, str], dict[str, float]] = defaultdict(
        lambda: {"qty": 0, "revenue": 0.0}
    )
    for sale in sales:
        key = (sale.product_id, month_key(sale.sold_at))
        bucket[key]["qty"] += sale.quantity
        bucket[key]["revenue"] += float(sale.total_price)

    sorted_rows = sorted(bucket.items(), key=lambda row: row[0][1], reverse=True)
    items: list[MonthlySalesItem] = []
    seen_months: set[str] = set()
    for (product_id, month), totals in sorted_rows:
        if month not in seen_months and len(seen_months) >= months:
            continue
        seen_months.add(month)
        items.append(
            MonthlySalesItem(
                product_id=product_id,
                product_name=products.get(product_id, "Unknown"),
                month=month,
                total_quantity=int(totals["qty"]),
                total_revenue=round(float(totals["revenue"]), 2),
            )
        )
    return MonthlySalesResponse(items=items)


@router.get("/predict-stock", response_model=PredictionResponse)
def predict_next_month_stock(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    sales = db.query(Sale).all()
    products = db.query(Product).all()

    now = datetime.now(timezone.utc)
    month_labels = []
    year = now.year
    month = now.month
    for _ in range(3):
        month_labels.append(f"{year:04d}-{month:02d}")
        month -= 1
        if month == 0:
            month = 12
            year -= 1

    per_product_month_qty: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for sale in sales:
        label = month_key(sale.sold_at)
        if label in month_labels:
            per_product_month_qty[sale.product_id][label] += sale.quantity

    items = []
    for product in products:
        values = [per_product_month_qty[product.id].get(m, 0) for m in month_labels]
        avg = sum(values) / 3
        items.append(
            PredictionItem(
                product_id=product.id,
                product_name=product.name,
                avg_last_3_months=round(avg, 2),
                predicted_next_month_stock=int(round(avg)),
            )
        )

    return PredictionResponse(items=items)
