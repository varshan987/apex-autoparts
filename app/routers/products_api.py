import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.auth import require_user
from app.database import get_db
from app.models import Product, Review, User
from app.schemas import ReviewCreateRequest

router = APIRouter(prefix="/api/products", tags=["products"])


def serialize_product(product: Product, db: Session) -> dict:
    """Convert a Product ORM object into an API dictionary with specs and rating summary."""
    stats = (
        db.query(func.avg(Review.rating), func.count(Review.id))
        .filter(Review.product_id == product.id)
        .first()
    )
    avg_rating = round(float(stats[0]), 1) if stats and stats[0] is not None else 0.0
    review_count = int(stats[1]) if stats else 0

    try:
        specs = json.loads(product.specs_json or "{}")
    except json.JSONDecodeError:
        specs = {}

    return {
        "id": product.id,
        "sku": product.sku,
        "name": product.name,
        "brand": product.brand,
        "category": product.category,
        "car_make": product.car_make,
        "car_model": product.car_model,
        "year_range": product.year_range,
        "price": product.price,
        "compare_at_price": product.compare_at_price,
        "stock": product.stock,
        "short_desc": product.short_desc,
        "specs": specs,
        "image_url": product.image_url,
        "is_featured": product.is_featured,
        "is_new_arrival": product.is_new_arrival,
        "avg_rating": avg_rating,
        "review_count": review_count,
    }


@router.get("")
def list_products(
    q: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    make: Optional[str] = Query(None),
    model: Optional[str] = Query(None),
    in_stock: bool = Query(False),
    sort: str = Query("featured"),
    db: Session = Depends(get_db),
):
    query = db.query(Product)

    if q and q.strip():
        term = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Product.name.ilike(term),
                Product.sku.ilike(term),
                Product.brand.ilike(term),
                Product.category.ilike(term),
                Product.car_make.ilike(term),
                Product.car_model.ilike(term),
                Product.short_desc.ilike(term),
            )
        )

    if category and category != "All":
        query = query.filter(Product.category == category)

    if make and make != "All":
        query = query.filter(or_(Product.car_make == make, Product.car_make == "Universal"))

    if model and model != "All":
        query = query.filter(or_(Product.car_model == model, Product.car_make == "Universal"))

    if in_stock:
        query = query.filter(Product.stock > 0)

    if sort == "price_asc":
        query = query.order_by(Product.price.asc())
    elif sort == "price_desc":
        query = query.order_by(Product.price.desc())
    elif sort == "newest":
        query = query.order_by(Product.is_new_arrival.desc(), Product.id.desc())
    else:
        query = query.order_by(Product.is_featured.desc(), Product.id.asc())

    products = query.all()
    return {"items": [serialize_product(p, db) for p in products], "total": len(products)}


@router.get("/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")

    reviews = (
        db.query(Review)
        .filter(Review.product_id == product.id)
        .order_by(Review.created_at.desc())
        .all()
    )
    related = (
        db.query(Product)
        .filter(Product.category == product.category, Product.id != product.id)
        .limit(4)
        .all()
    )

    data = serialize_product(product, db)
    data["reviews"] = [
        {
            "id": r.id,
            "user_name": r.user.name if r.user else "Verified Buyer",
            "rating": r.rating,
            "title": r.title,
            "comment": r.comment,
            "created_at": r.created_at.isoformat(),
        }
        for r in reviews
    ]
    data["related"] = [serialize_product(r, db) for r in related]
    return data


@router.post("/{product_id}/reviews", status_code=status.HTTP_201_CREATED)
def add_review(
    product_id: int,
    payload: ReviewCreateRequest,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")

    review = Review(
        product_id=product.id,
        user_id=user.id,
        rating=payload.rating,
        title=payload.title.strip(),
        comment=payload.comment.strip(),
    )
    db.add(review)
    db.commit()
    db.refresh(review)

    return {
        "id": review.id,
        "user_name": user.name,
        "rating": review.rating,
        "title": review.title,
        "comment": review.comment,
        "created_at": review.created_at.isoformat(),
    }
