"""Authentication and profile routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from ..auth import (
    create_access_token,
    get_current_user_required,
    get_user_roles,
    hash_password,
    verify_password,
)
from ..database import get_db
from ..models import AuditLog, Profile, Role, RoleAssignment, User


router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    student_or_staff_code: str | None = None


@router.post("/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.lower().strip()).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email hoặc mật khẩu không đúng.")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Tài khoản đã bị khóa.")
    roles = get_user_roles(db, user.id) or ["student"]
    token = create_access_token(user, roles)
    db.add(AuditLog(actor_user_id=user.id, action="login", entity_type="user", entity_id=user.id))
    db.commit()
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "roles": roles,
        },
    }


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    email = body.email.lower().strip()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email đã tồn tại trong hệ thống.")
    if len(body.password) < 6:
        raise HTTPException(status_code=400, detail="Mật khẩu tối thiểu 6 ký tự.")
    user = User(email=email, password_hash=hash_password(body.password), full_name=body.full_name.strip())
    db.add(user)
    db.flush()
    db.add(Profile(user_id=user.id, student_or_staff_code=body.student_or_staff_code))
    student_role = db.query(Role).filter(Role.name == "student").first()
    if student_role:
        db.add(RoleAssignment(user_id=user.id, role_id=student_role.id, scope_type="global", scope_id="global"))
    db.commit()
    roles = ["student"]
    return {
        "access_token": create_access_token(user, roles),
        "token_type": "bearer",
        "user": {"id": user.id, "email": user.email, "full_name": user.full_name, "roles": roles},
    }


@router.get("/me")
def me(ctx: tuple[User, list[str]] = Depends(get_current_user_required)):
    user, roles = ctx
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "roles": roles,
        "preferred_learning_mode": user.profile.preferred_learning_mode if user.profile else "visual",
    }
