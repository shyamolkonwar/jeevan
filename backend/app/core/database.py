import sqlite3
from pathlib import Path

from app.core.settings import get_settings


def _database_path() -> Path:
    settings = get_settings()
    return Path(settings.sqlite_path).resolve()


def ensure_database() -> None:
    db_path = _database_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path)
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS assessments (
            audit_id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            patient_age INTEGER,
            patient_sex TEXT,
            chief_complaint TEXT NOT NULL,
            triage_priority TEXT NOT NULL,
            urgency_score INTEGER NOT NULL,
            uncertainty_level TEXT NOT NULL,
            model_source TEXT NOT NULL,
            reasoning_summary TEXT NOT NULL,
            request_json TEXT NOT NULL,
            response_json TEXT NOT NULL
        )
        """
    )
    connection.commit()
    connection.close()


def get_connection() -> sqlite3.Connection:
    ensure_database()
    connection = sqlite3.connect(_database_path())
    connection.row_factory = sqlite3.Row
    return connection
