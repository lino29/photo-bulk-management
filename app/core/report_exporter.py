from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.core.database import Database


class ReportExporter:
    def __init__(self, db: Database):
        self.db = db

    def export_excel(self, output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        students = self.db.list_students(limit=100_000)
        photos = self.db.list_photos()

        assigned_by_student = {
            photo["assigned_student_id"]: photo
            for photo in photos
            if photo["assigned_student_id"] is not None
        }
        rows: list[dict[str, str]] = []
        for student in students:
            photo = assigned_by_student.get(student["id"])
            rows.append(
                {
                    "NIS": student["nis"] or "",
                    "Nama Siswa": student["name"] or "",
                    "Kelas": student["class_name"] or "",
                    "Status Foto": "Ada" if photo else "Belum Ada",
                    "Nama File Final": Path(photo["final_path"]).name if photo and photo["final_path"] else "",
                    "Status Assignment": "Sudah" if photo else "Belum",
                }
            )

        for photo in photos:
            if photo["assigned_student_id"] is None:
                rows.append(
                    {
                        "NIS": "",
                        "Nama Siswa": "",
                        "Kelas": "",
                        "Status Foto": photo["processing_status"],
                        "Nama File Final": Path(photo["final_path"]).name if photo["final_path"] else "",
                        "Status Assignment": "Foto belum diberi nama",
                    }
                )

        pd.DataFrame(rows).to_excel(output_path, index=False)
        return output_path

