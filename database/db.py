from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from database.models import Base
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'hr.db')
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# expire_on_commit=False prevents stale-data issues after commit/rerun cycles
engine = create_engine(
    f'sqlite:///{DB_PATH}',
    echo=False,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,   # ← FIX: prevents stale reads after commit
)


def init_db():
    Base.metadata.create_all(bind=engine)
    _migrate_add_missing_columns()


def _migrate_add_missing_columns():
    """
    Lightweight migration for existing SQLite DBs created before
    Attendance.workers_count existed. create_all() only creates NEW
    tables, so we add the column manually if it's missing — safe to
    run every startup (no-op once the column exists).
    """
    with engine.connect() as conn:
        cols = [row[1] for row in conn.exec_driver_sql("PRAGMA table_info(attendance)").fetchall()]
        if cols and 'workers_count' not in cols:
            conn.exec_driver_sql(
                "ALTER TABLE attendance ADD COLUMN workers_count FLOAT DEFAULT 1.0"
            )
            # Backfill existing rows so older records read as count=1, not NULL.
            conn.exec_driver_sql(
                "UPDATE attendance SET workers_count = 1.0 WHERE workers_count IS NULL"
            )
            conn.commit()


def get_db() -> Session:
    """Return a fresh database session. Caller MUST call db.close() in a finally block."""
    return SessionLocal()
