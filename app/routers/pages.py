from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.auth import get_optional_user
from app.database import get_db
from app.models import CartItem, Order, Product, Review, User
from app.routers.cart_api import build_cart_summary
from app.routers.orders_api import serialize_order
from app.routers.products_api import serialize_product

router = APIRouter(tags=["pages"])
templates = Jinja2Templates(directory="templates")


def _base_context(request: Request, user: Optional[User], db: Session) -> dict:
    cart_count = 0
    if user:
        cart_count = (
            db.query(func.coalesce(func.sum(CartItem.quantity), 0))
            .filter(CartItem.user_id == user.id)
            .scalar()
        ) or 0

    categories = [r[0] for r in db.query(Product.category).distinct().order_by(Product.category).all()]
    makes = [r[0] for r in db.query(Product.car_make).distinct().order_by(Product.car_make).all()]
    models = [r[0] for r in db.query(Product.car_model).distinct().order_by(Product.car_model).all()]

    return {
        "request": request,
        "user": user,
        "cart_count": int(cart_count),
        "categories": categories,
        "makes": makes,
        "models": models,
    }


@router.get("/", response_class=HTMLResponse)
def home_page(
    request: Request,
    q: str = "",
    category: str = "All",
    make: str = "All",
    model: str = "All",
    sort: str = "featured",
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    ctx = _base_context(request, user, db)
    ctx.update({"q": q, "selected_category": category, "selected_make": make, "selected_model": model, "sort": sort})
    return templates.TemplateResponse(request, "index.html", ctx)


@router.get("/products/{product_id}", response_class=HTMLResponse)
def product_detail_page(
    product_id: int,
    request: Request,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Part not found.")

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

    ctx = _base_context(request, user, db)
    ctx["product"] = serialize_product(product, db)
    ctx["reviews"] = reviews
    ctx["related"] = [serialize_product(r, db) for r in related]
    return templates.TemplateResponse(request, "product_detail.html", ctx)


@router.get("/auth", response_class=HTMLResponse)
def auth_page(
    request: Request,
    next: str = "/",
    tab: str = "login",
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    if user:
        return RedirectResponse(url=next or "/", status_code=302)
    ctx = _base_context(request, user, db)
    ctx.update({"next_url": next, "active_tab": tab})
    return templates.TemplateResponse(request, "auth.html", ctx)


@router.get("/cart", response_class=HTMLResponse)
def cart_page(
    request: Request,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    if not user:
        return RedirectResponse(url="/auth?next=/cart", status_code=302)
    ctx = _base_context(request, user, db)
    ctx["cart"] = build_cart_summary(user, db)
    return templates.TemplateResponse(request, "cart.html", ctx)


@router.get("/checkout", response_class=HTMLResponse)
def checkout_page(
    request: Request,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    if not user:
        return RedirectResponse(url="/auth?next=/checkout", status_code=302)
    cart = build_cart_summary(user, db)
    if not cart["items"]:
        return RedirectResponse(url="/cart", status_code=302)
    ctx = _base_context(request, user, db)
    ctx["cart"] = cart
    return templates.TemplateResponse(request, "checkout.html", ctx)


@router.get("/order-success/{order_number}", response_class=HTMLResponse)
def order_success_page(
    order_number: str,
    request: Request,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    if not user:
        return RedirectResponse(url="/auth", status_code=302)
    order = db.query(Order).filter(Order.order_number == order_number).first()
    if not order or (order.user_id != user.id and user.role != "ADMIN"):
        raise HTTPException(status_code=404, detail="Order not found.")
    ctx = _base_context(request, user, db)
    ctx["order"] = serialize_order(order)
    return templates.TemplateResponse(request, "order_success.html", ctx)


@router.get("/orders", response_class=HTMLResponse)
def orders_page(
    request: Request,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    if not user:
        return RedirectResponse(url="/auth?next=/orders", status_code=302)
    orders = (
        db.query(Order)
        .filter(Order.user_id == user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    ctx = _base_context(request, user, db)
    ctx["orders"] = [serialize_order(o) for o in orders]
    return templates.TemplateResponse(request, "orders.html", ctx)


@router.get("/admin", response_class=HTMLResponse)
def admin_page(
    request: Request,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    if not user:
        return RedirectResponse(url="/auth?next=/admin", status_code=302)
    if user.role != "ADMIN":
        return RedirectResponse(url="/", status_code=302)

    ctx = _base_context(request, user, db)
    products = db.query(Product).order_by(Product.id.desc()).all()
    orders = db.query(Order).order_by(Order.created_at.desc()).all()
    ctx["products"] = [serialize_product(p, db) for p in products]
    ctx["orders"] = [serialize_order(o) for o in orders]
    return templates.TemplateResponse(request, "admin.html", ctx)
