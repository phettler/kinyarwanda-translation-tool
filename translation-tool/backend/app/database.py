"""SQLite database for document persistence."""
import sqlite3
import json
from pathlib import Path
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

from .config import DATA_DIR

DB_PATH = DATA_DIR / "translations.db"


def get_connection():
    """Get database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def get_db():
    """Context manager for database connections."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Initialize database tables."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                segments TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_document(doc_id: str, filename: str, file_path: str, segments: List[Dict[str, Any]]):
    """Save or update a document."""
    with get_db() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO documents (id, filename, file_path, segments, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (doc_id, filename, file_path, json.dumps(segments)))


def get_document(doc_id: str) -> Optional[Dict[str, Any]]:
    """Get a document by ID."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM documents WHERE id = ?", (doc_id,)
        ).fetchone()

        if row:
            return {
                "id": row["id"],
                "filename": row["filename"],
                "file_path": row["file_path"],
                "segments": json.loads(row["segments"])
            }
        return None


def list_documents() -> List[Dict[str, Any]]:
    """List all documents."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, filename, segments, updated_at FROM documents ORDER BY updated_at DESC"
        ).fetchall()

        result = []
        for row in rows:
            segments = json.loads(row["segments"])
            result.append({
                "id": row["id"],
                "filename": row["filename"],
                "segment_count": len(segments),
                "translated_count": sum(1 for s in segments if s.get("target")),
                "approved_count": sum(1 for s in segments if s.get("approved")),
                "updated_at": row["updated_at"]
            })
        return result


def update_segments(doc_id: str, segments: List[Dict[str, Any]]):
    """Update document segments."""
    with get_db() as conn:
        conn.execute("""
            UPDATE documents SET segments = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (json.dumps(segments), doc_id))


def delete_document(doc_id: str):
    """Delete a document."""
    with get_db() as conn:
        conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))


# Initialize database on module load
init_db()
