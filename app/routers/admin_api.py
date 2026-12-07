import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.auth import require_admin
from app.database import get_db
from app.models import Order, Product, User
from app.routers.orders_api import serialize_order
from app.routers.products_api import serialize_product
from app.schemas import OrderStatusUpdateRequest, ProductCreateRequest, ProductUpdateRequest

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/metrics")
def get_admin_metrics(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    total_revenue = db.query(func.coalesce(func.sum(Order.total_amount), 0.0)).filter(
        Order.status != "CANCELLED"
    ).scalar()
    total_orders = db.query(func.count(Order.id)).scalar()
    total_products = db.query(func.count(Product.id)).scalar()
    low_stock_count = db.query(func.count(Product.id)).filter(Product.stock <= 5).scalar()
    pending_fulfillment = db.query(func.count(Order.id)).filter(
        Order.status.in_(["PAID", "PROCESSING"])
    ).scalar()

    return {
        "total_revenue": round(float(total_revenue or 0.0), 2),
        "total_orders": int(total_orders or 0),
        "total_products": int(total_products or 0),
        "low_stock_count": int(low_stock_count or 0),
        "pending_fulfillment": int(pending_fulfillment or 0),
    }


@router.post("/products", status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreateRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    sku = payload.sku.strip().upper()
    if db.query(Product).filter(Product.sku == sku).first():
        raise HTTPException(status_code=409, detail="A product with this SKU already exists.")

    product = Product(
        sku=sku,
        name=payload.name.strip(),
        brand=payload.brand.strip(),
        category=payload.category.strip(),
        car_make=payload.car_make.strip(),
        car_model=payload.car_model.strip(),
        year_range=payload.year_range.strip(),
        price=round(payload.price, 2),
        compare_at_price=round(payload.compare_at_price, 2) if payload.compare_at_price else None,
        stock=payload.stock,
        short_desc=payload.short_desc.strip(),
        specs_json=json.dumps(payload.specs),
        image_url=payload.image_url.strip(),
        is_featured=payload.is_featured,
        is_new_arrival=payload.is_new_arrival,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return serialize_product(product, db)


@router.patch("/products/{product_id}")
def update_product(
    product_id: int,
    payload: ProductUpdateRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")

    update_data = payload.model_dump(exclude_unset=True)
    if "specs" in update_data:
        product.specs_json = json.dumps(update_data.pop("specs") or {})

    for field, value in update_data.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return serialize_product(product, db)


@router.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")
    db.delete(product)
    db.commit()
    return {"ok": True}


@router.get("/orders")
def list_all_orders(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    orders = db.query(Order).order_by(Order.created_at.desc()).all()
    return {"items": [serialize_order(o) for o in orders]}


@router.patch("/orders/{order_id}/status")
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdateRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")
    order.status = payload.status
    db.commit()
    db.refresh(order)
    return serialize_order(order)
