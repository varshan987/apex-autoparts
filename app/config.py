import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = os.getenv("APP_NAME", "Apex AutoParts")
SECRET_KEY = os.getenv("SECRET_KEY", "apex-autoparts-dev-secret-2026-x9k2")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./apex_autoparts.db")
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")
SESSION_COOKIE_NAME = "apex_session"
