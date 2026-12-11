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
from .models import Book, ClassMember, Classroom, CourseBook, Profile, Role, RoleAssignment, User


EDITOR_ROLES = {"system_admin", "unit_admin", "lecturer", "author", "editor", "reviewer", "producer"}


def is_privileged_editor(roles: Iterable[str]) -> bool:
    return bool(EDITOR_ROLES.intersection(roles))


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


def ensure_book_access(
    book_access_scope: str,
    ctx: tuple[User | None, list[str]],
    db: Session | None = None,
    book_obj: Book | None = None,
) -> None:
    user, roles = ctx
    if book_access_scope == "public":
        return
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Giáo trình này yêu cầu đăng nhập tài khoản Trường Đại học Thủy lợi để truy cập.",
        )
    if is_privileged_editor(roles):
        return
    if book_access_scope in {"course", "restricted"} and db is not None and book_obj is not None:
        # Must be enrolled in a classroom associated with this book's courses (and org if specified)
        enrolled = (
            db.query(ClassMember.id)
            .join(Classroom, ClassMember.class_id == Classroom.id)
            .join(CourseBook, CourseBook.course_id == Classroom.course_id)
            .filter(ClassMember.user_id == user.id, CourseBook.book_id == book_obj.id)
            .first()
        )
        if book_access_scope == "restricted" and not enrolled:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Giáo trình giới hạn quyền truy cập theo lớp học phần hoặc đơn vị được phân quyền.",
            )
        if book_access_scope == "course" and not enrolled:
            # Allow if same organization profile and no explicit class restriction blocks, or require enrollment
            prof = db.query(Profile).filter(Profile.user_id == user.id).first()
            has_courses = db.query(CourseBook.id).filter(CourseBook.book_id == book_obj.id).first()
            if has_courses and not (prof and book_obj.organization_id and prof.organization_id == book_obj.organization_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Bạn chưa được ghi danh vào lớp học phần sử dụng giáo trình này.",
                )
