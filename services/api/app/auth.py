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


def get_user_role_assignments(db: Session, user_id: str) -> list[tuple[str, str, str]]:
    """Return (role_name, scope_type, scope_id) tuples for a user."""
    rows = (
        db.query(Role.name, RoleAssignment.scope_type, RoleAssignment.scope_id)
        .join(RoleAssignment, RoleAssignment.role_id == Role.id)
        .filter(RoleAssignment.user_id == user_id)
        .all()
    )
    return [(r_name, st or "global", sid or "global") for r_name, st, sid in rows]


def has_system_admin_scope(db: Session, user: User | None, book_obj: Book | None = None) -> bool:
    """True only when user holds a global system_admin assignment or org-matching admin scope."""
    if user is None:
        return False
    for role_name, scope_type, scope_id in get_user_role_assignments(db, user.id):
        if role_name != "system_admin":
            continue
        if scope_type == "global":
            return True
        if book_obj is not None and scope_type == "organization" and book_obj.organization_id == scope_id:
            return True
    return False


def has_scoped_book_role(
    db: Session | None,
    user: User | None,
    roles: Iterable[str],
    book_obj: Book | None,
    allowed_roles: Iterable[str] = EDITOR_ROLES,
) -> bool:
    """Verify user holds an allowed role matching book_obj's book/course/department/unit/org scope."""
    if user is None or db is None:
        return False
    if "system_admin" in set(roles) and has_system_admin_scope(db, user, book_obj):
        return True
    if book_obj is None:
        return False

    allowed = set(allowed_roles)
    assignments = get_user_role_assignments(db, user.id)
    course_ids: list[str] | None = None

    for role_name, scope_type, scope_id in assignments:
        if role_name not in allowed:
            continue
        if scope_type == "book" and scope_id == book_obj.id:
            return True
        if role_name == "student":
            if scope_type == "course":
                if course_ids is None:
                    course_ids = [cb.course_id for cb in db.query(CourseBook).filter(CourseBook.book_id == book_obj.id).all()]
                if scope_id in course_ids:
                    return True
            continue
        if scope_type == "global" and role_name == "system_admin":
            return True
        if scope_type == "organization" and book_obj.organization_id and scope_id == book_obj.organization_id:
            return True
        if scope_type in {"academic_unit", "unit"} and book_obj.academic_unit_id and scope_id == book_obj.academic_unit_id:
            return True
        if scope_type == "department" and book_obj.department_id and scope_id == book_obj.department_id:
            return True
        if scope_type == "course":
            if course_ids is None:
                course_ids = [cb.course_id for cb in db.query(CourseBook).filter(CourseBook.book_id == book_obj.id).all()]
            if scope_id in course_ids:
                return True
    return False


def require_book_editor(
    db: Session,
    ctx: tuple[User | None, list[str]],
    book_obj: Book | None,
    allowed_roles: Iterable[str] = ("system_admin", *EDITOR_ROLES),
) -> User:
    """Require authenticated user with scoped editor/reviewer permission for book_obj."""
    user, roles = ctx
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Thao tác biên tập yêu cầu đăng nhập.",
        )
    if book_obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy giáo trình để kiểm tra phân quyền.",
        )
    if not has_scoped_book_role(db, user, roles, book_obj, allowed_roles=allowed_roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền biên tập hoặc kiểm duyệt đối với đơn vị/giáo trình này.",
        )
    return user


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
    if db is None or book_obj is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Không thể xác minh phạm vi truy cập giáo trình do thiếu ngữ cảnh dữ liệu.",
        )
    if has_system_admin_scope(db, user, book_obj):
        return
    if has_scoped_book_role(db, user, roles, book_obj, allowed_roles=("system_admin", *EDITOR_ROLES)):
        return

    if book_access_scope == "authenticated":
        return

    if book_access_scope == "course":
        course_ids = [cb.course_id for cb in db.query(CourseBook).filter(CourseBook.book_id == book_obj.id).all()]
        if not course_ids:
            if has_scoped_book_role(db, user, roles, book_obj, allowed_roles=("student", "lecturer")):
                return
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Giáo trình theo học phần chưa gắn lớp học phần hợp lệ cho bạn.",
            )
        enrolled = (
            db.query(ClassMember.id)
            .join(Classroom, ClassMember.class_id == Classroom.id)
            .filter(ClassMember.user_id == user.id, Classroom.course_id.in_(course_ids))
            .first()
        )
        teaching = (
            db.query(Classroom.id)
            .filter(Classroom.lecturer_id == user.id, Classroom.course_id.in_(course_ids))
            .first()
        )
        scoped_course = has_scoped_book_role(db, user, roles, book_obj, allowed_roles=("student", "lecturer"))
        if not enrolled and not teaching and not scoped_course:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bạn chưa được ghi danh vào lớp học phần sử dụng giáo trình này.",
            )
        return

    if book_access_scope == "restricted":
        if has_scoped_book_role(db, user, roles, book_obj, allowed_roles=("student", "lecturer")):
            return
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Giáo trình giới hạn quyền truy cập theo tài liệu hoặc đơn vị được phân quyền.",
        )

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Phạm vi truy cập giáo trình không hợp lệ.",
    )
