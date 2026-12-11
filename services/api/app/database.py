"""SQLAlchemy database engine and session management."""
from __future__ import annotations

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import settings


connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.database_url,
    connect_args=connect_args,
    future=True,
    pool_pre_ping=True,
)

if settings.database_url.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def _set_sqlite_pragmas(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _apply_sqlite_column_migrations() -> None:
    """Safely add new V3 columns to existing SQLite tables without touching user/textbook data."""
    if not settings.database_url.startswith("sqlite"):
        return
    needed = [
        ("books", "organization_id", "VARCHAR(64)"),
        ("books", "academic_unit_id", "VARCHAR(64)"),
        ("books", "department_id", "VARCHAR(64)"),
        ("book_versions", "parent_version_id", "VARCHAR(64)"),
        ("book_versions", "rollback_from_version_id", "VARCHAR(64)"),
        ("book_versions", "storage_dir", "VARCHAR(512)"),
        ("book_versions", "source_bundle_sha256", "VARCHAR(128)"),
        ("resources", "expert_verified", "BOOLEAN DEFAULT 0"),
        ("resources", "book_id", "VARCHAR(64)"),
        ("resources", "access_scope", "VARCHAR(32) DEFAULT 'authenticated'"),
        ("hotspots", "expert_verified", "BOOLEAN DEFAULT 0"),
        ("simulations", "expert_verified", "BOOLEAN DEFAULT 0"),
        ("simulations", "access_scope", "VARCHAR(32) DEFAULT 'authenticated'"),
    ]
    added_cols: set[tuple[str, str]] = set()
    with engine.begin() as conn:
        for table, col, col_def in needed:
            rows = conn.exec_driver_sql(f"PRAGMA table_info({table})").fetchall()
            if not rows:
                continue
            existing = {r[1] for r in rows}
            if col not in existing:
                conn.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {col} {col_def}")
                added_cols.add((table, col))
        # Preserve V2 released simulations visibility while separating status vs expert_verified:
        # existing seeded V2 rows were stored as pending_review; promote those baseline rows to 'published'
        # with expert_verified=0 ONLY if 0 published simulations currently exist.
        pub_sim_cnt = conn.exec_driver_sql("SELECT COUNT(*) FROM simulations WHERE status='published'").scalar()
        if pub_sim_cnt == 0:
            conn.exec_driver_sql("UPDATE simulations SET status='published', expert_verified=0 WHERE status='pending_review'")
            conn.exec_driver_sql("UPDATE hotspots SET status='published', expert_verified=0 WHERE status='pending_review'")
            conn.exec_driver_sql("UPDATE hotspots SET expert_verified=0 WHERE status='approved'")
            conn.exec_driver_sql("UPDATE resources SET status='published', expert_verified=0 WHERE status='pending_review'")
            conn.exec_driver_sql("UPDATE resources SET expert_verified=0 WHERE status='approved'")

        if ("simulations", "access_scope") in added_cols:
            conn.exec_driver_sql("UPDATE simulations SET access_scope='public' WHERE status IN ('published', 'approved')")

        if ("resources", "book_id") in added_cols or ("resources", "access_scope") in added_cols:
            conn.exec_driver_sql(
                """
                UPDATE resources
                SET book_id = (
                    SELECT bv.book_id
                    FROM resource_links rl
                    JOIN book_versions bv ON bv.id = rl.book_version_id
                    WHERE rl.resource_id = resources.id
                    LIMIT 1
                )
                WHERE book_id IS NULL
                """
            )
            conn.exec_driver_sql(
                "UPDATE resources SET access_scope='public' WHERE resource_type IN ('model_3d', 'formula_tool') AND status IN ('published', 'approved')"
            )
            conn.exec_driver_sql(
                """
                UPDATE resources
                SET access_scope='public'
                WHERE resource_type='figure'
                  AND (
                    body_json LIKE '%fig_three_phase_soil%'
                    OR body_json LIKE '%fig_grain_sieve_curve%'
                    OR body_json LIKE '%st_jet_grout_nozzle%'
                    OR body_json LIKE '%st_plaxis_fem_mesh%'
                    OR body_json LIKE '%st_larsen_sheet_pile%'
                  )
                """
            )
            conn.exec_driver_sql(
                "UPDATE resources SET access_scope='authenticated' WHERE resource_type IN ('explanation', 'figure') AND COALESCE(access_scope, '') != 'public'"
            )

        # Anchor seeded TLU textbooks to real organization/unit/department hierarchy and migrate
        # legacy global editor grants for lecturer/reviewer to KCT unit scope (keeping system_admin global).
        org_row = conn.exec_driver_sql("SELECT id FROM organizations WHERE code='TLU' LIMIT 1").fetchone()
        unit_row = conn.exec_driver_sql("SELECT id FROM academic_units WHERE code='KCT' LIMIT 1").fetchone()
        dept_dkt = conn.exec_driver_sql("SELECT id FROM departments WHERE code='BM_DKT' LIMIT 1").fetchone()
        dept_qlxd = conn.exec_driver_sql("SELECT id FROM departments WHERE code='BM_QLXD' LIMIT 1").fetchone()
        if org_row and unit_row:
            conn.exec_driver_sql(
                "UPDATE books SET organization_id=?, academic_unit_id=?, department_id=? WHERE slug='cong-nghe-xu-ly-nen-mong' AND academic_unit_id IS NULL",
                (org_row[0], unit_row[0], dept_dkt[0] if dept_dkt else None),
            )
            conn.exec_driver_sql(
                "UPDATE books SET organization_id=?, academic_unit_id=?, department_id=? WHERE slug='phap-luat-an-toan-thi-cong' AND academic_unit_id IS NULL",
                (org_row[0], unit_row[0], (dept_qlxd[0] if dept_qlxd else (dept_dkt[0] if dept_dkt else None))),
            )
            for email in ("lecturer@tlu.edu.vn", "reviewer@tlu.edu.vn"):
                u_row = conn.exec_driver_sql("SELECT id FROM users WHERE email=? LIMIT 1", (email,)).fetchone()
                if u_row:
                    conn.exec_driver_sql(
                        "UPDATE role_assignments SET scope_type='academic_unit', scope_id=? WHERE user_id=? AND scope_type='global'",
                        (unit_row[0], u_row[0]),
                    )


def init_db() -> None:
    from . import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    _apply_sqlite_column_migrations()
