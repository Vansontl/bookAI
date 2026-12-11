"""SQLAlchemy ORM Models for TLU SmartBook Studio v2.0 (Multi-Textbook Architecture)."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def new_id() -> str:
    return str(uuid.uuid4())


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


# --- 1. Organization & RBAC ---

class Organization(Base):
    __tablename__ = "organizations"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AcademicUnit(Base):
    __tablename__ = "academic_units"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    organization_id: Mapped[str] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"))
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)


class Department(Base):
    __tablename__ = "departments"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    academic_unit_id: Mapped[str] = mapped_column(ForeignKey("academic_units.id", ondelete="CASCADE"))
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)


class Course(Base):
    __tablename__ = "courses"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    department_id: Mapped[str | None] = mapped_column(ForeignKey("departments.id", ondelete="SET NULL"))
    course_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    credits: Mapped[int] = mapped_column(Integer, default=3)
    domain: Mapped[str] = mapped_column(String(64), default="generic_textbook")


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    profile: Mapped["Profile | None"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")
    roles: Mapped[list["RoleAssignment"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class Profile(Base):
    __tablename__ = "profiles"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    organization_id: Mapped[str | None] = mapped_column(ForeignKey("organizations.id", ondelete="SET NULL"))
    department_id: Mapped[str | None] = mapped_column(ForeignKey("departments.id", ondelete="SET NULL"))
    student_or_staff_code: Mapped[str | None] = mapped_column(String(64))
    preferred_learning_mode: Mapped[str] = mapped_column(String(32), default="visual")
    bio: Mapped[str | None] = mapped_column(Text)
    user: Mapped["User"] = relationship(back_populates="profile")


class Role(Base):
    __tablename__ = "roles"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)


class RoleAssignment(Base):
    __tablename__ = "role_assignments"
    __table_args__ = (UniqueConstraint("user_id", "role_id", "scope_type", "scope_id"),)
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    role_id: Mapped[str] = mapped_column(ForeignKey("roles.id", ondelete="CASCADE"))
    scope_type: Mapped[str] = mapped_column(String(32), default="global")
    scope_id: Mapped[str] = mapped_column(String(64), default="global")

    user: Mapped["User"] = relationship(back_populates="roles")
    role: Mapped["Role"] = relationship()


# --- 2. Books, Versions, Immutable Sources, Structure ---

class Book(Base):
    __tablename__ = "books"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    slug: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    subtitle: Mapped[str | None] = mapped_column(String(512))
    domain: Mapped[str] = mapped_column(String(64), default="generic_textbook")
    language: Mapped[str] = mapped_column(String(16), default="vi")
    authors_json: Mapped[list[Any]] = mapped_column(JSON, default=list)
    publisher_info_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    description: Mapped[str | None] = mapped_column(Text)
    learning_objectives_json: Mapped[list[str]] = mapped_column(JSON, default=list)
    cover_image_url: Mapped[str | None] = mapped_column(String(512))
    cover_is_official: Mapped[bool] = mapped_column(Boolean, default=False)
    access_scope: Mapped[str] = mapped_column(String(32), default="public")  # public | authenticated | course | restricted
    organization_id: Mapped[str | None] = mapped_column(ForeignKey("organizations.id", ondelete="SET NULL"))
    academic_unit_id: Mapped[str | None] = mapped_column(ForeignKey("academic_units.id", ondelete="SET NULL"))
    department_id: Mapped[str | None] = mapped_column(ForeignKey("departments.id", ondelete="SET NULL"))
    license_type: Mapped[str] = mapped_column(String(64), default="institutional_education")
    status: Mapped[str] = mapped_column(String(32), default="draft")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    versions: Mapped[list["BookVersion"]] = relationship(back_populates="book", cascade="all, delete-orphan")


class CourseBook(Base):
    __tablename__ = "course_books"
    __table_args__ = (UniqueConstraint("course_id", "book_id"),)
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    course_id: Mapped[str] = mapped_column(ForeignKey("courses.id", ondelete="CASCADE"))
    book_id: Mapped[str] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"))
    is_primary: Mapped[bool] = mapped_column(Boolean, default=True)


class BookVersion(Base):
    __tablename__ = "book_versions"
    __table_args__ = (UniqueConstraint("book_id", "version_label"),)
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_id: Mapped[str] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"))
    version_label: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="draft")  # draft | pending_review | approved | published | archived
    approved_pdf_path: Mapped[str | None] = mapped_column(String(512))
    approved_pdf_sha256: Mapped[str | None] = mapped_column(String(128))
    total_pdf_pages: Mapped[int] = mapped_column(Integer, default=0)
    total_chapters: Mapped[int] = mapped_column(Integer, default=0)
    printed_page_note: Mapped[str | None] = mapped_column(Text)
    is_current: Mapped[bool] = mapped_column(Boolean, default=False)
    parent_version_id: Mapped[str | None] = mapped_column(String(64))
    rollback_from_version_id: Mapped[str | None] = mapped_column(String(64))
    storage_dir: Mapped[str | None] = mapped_column(String(512))
    source_bundle_sha256: Mapped[str | None] = mapped_column(String(128))
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    book: Mapped["Book"] = relationship(back_populates="versions")
    chapters: Mapped[list["Chapter"]] = relationship(back_populates="book_version", cascade="all, delete-orphan")


class SourceFile(Base):
    __tablename__ = "source_files"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"))
    chapter_number: Mapped[int | None] = mapped_column(Integer)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(512), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(128), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    is_immutable: Mapped[bool] = mapped_column(Boolean, default=True)
    imported_by: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    imported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Chapter(Base):
    __tablename__ = "chapters"
    __table_args__ = (UniqueConstraint("book_version_id", "chapter_number"),)
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"))
    chapter_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    summary: Mapped[str | None] = mapped_column(Text)
    pdf_page_start: Mapped[int | None] = mapped_column(Integer)
    pdf_page_end: Mapped[int | None] = mapped_column(Integer)
    printed_page_start: Mapped[int | None] = mapped_column(Integer)
    printed_page_end: Mapped[int | None] = mapped_column(Integer)

    book_version: Mapped["BookVersion"] = relationship(back_populates="chapters")


class Section(Base):
    __tablename__ = "sections"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    chapter_id: Mapped[str] = mapped_column(ForeignKey("chapters.id", ondelete="CASCADE"), index=True)
    parent_section_id: Mapped[str | None] = mapped_column(ForeignKey("sections.id", ondelete="SET NULL"))
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    level: Mapped[int] = mapped_column(Integer, default=2)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    pdf_page_index: Mapped[int | None] = mapped_column(Integer)
    printed_page_number: Mapped[int | None] = mapped_column(Integer)
    bbox_json: Mapped[list[float] | None] = mapped_column(JSON)


class Page(Base):
    __tablename__ = "pages"
    __table_args__ = (UniqueConstraint("book_version_id", "pdf_page_index"),)
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"), index=True)
    chapter_id: Mapped[str | None] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"))
    pdf_page_index: Mapped[int] = mapped_column(Integer, nullable=False)
    printed_page_number: Mapped[int | None] = mapped_column(Integer)
    width_pt: Mapped[float] = mapped_column(Float, default=595.35)
    height_pt: Mapped[float] = mapped_column(Float, default=842.0)
    text_content: Mapped[str] = mapped_column(Text, default="")
    text_normalized: Mapped[str] = mapped_column(Text, default="")


class TextBlock(Base):
    __tablename__ = "text_blocks"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    page_id: Mapped[str | None] = mapped_column(ForeignKey("pages.id", ondelete="CASCADE"), index=True)
    section_id: Mapped[str | None] = mapped_column(ForeignKey("sections.id", ondelete="SET NULL"))
    block_order: Mapped[int] = mapped_column(Integer, default=0)
    style_name: Mapped[str | None] = mapped_column(String(64))
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    categories_json: Mapped[list[str]] = mapped_column(JSON, default=list)
    proposed_resources_json: Mapped[list[str]] = mapped_column(JSON, default=list)
    proposal_rationale: Mapped[str | None] = mapped_column(Text)
    bbox_json: Mapped[list[float] | None] = mapped_column(JSON)


class Figure(Base):
    __tablename__ = "figures"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"), index=True)
    chapter_id: Mapped[str | None] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"))
    section_id: Mapped[str | None] = mapped_column(ForeignKey("sections.id", ondelete="SET NULL"))
    figure_code: Mapped[str] = mapped_column(String(64), nullable=False)
    caption: Mapped[str] = mapped_column(Text, nullable=False)
    pdf_page_index: Mapped[int | None] = mapped_column(Integer)
    printed_page_number: Mapped[int | None] = mapped_column(Integer)
    bbox_json: Mapped[list[float] | None] = mapped_column(JSON)
    extracted_image_paths_json: Mapped[list[str]] = mapped_column(JSON, default=list)


class TableCatalog(Base):
    __tablename__ = "tables_catalog"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"), index=True)
    chapter_id: Mapped[str | None] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"))
    table_code: Mapped[str] = mapped_column(String(64), nullable=False)
    caption: Mapped[str] = mapped_column(Text, nullable=False)
    pdf_page_index: Mapped[int | None] = mapped_column(Integer)
    printed_page_number: Mapped[int | None] = mapped_column(Integer)
    preview_rows_json: Mapped[list[Any]] = mapped_column(JSON, default=list)
    bbox_json: Mapped[list[float] | None] = mapped_column(JSON)


class Equation(Base):
    __tablename__ = "equations"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"), index=True)
    chapter_id: Mapped[str | None] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"))
    equation_number: Mapped[str | None] = mapped_column(String(64))
    expression_latex: Mapped[str | None] = mapped_column(Text)
    context_text: Mapped[str | None] = mapped_column(Text)
    calculation_module_id: Mapped[str | None] = mapped_column(String(128))
    pdf_page_index: Mapped[int | None] = mapped_column(Integer)
    printed_page_number: Mapped[int | None] = mapped_column(Integer)
    bbox_json: Mapped[list[float] | None] = mapped_column(JSON)


# --- 3. Interactive Learning Layer (Independent from Original Book) ---

class Resource(Base):
    __tablename__ = "resources"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    slug: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(64), nullable=False)
    domain: Mapped[str] = mapped_column(String(64), default="foundation_engineering")
    category: Mapped[str] = mapped_column(String(64), default="general")
    description: Mapped[str | None] = mapped_column(Text)
    body_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    media_url: Mapped[str | None] = mapped_column(String(512))
    source_citation: Mapped[str | None] = mapped_column(String(512))
    is_ai_generated: Mapped[bool] = mapped_column(Boolean, default=False)
    ai_label: Mapped[str | None] = mapped_column(String(128))
    license_info: Mapped[str] = mapped_column(String(255), default="Trường Đại học Thủy lợi - Học liệu nội bộ")
    book_id: Mapped[str | None] = mapped_column(ForeignKey("books.id", ondelete="SET NULL"))
    access_scope: Mapped[str] = mapped_column(String(32), default="authenticated")
    status: Mapped[str] = mapped_column(String(32), default="pending_review")
    expert_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_by: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ResourceLink(Base):
    __tablename__ = "resource_links"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    resource_id: Mapped[str] = mapped_column(ForeignKey("resources.id", ondelete="CASCADE"))
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"))
    chapter_id: Mapped[str | None] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"))
    section_id: Mapped[str | None] = mapped_column(ForeignKey("sections.id", ondelete="SET NULL"))
    pdf_page_index: Mapped[int | None] = mapped_column(Integer)


class Hotspot(Base):
    __tablename__ = "hotspots"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_id: Mapped[str] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"))
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"), index=True)
    page_id: Mapped[str] = mapped_column(ForeignKey("pages.id", ondelete="CASCADE"))
    section_id: Mapped[str | None] = mapped_column(ForeignKey("sections.id", ondelete="SET NULL"))
    pdf_page_index: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    printed_page_number: Mapped[int | None] = mapped_column(Integer)
    anchor_text: Mapped[str] = mapped_column(Text, nullable=False)
    x: Mapped[float] = mapped_column(Float, nullable=False)
    y: Mapped[float] = mapped_column(Float, nullable=False)
    w: Mapped[float] = mapped_column(Float, nullable=False)
    h: Mapped[float] = mapped_column(Float, nullable=False)
    polygon_json: Mapped[list[list[float]] | None] = mapped_column(JSON)
    hotspot_type: Mapped[str] = mapped_column(String(64), nullable=False)
    resource_ids_json: Mapped[list[str]] = mapped_column(JSON, default=list)
    explanation: Mapped[str | None] = mapped_column(Text)
    source_ref: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(32), default="pending_review")
    expert_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_by: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class GlossaryTerm(Base):
    __tablename__ = "glossary_terms"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_id: Mapped[str | None] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"))
    term_vi: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    term_en: Mapped[str | None] = mapped_column(String(255))
    definition_vi: Mapped[str] = mapped_column(Text, nullable=False)
    simple_explanation: Mapped[str | None] = mapped_column(Text)
    illustration_url: Mapped[str | None] = mapped_column(String(512))
    source_ref: Mapped[str | None] = mapped_column(String(255))
    pdf_page_index: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(32), default="pending_review")


class ConceptMap(Base):
    __tablename__ = "concept_maps"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"))
    chapter_id: Mapped[str | None] = mapped_column(ForeignKey("chapters.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    nodes_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    edges_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(32), default="pending_review")


# --- 4. Blender 3D Factory & Virtual Lab ---

class AssetLibraryItem(Base):
    __tablename__ = "asset_library"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    code: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)  # equipment | structure | geology | graphic
    description: Mapped[str | None] = mapped_column(Text)
    format: Mapped[str] = mapped_column(String(32), default="blend_py")
    version: Mapped[str] = mapped_column(String(32), default="1.0.0")
    license: Mapped[str] = mapped_column(String(128), default="Internal-TLU-Educational")
    dimensions_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    blend_path: Mapped[str | None] = mapped_column(String(512))
    glb_path: Mapped[str | None] = mapped_column(String(512))
    thumbnail_path: Mapped[str | None] = mapped_column(String(512))
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class SceneSpecRecord(Base):
    __tablename__ = "scene_specs"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    scene_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    book_id: Mapped[str | None] = mapped_column(ForeignKey("books.id", ondelete="SET NULL"))
    chapter_ref: Mapped[str | None] = mapped_column(String(64))
    spec_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    storyboard_json: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    review_status: Mapped[str] = mapped_column(String(32), default="pending_review")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class RenderJob(Base):
    __tablename__ = "render_jobs"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    scene_spec_id: Mapped[str] = mapped_column(ForeignKey("scene_specs.id", ondelete="CASCADE"))
    profile_name: Mapped[str] = mapped_column(String(32), default="draft")
    status: Mapped[str] = mapped_column(String(32), default="queued")
    progress_pct: Mapped[int] = mapped_column(Integer, default=0)
    current_frame: Mapped[int] = mapped_column(Integer, default=0)
    total_frames: Mapped[int] = mapped_column(Integer, default=0)
    log_path: Mapped[str | None] = mapped_column(String(512))
    output_dir: Mapped[str | None] = mapped_column(String(512))
    outputs_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    error_message: Mapped[str | None] = mapped_column(Text)
    requested_by: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Simulation(Base):
    __tablename__ = "simulations"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    slug: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    book_id: Mapped[str | None] = mapped_column(ForeignKey("books.id", ondelete="SET NULL"))
    chapter_number: Mapped[int | None] = mapped_column(Integer)
    simulation_level: Mapped[int] = mapped_column(Integer, default=1)
    level_badge: Mapped[str] = mapped_column(String(128), default="Cấp 1 – Minh họa nguyên lý")
    domain: Mapped[str] = mapped_column(String(64), default="foundation_engineering")
    description: Mapped[str | None] = mapped_column(Text)
    glb_url: Mapped[str | None] = mapped_column(String(512))
    video_url: Mapped[str | None] = mapped_column(String(512))
    captions_vtt_url: Mapped[str | None] = mapped_column(String(512))
    thumbnail_url: Mapped[str | None] = mapped_column(String(512))
    steps_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    parameters_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    incident_scenarios_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    simplification_note: Mapped[str | None] = mapped_column(Text)
    source_ref: Mapped[str | None] = mapped_column(String(255))
    access_scope: Mapped[str] = mapped_column(String(32), default="authenticated")
    status: Mapped[str] = mapped_column(String(32), default="pending_review")
    expert_verified: Mapped[bool] = mapped_column(Boolean, default=False)


# --- 5. Review Questions, Case Studies, Practice & Personal Learning ---

class ReviewQuestion(Base):
    __tablename__ = "review_questions"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"))
    chapter_id: Mapped[str] = mapped_column(ForeignKey("chapters.id", ondelete="CASCADE"))
    order_in_chapter: Mapped[int] = mapped_column(Integer, nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    pdf_page_index: Mapped[int | None] = mapped_column(Integer)
    printed_page_number: Mapped[int | None] = mapped_column(Integer)
    hints_level1: Mapped[str] = mapped_column(Text, nullable=False)
    hints_level2: Mapped[str] = mapped_column(Text, nullable=False)
    hints_level3: Mapped[str] = mapped_column(Text, nullable=False)
    review_status: Mapped[str] = mapped_column(String(32), default="pending_review")


class PracticeQuestion(Base):
    __tablename__ = "practice_questions"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_id: Mapped[str | None] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"))
    chapter_number: Mapped[int | None] = mapped_column(Integer)
    question_type: Mapped[str] = mapped_column(String(64), nullable=False)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    options_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    correct_answer_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    explanation: Mapped[str | None] = mapped_column(Text)
    source_ref: Mapped[str | None] = mapped_column(String(255))
    is_ai_generated: Mapped[bool] = mapped_column(Boolean, default=True)
    show_answer_in_practice: Mapped[bool] = mapped_column(Boolean, default=True)
    status: Mapped[str] = mapped_column(String(32), default="pending_review")


class CaseStudy(Base):
    __tablename__ = "case_studies"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"))
    chapter_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    original_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    pdf_page_index: Mapped[int | None] = mapped_column(Integer)
    printed_page_number: Mapped[int | None] = mapped_column(Integer)
    site_parameters_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    options_catalog_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    missing_survey_items_json: Mapped[list[str]] = mapped_column(JSON, default=list)
    safety_disclaimer: Mapped[str] = mapped_column(Text, nullable=False)


class StudentResponse(Base):
    __tablename__ = "student_responses"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    target_type: Mapped[str] = mapped_column(String(64), nullable=False)  # review_question | case_study
    target_id: Mapped[str] = mapped_column(String(64), nullable=False)
    draft_text: Mapped[str] = mapped_column(Text, default="")
    diagram_data_url: Mapped[str | None] = mapped_column(Text)
    selected_options_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    feedback_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    version_number: Mapped[int] = mapped_column(Integer, default=1)
    is_submitted: Mapped[bool] = mapped_column(Boolean, default=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Bookmark(Base):
    __tablename__ = "bookmarks"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"))
    pdf_page_index: Mapped[int] = mapped_column(Integer, nullable=False)
    printed_page_number: Mapped[int | None] = mapped_column(Integer)
    label: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class UserMindMap(Base):
    """Personal (or lecturer-shared) mind map created by a learner; independent of the original textbook layer."""
    __tablename__ = "user_mind_maps"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"), index=True)
    chapter_number: Mapped[int | None] = mapped_column(Integer)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    nodes_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    edges_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Annotation(Base):
    __tablename__ = "annotations"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"))
    pdf_page_index: Mapped[int] = mapped_column(Integer, nullable=False)
    printed_page_number: Mapped[int | None] = mapped_column(Integer)
    selected_text: Mapped[str | None] = mapped_column(Text)
    note_text: Mapped[str] = mapped_column(Text, nullable=False)
    color: Mapped[str] = mapped_column(String(32), default="#FEF08A")
    bbox_json: Mapped[list[float] | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class ReadingProgress(Base):
    __tablename__ = "reading_progress"
    __table_args__ = (UniqueConstraint("user_id", "book_version_id"),)
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"))
    last_pdf_page: Mapped[int] = mapped_column(Integer, default=1)
    pages_visited_json: Mapped[list[int]] = mapped_column(JSON, default=list)
    mastered_sections_json: Mapped[list[str]] = mapped_column(JSON, default=list)
    completion_pct: Mapped[float] = mapped_column(Float, default=0.0)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


# --- 6. Teaching Studio, Governance & Settings ---

class Classroom(Base):
    __tablename__ = "classes"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    course_id: Mapped[str | None] = mapped_column(ForeignKey("courses.id", ondelete="SET NULL"))
    lecturer_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    semester: Mapped[str | None] = mapped_column(String(64))


class ClassMember(Base):
    __tablename__ = "class_members"
    __table_args__ = (UniqueConstraint("class_id", "user_id"),)
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    class_id: Mapped[str] = mapped_column(ForeignKey("classes.id", ondelete="CASCADE"))
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))


class LessonPlan(Base):
    __tablename__ = "lessons"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    book_id: Mapped[str | None] = mapped_column(ForeignKey("books.id", ondelete="SET NULL"))
    lecturer_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    items_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Assignment(Base):
    __tablename__ = "assignments"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    class_id: Mapped[str] = mapped_column(ForeignKey("classes.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    assignment_type: Mapped[str] = mapped_column(String(64), nullable=False)  # reading | lab | quiz | case_study
    target_ref_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_by: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))


class ContentReview(Base):
    __tablename__ = "content_reviews"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    target_type: Mapped[str] = mapped_column(String(64), nullable=False)
    target_id: Mapped[str] = mapped_column(String(64), nullable=False)
    from_status: Mapped[str | None] = mapped_column(String(32))
    to_status: Mapped[str] = mapped_column(String(32), nullable=False)
    reviewer_id: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    comment: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class CoverageItem(Base):
    __tablename__ = "coverage_items"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"), index=True)
    section_id: Mapped[str] = mapped_column(ForeignKey("sections.id", ondelete="CASCADE"))
    analyzed_status: Mapped[str] = mapped_column(String(32), default="done")
    explanation_status: Mapped[str] = mapped_column(String(32), default="in_progress")
    figure_status: Mapped[str] = mapped_column(String(32), default="done")
    video_status: Mapped[str] = mapped_column(String(32), default="pending")
    model3d_status: Mapped[str] = mapped_column(String(32), default="pending")
    question_status: Mapped[str] = mapped_column(String(32), default="not_applicable")
    lab_status: Mapped[str] = mapped_column(String(32), default="pending")
    review_status: Mapped[str] = mapped_column(String(32), default="pending_review")


class AuthorReviewFlag(Base):
    __tablename__ = "author_review_flags"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"), index=True)
    chapter_number: Mapped[int] = mapped_column(Integer, nullable=False)
    flag_type: Mapped[str] = mapped_column(String(64), nullable=False)
    location_ref: Mapped[str] = mapped_column(String(64), nullable=False)
    original_snippet: Mapped[str] = mapped_column(Text, nullable=False)
    recommendation: Mapped[str] = mapped_column(Text, nullable=False)
    resolution_status: Mapped[str] = mapped_column(String(32), default="open")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    actor_user_id: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    action: Mapped[str] = mapped_column(String(128), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_id: Mapped[str | None] = mapped_column(String(64))
    details_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class SystemSetting(Base):
    __tablename__ = "system_settings"
    key: Mapped[str] = mapped_column(String(128), primary_key=True)
    value_json: Mapped[Any] = mapped_column(JSON, nullable=False)
    updated_by: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


# --- 7. V3.0 AI Avatar, TTS, Lipsync Cache, Smart Classroom & GPU Scheduler ---

class Avatar(Base):
    __tablename__ = "avatars"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    slug: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    role_title: Mapped[str] = mapped_column(String(255), default="Trợ giảng AI Sinh viên TLU")
    origin_type: Mapped[str] = mapped_column(String(64), default="google_flow_reused")
    source_project: Mapped[str | None] = mapped_column(String(255))
    identity_hash: Mapped[str | None] = mapped_column(String(128))
    preview_image_url: Mapped[str | None] = mapped_column(String(512))
    default_voice_id: Mapped[str | None] = mapped_column(String(64))
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String(32), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AvatarVersion(Base):
    __tablename__ = "avatar_versions"
    __table_args__ = (UniqueConstraint("avatar_id", "version_tag"),)
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    avatar_id: Mapped[str] = mapped_column(ForeignKey("avatars.id", ondelete="CASCADE"), index=True)
    version_tag: Mapped[str] = mapped_column(String(64), nullable=False)
    musetalk_avatar_id: Mapped[str | None] = mapped_column(String(128))
    resolution: Mapped[str] = mapped_column(String(32), default="1280x720")
    fps: Mapped[int] = mapped_column(Integer, default=25)
    notes: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AvatarStateAsset(Base):
    __tablename__ = "avatar_state_assets"
    __table_args__ = (UniqueConstraint("avatar_version_id", "state_name"),)
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    avatar_version_id: Mapped[str] = mapped_column(ForeignKey("avatar_versions.id", ondelete="CASCADE"), index=True)
    state_name: Mapped[str] = mapped_column(String(64), nullable=False)
    video_url: Mapped[str] = mapped_column(String(512), nullable=False)
    loop: Mapped[bool] = mapped_column(Boolean, default=True)
    has_original_audio: Mapped[bool] = mapped_column(Boolean, default=False)
    mute_original_audio: Mapped[bool] = mapped_column(Boolean, default=True)
    duration_sec: Mapped[float] = mapped_column(Float, default=8.0)
    sha256: Mapped[str | None] = mapped_column(String(128))
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class AvatarProfile(Base):
    __tablename__ = "avatar_profiles"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    avatar_version_id: Mapped[str] = mapped_column(ForeignKey("avatar_versions.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    placement: Mapped[str] = mapped_column(String(32), default="sidebar")  # sidebar | floating_pip | collapsed | fullscreen | audio_only | hidden
    width_px: Mapped[int] = mapped_column(Integer, default=300)
    height_px: Mapped[int] = mapped_column(Integer, default=240)
    config_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class AvatarPreparationCache(Base):
    __tablename__ = "avatar_preparation_cache"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    avatar_version_id: Mapped[str] = mapped_column(ForeignKey("avatar_versions.id", ondelete="CASCADE"), unique=True)
    runtime_avatar_id: Mapped[str] = mapped_column(String(128), nullable=False)
    prepared: Mapped[bool] = mapped_column(Boolean, default=False)
    cache_dir: Mapped[str | None] = mapped_column(String(512))
    landmarks_count: Mapped[int] = mapped_column(Integer, default=0)
    viseme_bank_ready: Mapped[bool] = mapped_column(Boolean, default=False)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class VoiceProfile(Base):
    __tablename__ = "voice_profiles"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    provider: Mapped[str] = mapped_column(String(64), nullable=False)  # edge_tts | piper | browser_fallback
    language: Mapped[str] = mapped_column(String(16), default="vi-VN")
    gender: Mapped[str] = mapped_column(String(16), default="female")
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    model_path: Mapped[str | None] = mapped_column(String(512))
    sample_rate: Mapped[int] = mapped_column(Integer, default=24000)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    is_offline_capable: Mapped[bool] = mapped_column(Boolean, default=True)


class NarrationScript(Base):
    __tablename__ = "narration_scripts"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_id: Mapped[str] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"), index=True)
    book_version_id: Mapped[str] = mapped_column(ForeignKey("book_versions.id", ondelete="CASCADE"), index=True)
    chapter_id: Mapped[str | None] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"))
    page_number: Mapped[int | None] = mapped_column(Integer)
    script_type: Mapped[str] = mapped_column(String(32), default="verbatim")  # verbatim | explained | lesson
    source_hash: Mapped[str | None] = mapped_column(String(128))
    review_status: Mapped[str] = mapped_column(String(32), default="pending_review")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class NarrationSegment(Base):
    __tablename__ = "narration_segments"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    script_id: Mapped[str] = mapped_column(ForeignKey("narration_scripts.id", ondelete="CASCADE"), index=True)
    segment_index: Mapped[int] = mapped_column(Integer, nullable=False)
    original_text: Mapped[str] = mapped_column(Text, nullable=False)
    spoken_text: Mapped[str] = mapped_column(Text, nullable=False)
    start_sec: Mapped[float] = mapped_column(Float, default=0.0)
    end_sec: Mapped[float] = mapped_column(Float, default=0.0)
    page_anchor: Mapped[str | None] = mapped_column(String(128))
    target_action_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class AvatarRenderJob(Base):
    __tablename__ = "avatar_render_jobs"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    avatar_version_id: Mapped[str | None] = mapped_column(ForeignKey("avatar_versions.id", ondelete="SET NULL"))
    voice_profile_id: Mapped[str | None] = mapped_column(ForeignKey("voice_profiles.id", ondelete="SET NULL"))
    mode: Mapped[str] = mapped_column(String(32), default="ondemand")  # prerender | ondemand | stream | composited
    status: Mapped[str] = mapped_column(String(32), default="queued", index=True)
    text_hash: Mapped[str | None] = mapped_column(String(128), index=True)
    input_text: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=2)
    gpu_used: Mapped[bool] = mapped_column(Boolean, default=False)
    progress_pct: Mapped[int] = mapped_column(Integer, default=0)
    output_url: Mapped[str | None] = mapped_column(String(512))
    error_message: Mapped[str | None] = mapped_column(Text)
    requested_by: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class AvatarRenderOutput(Base):
    __tablename__ = "avatar_render_outputs"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    job_id: Mapped[str] = mapped_column(ForeignKey("avatar_render_jobs.id", ondelete="CASCADE"), index=True)
    media_type: Mapped[str] = mapped_column(String(32), default="mp4_h264_aac")
    file_url: Mapped[str] = mapped_column(String(512), nullable=False)
    duration_sec: Mapped[float] = mapped_column(Float, default=0.0)
    fps: Mapped[float] = mapped_column(Float, default=25.0)
    av_offset_ms: Mapped[float | None] = mapped_column(Float)
    subtitle_vtt_url: Mapped[str | None] = mapped_column(String(512))
    file_size_bytes: Mapped[int] = mapped_column(Integer, default=0)


class AvatarMediaCache(Base):
    __tablename__ = "avatar_media_cache"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    cache_key: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    book_id: Mapped[str | None] = mapped_column(String(64), index=True)
    book_version_id: Mapped[str | None] = mapped_column(String(64))
    content_id: Mapped[str | None] = mapped_column(String(128))
    content_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    avatar_version_id: Mapped[str] = mapped_column(String(64), nullable=False)
    voice_id: Mapped[str] = mapped_column(String(64), nullable=False)
    speech_rate: Mapped[float] = mapped_column(Float, default=1.0)
    lipsync_engine: Mapped[str] = mapped_column(String(64), default="viseme_bank")
    render_profile: Mapped[str] = mapped_column(String(32), default="standard")
    language: Mapped[str] = mapped_column(String(16), default="vi")
    access_scope: Mapped[str] = mapped_column(String(32), default="authenticated")
    is_personal: Mapped[bool] = mapped_column(Boolean, default=False)
    owner_user_id: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    video_url: Mapped[str | None] = mapped_column(String(512))
    audio_url: Mapped[str | None] = mapped_column(String(512))
    subtitle_vtt_url: Mapped[str | None] = mapped_column(String(512))
    alignment_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    duration_sec: Mapped[float] = mapped_column(Float, default=0.0)
    size_bytes: Mapped[int] = mapped_column(Integer, default=0)
    last_accessed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class SmartLesson(Base):
    __tablename__ = "smart_lessons"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    book_id: Mapped[str] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"), index=True)
    book_version_id: Mapped[str | None] = mapped_column(ForeignKey("book_versions.id", ondelete="SET NULL"))
    chapter_id: Mapped[str | None] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"))
    section_id: Mapped[str | None] = mapped_column(ForeignKey("sections.id", ondelete="SET NULL"))
    slug: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    lesson_mode: Mapped[str] = mapped_column(String(32), default="standard_10_20m")  # quick_3_5m | standard_10_20m | deep_dive
    learning_objectives_json: Mapped[list[str]] = mapped_column(JSON, default=list)
    estimated_duration_sec: Mapped[int] = mapped_column(Integer, default=300)
    review_status: Mapped[str] = mapped_column(String(32), default="published")
    expert_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    approved_by: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class LessonVersion(Base):
    __tablename__ = "lesson_versions"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    lesson_id: Mapped[str] = mapped_column(ForeignKey("smart_lessons.id", ondelete="CASCADE"), index=True)
    version_number: Mapped[int] = mapped_column(Integer, default=1)
    changelog: Mapped[str | None] = mapped_column(Text)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class LessonSegment(Base):
    __tablename__ = "lesson_segments"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    lesson_version_id: Mapped[str] = mapped_column(ForeignKey("lesson_versions.id", ondelete="CASCADE"), index=True)
    segment_index: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    start_sec: Mapped[float] = mapped_column(Float, default=0.0)
    end_sec: Mapped[float] = mapped_column(Float, default=30.0)
    narration_text: Mapped[str] = mapped_column(Text, nullable=False)
    page_number: Mapped[int | None] = mapped_column(Integer)
    highlight_target_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    image_ref: Mapped[str | None] = mapped_column(String(512))
    video_ref: Mapped[str | None] = mapped_column(String(512))
    simulation_slug: Mapped[str | None] = mapped_column(String(128))
    simulation_stage: Mapped[int | None] = mapped_column(Integer)
    camera_preset: Mapped[str | None] = mapped_column(String(64))
    avatar_state: Mapped[str] = mapped_column(String(32), default="explaining")
    avatar_video_url: Mapped[str | None] = mapped_column(String(512))
    question_prompt: Mapped[str | None] = mapped_column(Text)
    pause_for_question: Mapped[bool] = mapped_column(Boolean, default=False)
    source_ref: Mapped[str | None] = mapped_column(String(255))


class LessonTimelineEvent(Base):
    __tablename__ = "lesson_timeline_events"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    lesson_version_id: Mapped[str] = mapped_column(ForeignKey("lesson_versions.id", ondelete="CASCADE"), index=True)
    segment_id: Mapped[str | None] = mapped_column(ForeignKey("lesson_segments.id", ondelete="CASCADE"))
    timestamp_sec: Mapped[float] = mapped_column(Float, nullable=False)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)  # OPEN_BOOK_PAGE | HIGHLIGHT_TEXT | ...
    payload_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class LectureSession(Base):
    __tablename__ = "lecture_sessions"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    lesson_id: Mapped[str] = mapped_column(ForeignKey("smart_lessons.id", ondelete="CASCADE"), index=True)
    current_segment_index: Mapped[int] = mapped_column(Integer, default=0)
    current_time_sec: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String(32), default="in_progress")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class DialogueSession(Base):
    __tablename__ = "dialogue_sessions"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    user_id: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    book_id: Mapped[str | None] = mapped_column(ForeignKey("books.id", ondelete="SET NULL"))
    avatar_version_id: Mapped[str | None] = mapped_column(ForeignKey("avatar_versions.id", ondelete="SET NULL"))
    context_page: Mapped[int | None] = mapped_column(Integer)
    context_section: Mapped[str | None] = mapped_column(String(128))
    status: Mapped[str] = mapped_column(String(32), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class DialogueMessage(Base):
    __tablename__ = "dialogue_messages"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    session_id: Mapped[str] = mapped_column(ForeignKey("dialogue_sessions.id", ondelete="CASCADE"), index=True)
    role: Mapped[str] = mapped_column(String(16), nullable=False)  # user | assistant
    content: Mapped[str] = mapped_column(Text, nullable=False)
    sources_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    avatar_state: Mapped[str] = mapped_column(String(32), default="speaking")
    media_cache_id: Mapped[str | None] = mapped_column(String(64))
    audio_url: Mapped[str | None] = mapped_column(String(512))
    latency_ms: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class MediaSyncManifest(Base):
    __tablename__ = "media_sync_manifests"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    target_type: Mapped[str] = mapped_column(String(64), nullable=False)
    target_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    audio_clock_ms: Mapped[float] = mapped_column(Float, default=0.0)
    video_fps: Mapped[float] = mapped_column(Float, default=25.0)
    measured_av_offset_ms: Mapped[float | None] = mapped_column(Float)
    manifest_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class SimulationManifest(Base):
    __tablename__ = "simulation_manifests"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    simulation_id: Mapped[str] = mapped_column(ForeignKey("simulations.id", ondelete="CASCADE"), unique=True)
    model_url: Mapped[str | None] = mapped_column(String(512))
    blender_blend_url: Mapped[str | None] = mapped_column(String(512))
    video_url: Mapped[str | None] = mapped_column(String(512))
    subtitle_vtt_url: Mapped[str | None] = mapped_column(String(512))
    quality_tier: Mapped[str] = mapped_column(String(32), default="preview")  # preview | learning_standard | high_quality
    camera_presets_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    section_planes_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    labels_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    timeline_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    review_status: Mapped[str] = mapped_column(String(32), default="pending_review")
    audit_notes: Mapped[str | None] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class AnimationClip(Base):
    __tablename__ = "animation_clips"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    simulation_manifest_id: Mapped[str] = mapped_column(ForeignKey("simulation_manifests.id", ondelete="CASCADE"), index=True)
    clip_name: Mapped[str] = mapped_column(String(128), nullable=False)
    stage_index: Mapped[int] = mapped_column(Integer, default=1)
    start_sec: Mapped[float] = mapped_column(Float, default=0.0)
    end_sec: Mapped[float] = mapped_column(Float, default=1.0)
    camera_preset: Mapped[str | None] = mapped_column(String(64))
    target_objects_json: Mapped[list[str]] = mapped_column(JSON, default=list)
    description: Mapped[str | None] = mapped_column(Text)


class GpuJobQueue(Base):
    __tablename__ = "gpu_job_queue"
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    job_type: Mapped[str] = mapped_column(String(32), nullable=False)  # avatar_live | avatar_short | blender_preview | blender_hq
    priority: Mapped[int] = mapped_column(Integer, default=3)  # 1=highest (live Q&A), 4=lowest (Blender HQ)
    status: Mapped[str] = mapped_column(String(32), default="queued", index=True)
    payload_ref: Mapped[str | None] = mapped_column(String(255))
    estimated_vram_mb: Mapped[int] = mapped_column(Integer, default=1800)
    worker_pid: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
