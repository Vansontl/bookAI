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
    access_scope: Mapped[str] = mapped_column(String(32), default="public")  # public | authenticated | course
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
    status: Mapped[str] = mapped_column(String(32), default="pending_review")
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
    status: Mapped[str] = mapped_column(String(32), default="pending_review")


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
