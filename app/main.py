from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import APP_NAME
from app.database import Base, SessionLocal, engine
from app.routers import admin_api, auth_api, cart_api, orders_api, pages, products_api
from app.seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(title=APP_NAME, lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(pages.router)
app.include_router(auth_api.router)
app.include_router(products_api.router)
app.include_router(cart_api.router)
app.include_router(orders_api.router)
app.include_router(admin_api.router)
