from typing import Optional
import bcrypt
from fastapi import Depends, HTTPException, Request, status
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from sqlalchemy.orm import Session

from app.config import SECRET_KEY, SESSION_COOKIE_NAME
from app.database import get_db
from app.models import User

_serializer = URLSafeTimedSerializer(SECRET_KEY)
SESSION_MAX_AGE_SECONDS = 60 * 60 * 24 * 7  # 7 days


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def create_session_token(user_id: int, role: str) -> str:
    """Sign a session payload containing user ID and role."""
    return _serializer.dumps({"uid": user_id, "role": role})


def decode_session_token(token: str) -> Optional[dict]:
    """Decode and validate a signed session cookie token."""
    try:
        return _serializer.loads(token, max_age=SESSION_MAX_AGE_SECONDS)
    except (BadSignature, SignatureExpired):
        return None


def get_optional_user(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    """Return the authenticated User if a valid session cookie is present, else None."""
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if not token:
        return None
    payload = decode_session_token(token)
    if not payload or "uid" not in payload:
        return None
    return db.query(User).filter(User.id == payload["uid"]).first()


def require_user(user: Optional[User] = Depends(get_optional_user)) -> User:
    """Require an authenticated user for API routes."""
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please sign in.",
        )
    return user


def require_admin(user: User = Depends(require_user)) -> User:
    """Require an authenticated user with ADMIN role."""
    if user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required.",
        )
    return user
