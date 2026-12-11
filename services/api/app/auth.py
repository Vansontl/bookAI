"""Authentication, password hashing (bcrypt), JWT tokens, and RBAC guards."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Iterable

import bcrypt
import jwt
from fastapi import Depends, HTTPException, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .models import Role, RoleAssignment, User


bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except Exception:
        return False


def create_access_token(user: User, roles: list[str]) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user.id,
        "email": user.email,
        "name": user.full_name,
        "roles": roles,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.jwt_expire_minutes)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def get_user_roles(db: Session, user_id: str) -> list[str]:
    rows = (
        db.query(Role.name)
        .join(RoleAssignment, RoleAssignment.role_id == Role.id)
        .filter(RoleAssignment.user_id == user_id)
        .all()
    )
    return [r[0] for r in rows]


def get_current_user_optional(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    access_token: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> tuple[User | None, list[str]]:
    raw_token = creds.credentials if creds is not None else access_token
    if not raw_token:
        return None, ["guest"]
    try:
        payload = jwt.decode(
            raw_token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        user_id = payload.get("sub")
        if not user_id:
            return None, ["guest"]
        user = db.query(User).filter(User.id == user_id, User.is_active.is_(True)).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Tài khoản không hợp lệ hoặc đã bị khóa")
        roles = get_user_roles(db, user.id) or ["student"]
        return user, roles
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Phiên đăng nhập hết hạn hoặc không hợp lệ") from exc


def get_current_user_required(
    user_ctx: tuple[User | None, list[str]] = Depends(get_current_user_optional),
) -> tuple[User, list[str]]:
    user, roles = user_ctx
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Vui lòng đăng nhập để thực hiện chức năng này")
    return user, roles


def require_roles(*allowed_roles: str):
    allowed = set(allowed_roles)

    def _checker(ctx: tuple[User, list[str]] = Depends(get_current_user_required)) -> tuple[User, list[str]]:
        user, roles = ctx
        if "system_admin" in roles or allowed.intersection(roles):
            return user, roles
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Không đủ quyền truy cập. Yêu cầu một trong các vai trò: {', '.join(sorted(allowed))}",
        )

    return _checker


def ensure_book_access(book_access_scope: str, ctx: tuple[User | None, list[str]]) -> None:
    user, _ = ctx
    if book_access_scope == "public":
        return
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Giáo trình này yêu cầu đăng nhập tài khoản Trường Đại học Thủy lợi để truy cập.",
        )
