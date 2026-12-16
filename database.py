
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).parent / "citypulse.db"


def get_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                category TEXT DEFAULT 'Unclassified',
                severity TEXT DEFAULT 'Pending',
                priority TEXT DEFAULT 'Pending',
                status TEXT DEFAULT 'Submitted',
                ai_analysis TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def add_complaint(name, email, title, description, location):
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO complaints
            (name, email, title, description, location)
            VALUES (?, ?, ?, ?, ?)
        """, (name, email, title, description, location))

        return cursor.lastrowid


def get_all_complaints():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM complaints
            ORDER BY created_at DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_complaint(complaint_id):
    with get_connection() as conn:
        row = conn.execute("""
            SELECT * FROM complaints WHERE id = ?
        """, (complaint_id,)).fetchone()

        return dict(row) if row else None


def update_ai_analysis(complaint_id, category, severity, priority, analysis):
    with get_connection() as conn:
        conn.execute("""
            UPDATE complaints
            SET category = ?,
                severity = ?,
                priority = ?,
                ai_analysis = ?
            WHERE id = ?
        """, (category, severity, priority, analysis, complaint_id))


def update_complaint_status(complaint_id, status):
    allowed_statuses = [
        "Submitted",
        "Under Review",
        "In Progress",
        "Resolved",
        "Rejected"
    ]

    if status not in allowed_statuses:
        raise ValueError("Invalid complaint status")

    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE complaints
            SET status = ?
            WHERE id = ?
        """, (status, complaint_id))

        return cursor.rowcount > 0


def get_dashboard_statistics():
    with get_connection() as conn:
        total = conn.execute(
            "SELECT COUNT(*) FROM complaints"
        ).fetchone()[0]

        pending = conn.execute(
            "SELECT COUNT(*) FROM complaints WHERE status = 'Submitted'"
        ).fetchone()[0]

        in_progress = conn.execute(
            "SELECT COUNT(*) FROM complaints WHERE status IN ('Under Review', 'In Progress')"
        ).fetchone()[0]

        resolved = conn.execute(
            "SELECT COUNT(*) FROM complaints WHERE status = 'Resolved'"
        ).fetchone()[0]

        return {
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "resolved": resolved
        }
