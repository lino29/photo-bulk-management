from __future__ import annotations

from pathlib import Path

import pandas as pd


class StudentImporter:
    @staticmethod
    def read_table(path: Path) -> pd.DataFrame:
        suffix = path.suffix.lower()
        if suffix in {".xlsx", ".xls"}:
            return pd.read_excel(path)
        if suffix == ".csv":
            return pd.read_csv(path)
        raise ValueError("Format daftar siswa harus Excel atau CSV.")

    @staticmethod
    def guess_mapping(columns: list[str]) -> dict[str, str | None]:
        lowered = {column.lower().strip(): column for column in columns}

        def find(candidates: tuple[str, ...]) -> str | None:
            for candidate in candidates:
                if candidate in lowered:
                    return lowered[candidate]
            for column in columns:
                col = column.lower().strip()
                if any(candidate in col for candidate in candidates):
                    return column
            return None

        return {
            "name": find(("nama siswa", "nama", "name", "student name")),
            "nis": find(("nis", "nomor induk", "id siswa")),
            "class_name": find(("kelas", "class", "class_name", "rombel")),
        }

    @staticmethod
    def rows_from_mapping(df: pd.DataFrame, mapping: dict[str, str | None]) -> list[dict[str, str]]:
        name_col = mapping.get("name")
        if not name_col:
            raise ValueError("Kolom nama siswa wajib dipilih.")

        rows: list[dict[str, str]] = []
        for _, item in df.iterrows():
            name = "" if pd.isna(item.get(name_col)) else str(item.get(name_col)).strip()
            if not name:
                continue
            nis_col = mapping.get("nis")
            class_col = mapping.get("class_name")
            rows.append(
                {
                    "name": name,
                    "nis": "" if not nis_col or pd.isna(item.get(nis_col)) else str(item.get(nis_col)).strip(),
                    "class_name": "" if not class_col or pd.isna(item.get(class_col)) else str(item.get(class_col)).strip(),
                }
            )
        return rows

