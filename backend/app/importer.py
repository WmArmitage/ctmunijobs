from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from sqlalchemy.orm import Session

from . import crud, schemas


def import_municipalities(db: Session, csv_path: Path) -> int:
    count = 0
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            municipality_data = schemas.MunicipalityBase(
                name=row.get("name") or row.get("Name") or "",
                website_url=row.get("website_url") or row.get("website") or row.get("Website"),
                careers_url=row.get("careers_url") or row.get("Careers URL") or row.get("hr_url"),
                system_type=row.get("system_type") or row.get("System") or row.get("ats"),
                notes=row.get("notes") or row.get("Notes"),
            )
            if not municipality_data.name:
                continue
            crud.upsert_municipality(db, municipality_data)
            count += 1
    return count
