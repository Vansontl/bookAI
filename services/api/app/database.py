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
        ("resources", "expert_verified", "BOOLEAN DEFAULT 0"),
        ("hotspots", "expert_verified", "BOOLEAN DEFAULT 0"),
        ("simulations", "expert_verified", "BOOLEAN DEFAULT 0"),
    ]
    with engine.begin() as conn:
        for table, col, col_def in needed:
            rows = conn.exec_driver_sql(f"PRAGMA table_info({table})").fetchall()
            if not rows:
                continue
            existing = {r[1] for r in rows}
            if col not in existing:
                conn.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {col} {col_def}")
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


def init_db() -> None:
    from . import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    _apply_sqlite_column_migrations()
