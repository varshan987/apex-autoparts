import secrets
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import require_user
from app.database import get_db
from app.models import CartItem, Order, OrderItem, Product, User
from app.schemas import CheckoutRequest

router = APIRouter(prefix="/api/orders", tags=["orders"])


def serialize_order(order: Order) -> dict:
    return {
        "id": order.id,
        "order_number": order.order_number,
        "tracking_number": order.tracking_number,
        "customer_name": order.customer_name,
        "customer_email": order.customer_email,
        "phone": order.phone,
        "shipping_address": order.shipping_address,
        "billing_address": order.billing_address,
        "payment_method": order.payment_method,
        "payment_ref": order.payment_ref,
        "subtotal": order.subtotal,
        "shipping_cost": order.shipping_cost,
        "tax_amount": order.tax_amount,
        "total_amount": order.total_amount,
        "status": order.status,
        "created_at": order.created_at.isoformat(),
        "items": [
            {
                "id": it.id,
                "product_id": it.product_id,
                "product_name": it.product_name,
                "product_sku": it.product_sku,
                "quantity": it.quantity,
                "unit_price": it.unit_price,
                "line_total": round(it.quantity * it.unit_price, 2),
            }
            for it in order.items
        ],
    }


@router.post("/checkout", status_code=status.HTTP_201_CREATED)
def process_checkout(
    payload: CheckoutRequest,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    cart_rows = (
        db.query(CartItem)
        .filter(CartItem.user_id == user.id)
        .all()
    )
    if not cart_rows:
        raise HTTPException(status_code=400, detail="Your cart is empty.")

    subtotal = 0.0
    validated_items = []

    for row in cart_rows:
        product = db.query(Product).filter(Product.id == row.product_id).first()
        if not product:
            raise HTTPException(status_code=400, detail="One of the items in your cart is no longer available.")
        if product.stock < row.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for {product.name} ({product.stock} left).",
            )
        subtotal += product.price * row.quantity
        validated_items.append((row, product))

    subtotal = round(subtotal, 2)
    shipping_cost = 0.0 if subtotal >= 2500.0 else 199.0
    tax_amount = round(subtotal * 0.18, 2)
    total_amount = round(subtotal + shipping_cost + tax_amount, 2)

    year = datetime.now(timezone.utc).year
    suffix = secrets.token_hex(3).upper()
    order_number = f"ORD-{year}-{suffix}"
    tracking_number = f"TRK-APX-{secrets.randbelow(90000) + 10000}"
    payment_suffix = f"-{payload.card_last4}" if payload.card_last4 else ""
    payment_ref = f"PAY-{secrets.token_hex(4).upper()}-{payload.payment_method}{payment_suffix}"

    billing = (payload.billing_address or "").strip() or payload.shipping_address.strip()

    order = Order(
        order_number=order_number,
        tracking_number=tracking_number,
        user_id=user.id,
        customer_name=payload.customer_name.strip(),
        customer_email=payload.customer_email.strip().lower(),
        phone=payload.phone.strip(),
        shipping_address=payload.shipping_address.strip(),
        billing_address=billing,
        payment_method=payload.payment_method,
        payment_ref=payment_ref,
        subtotal=subtotal,
        shipping_cost=shipping_cost,
        tax_amount=tax_amount,
        total_amount=total_amount,
        status="PAID",
    )
    db.add(order)
    db.flush()

    for row, product in validated_items:
        product.stock -= row.quantity
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                product_sku=product.sku,
                quantity=row.quantity,
                unit_price=product.price,
            )
        )
        db.delete(row)

    db.commit()
    db.refresh(order)
    return serialize_order(order)


@router.get("")
def list_my_orders(user: User = Depends(require_user), db: Session = Depends(get_db)):
    orders = (
        db.query(Order)
        .filter(Order.user_id == user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return {"items": [serialize_order(o) for o in orders]}


@router.get("/{order_number}")
def get_order_detail(
    order_number: str,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    order = db.query(Order).filter(Order.order_number == order_number).first()
    if not order or (order.user_id != user.id and user.role != "ADMIN"):
        raise HTTPException(status_code=404, detail="Order not found.")
    return serialize_order(order)
