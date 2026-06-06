from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Iterable

from app.core.constants import DEFAULT_SETTINGS, REVIEW_NEEDED, REVIEW_NORMAL, STATUS_UNPROCESSED


class Database:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.execute("PRAGMA journal_mode = WAL")
        self.conn.execute("PRAGMA synchronous = NORMAL")

    def close(self) -> None:
        self.conn.close()

    def initialize(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS project_metadata (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nis TEXT,
                name TEXT NOT NULL,
                class_name TEXT,
                is_assigned INTEGER NOT NULL DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS photos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_path TEXT NOT NULL UNIQUE,
                bg_removed_path TEXT,
                cropped_path TEXT,
                preview_path TEXT,
                final_path TEXT,
                face_detected INTEGER NOT NULL DEFAULT 0,
                processing_status TEXT NOT NULL DEFAULT 'Belum Diproses',
                assigned_student_id INTEGER,
                review_status TEXT NOT NULL DEFAULT 'Normal',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (assigned_student_id) REFERENCES students(id) ON DELETE SET NULL
            );

            CREATE INDEX IF NOT EXISTS idx_photos_status ON photos(processing_status);
            CREATE INDEX IF NOT EXISTS idx_photos_assignment ON photos(assigned_student_id);
            CREATE INDEX IF NOT EXISTS idx_students_name ON students(name);
            """
        )
        for key, value in DEFAULT_SETTINGS.items():
            self.conn.execute(
                "INSERT OR IGNORE INTO settings(key, value) VALUES(?, ?)",
                (key, value),
            )
        self.conn.commit()

    def set_metadata(self, key: str, value: str) -> None:
        self.conn.execute(
            """
            INSERT INTO project_metadata(key, value, updated_at)
            VALUES(?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=CURRENT_TIMESTAMP
            """,
            (key, value),
        )
        self.conn.commit()

    def get_metadata(self, key: str, default: str = "") -> str:
        row = self.conn.execute("SELECT value FROM project_metadata WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else default

    def get_setting(self, key: str, default: str = "") -> str:
        row = self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        self.conn.execute(
            """
            INSERT INTO settings(key, value, updated_at)
            VALUES(?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=CURRENT_TIMESTAMP
            """,
            (key, value),
        )
        self.conn.commit()

    def get_settings(self) -> dict[str, str]:
        rows = self.conn.execute("SELECT key, value FROM settings").fetchall()
        settings = dict(DEFAULT_SETTINGS)
        settings.update({row["key"]: row["value"] for row in rows})
        return settings

    def insert_photo(self, original_path: str) -> int | None:
        cursor = self.conn.execute(
            """
            INSERT OR IGNORE INTO photos(original_path, processing_status, review_status)
            VALUES(?, ?, ?)
            """,
            (original_path, STATUS_UNPROCESSED, REVIEW_NORMAL),
        )
        self.conn.commit()
        return cursor.lastrowid if cursor.rowcount else None

    def list_photos(self, filter_name: str = "Semua foto") -> list[sqlite3.Row]:
        query = "SELECT photos.*, students.name AS student_name, students.nis, students.class_name FROM photos LEFT JOIN students ON students.id = photos.assigned_student_id"
        clauses: list[str] = []
        params: list[Any] = []

        if filter_name == "Belum diproses":
            clauses.append("photos.processing_status = ?")
            params.append("Belum Diproses")
        elif filter_name == "Selesai diproses":
            clauses.append("photos.processing_status = ?")
            params.append("Selesai Diproses")
        elif filter_name == "Belum diberi nama":
            clauses.append("photos.assigned_student_id IS NULL")
        elif filter_name == "Sudah diberi nama":
            clauses.append("photos.assigned_student_id IS NOT NULL")
        elif filter_name == "Perlu review":
            clauses.append("(photos.processing_status = ? OR photos.review_status = ?)")
            params.extend(["Perlu Review", REVIEW_NEEDED])
        elif filter_name == "Gagal":
            clauses.append("photos.processing_status = ?")
            params.append("Gagal")

        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY photos.id"
        return self.conn.execute(query, params).fetchall()

    def get_photo(self, photo_id: int) -> sqlite3.Row | None:
        return self.conn.execute(
            """
            SELECT photos.*, students.name AS student_name, students.nis, students.class_name
            FROM photos
            LEFT JOIN students ON students.id = photos.assigned_student_id
            WHERE photos.id = ?
            """,
            (photo_id,),
        ).fetchone()

    def photos_for_processing(self, include_failed: bool = False, include_done: bool = False) -> list[sqlite3.Row]:
        if include_done:
            return self.conn.execute("SELECT * FROM photos ORDER BY id").fetchall()
        statuses = ["Belum Diproses"]
        if include_failed:
            statuses.extend(["Gagal", "Perlu Review"])
        placeholders = ",".join("?" for _ in statuses)
        return self.conn.execute(
            f"SELECT * FROM photos WHERE processing_status IN ({placeholders}) ORDER BY id",
            statuses,
        ).fetchall()

    def update_photo_processing(
        self,
        photo_id: int,
        *,
        bg_removed_path: str | None = None,
        cropped_path: str | None = None,
        preview_path: str | None = None,
        face_detected: bool | None = None,
        status: str | None = None,
        review_status: str | None = None,
    ) -> None:
        updates: list[str] = ["updated_at = CURRENT_TIMESTAMP"]
        params: list[Any] = []
        values = {
            "bg_removed_path": bg_removed_path,
            "cropped_path": cropped_path,
            "preview_path": preview_path,
            "processing_status": status,
            "review_status": review_status,
        }
        for field, value in values.items():
            if value is not None:
                updates.append(f"{field} = ?")
                params.append(value)
        if face_detected is not None:
            updates.append("face_detected = ?")
            params.append(1 if face_detected else 0)
        params.append(photo_id)
        self.conn.execute(f"UPDATE photos SET {', '.join(updates)} WHERE id = ?", params)
        self.conn.commit()

    def insert_students(self, students: Iterable[dict[str, str]]) -> int:
        count = 0
        for student in students:
            name = (student.get("name") or "").strip()
            if not name:
                continue
            self.conn.execute(
                """
                INSERT INTO students(nis, name, class_name)
                VALUES(?, ?, ?)
                """,
                (
                    (student.get("nis") or "").strip(),
                    name,
                    (student.get("class_name") or "").strip(),
                ),
            )
            count += 1
        self.conn.commit()
        return count

    def list_students(self, search: str = "", only_unassigned: bool = False, limit: int = 200) -> list[sqlite3.Row]:
        query = "SELECT * FROM students"
        clauses: list[str] = []
        params: list[Any] = []
        if search:
            clauses.append("(name LIKE ? OR nis LIKE ? OR class_name LIKE ?)")
            like = f"%{search}%"
            params.extend([like, like, like])
        if only_unassigned:
            clauses.append("is_assigned = 0")
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY is_assigned, class_name, name LIMIT ?"
        params.append(limit)
        return self.conn.execute(query, params).fetchall()

    def get_student(self, student_id: int) -> sqlite3.Row | None:
        return self.conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()

    def assign_photo(self, photo_id: int, student_id: int) -> None:
        current = self.get_photo(photo_id)
        if current and current["assigned_student_id"]:
            self.conn.execute("UPDATE students SET is_assigned = 0, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (current["assigned_student_id"],))
        self.conn.execute(
            """
            UPDATE photos
            SET assigned_student_id = ?, review_status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (student_id, REVIEW_NORMAL, photo_id),
        )
        self.conn.execute(
            "UPDATE students SET is_assigned = 1, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (student_id,),
        )
        self.conn.commit()

    def mark_review(self, photo_id: int) -> None:
        self.conn.execute(
            """
            UPDATE photos
            SET review_status = ?, processing_status = CASE
                WHEN processing_status = 'Belum Diproses' THEN processing_status
                ELSE ?
            END,
            updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (REVIEW_NEEDED, REVIEW_NEEDED, photo_id),
        )
        self.conn.commit()

    def set_final_path(self, photo_id: int, final_path: str) -> None:
        self.conn.execute(
            "UPDATE photos SET final_path = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (final_path, photo_id),
        )
        self.conn.commit()

    def dashboard_counts(self) -> dict[str, int]:
        row = self.conn.execute(
            """
            SELECT
                COUNT(*) AS total_photos,
                SUM(CASE WHEN processing_status = 'Selesai Diproses' THEN 1 ELSE 0 END) AS processed,
                SUM(CASE WHEN processing_status = 'Belum Diproses' THEN 1 ELSE 0 END) AS unprocessed,
                SUM(CASE WHEN assigned_student_id IS NOT NULL THEN 1 ELSE 0 END) AS assigned,
                SUM(CASE WHEN assigned_student_id IS NULL THEN 1 ELSE 0 END) AS unassigned,
                SUM(CASE WHEN processing_status = 'Perlu Review' OR review_status = 'Perlu Review' THEN 1 ELSE 0 END) AS review,
                SUM(CASE WHEN processing_status = 'Gagal' THEN 1 ELSE 0 END) AS failed
            FROM photos
            """
        ).fetchone()
        student_row = self.conn.execute("SELECT COUNT(*) AS total_students FROM students").fetchone()
        return {
            "total_photos": row["total_photos"] or 0,
            "total_students": student_row["total_students"] or 0,
            "processed": row["processed"] or 0,
            "unprocessed": row["unprocessed"] or 0,
            "assigned": row["assigned"] or 0,
            "unassigned": row["unassigned"] or 0,
            "review": row["review"] or 0,
            "failed": row["failed"] or 0,
        }
