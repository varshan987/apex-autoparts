from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import require_user
from app.database import get_db
from app.models import CartItem, Product, User
from app.schemas import CartAddRequest, CartUpdateRequest

router = APIRouter(prefix="/api/cart", tags=["cart"])


def build_cart_summary(user: User, db: Session) -> dict:
    """Compute cart line items and pricing breakdown for the authenticated user."""
    rows = (
        db.query(CartItem)
        .filter(CartItem.user_id == user.id)
        .order_by(CartItem.id.asc())
        .all()
    )
    items = []
    subtotal = 0.0
    item_count = 0

    for row in rows:
        product = row.product
        if not product:
            continue
        line_total = round(product.price * row.quantity, 2)
        subtotal += line_total
        item_count += row.quantity
        items.append(
            {
                "id": row.id,
                "product_id": product.id,
                "sku": product.sku,
                "name": product.name,
                "brand": product.brand,
                "car_fitment": f"{product.car_make} {product.car_model}",
                "price": product.price,
                "stock": product.stock,
                "image_url": product.image_url,
                "quantity": row.quantity,
                "line_total": line_total,
            }
        )

    subtotal = round(subtotal, 2)
    shipping_cost = 0.0 if (subtotal == 0 or subtotal >= 2500.0) else 199.0
    tax_amount = round(subtotal * 0.18, 2)
    total = round(subtotal + shipping_cost + tax_amount, 2)

    return {
        "items": items,
        "item_count": item_count,
        "subtotal": subtotal,
        "shipping_cost": shipping_cost,
        "tax_amount": tax_amount,
        "total": total,
        "free_shipping_threshold": 2500.0,
    }


@router.get("")
def get_cart(user: User = Depends(require_user), db: Session = Depends(get_db)):
    return build_cart_summary(user, db)


@router.post("")
def add_to_cart(
    payload: CartAddRequest,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    product = db.query(Product).filter(Product.id == payload.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")
    if product.stock <= 0:
        raise HTTPException(status_code=400, detail="This item is currently out of stock.")

    existing = (
        db.query(CartItem)
        .filter(CartItem.user_id == user.id, CartItem.product_id == product.id)
        .first()
    )
    new_qty = payload.quantity + (existing.quantity if existing else 0)
    if new_qty > product.stock:
        raise HTTPException(
            status_code=400,
            detail=f"Only {product.stock} unit(s) available in stock.",
        )

    if existing:
        existing.quantity = new_qty
    else:
        db.add(CartItem(user_id=user.id, product_id=product.id, quantity=new_qty))

    db.commit()
    return build_cart_summary(user, db)


@router.patch("/{item_id}")
def update_cart_item(
    item_id: int,
    payload: CartUpdateRequest,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(CartItem)
        .filter(CartItem.id == item_id, CartItem.user_id == user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found.")

    if payload.quantity == 0:
        db.delete(item)
        db.commit()
        return build_cart_summary(user, db)

    if payload.quantity > item.product.stock:
        raise HTTPException(
            status_code=400,
            detail=f"Only {item.product.stock} unit(s) available in stock.",
        )

    item.quantity = payload.quantity
    db.commit()
    return build_cart_summary(user, db)


@router.delete("/{item_id}")
def remove_cart_item(
    item_id: int,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    item = (
        db.query(CartItem)
        .filter(CartItem.id == item_id, CartItem.user_id == user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found.")

    db.delete(item)
    db.commit()
    return build_cart_summary(user, db)
