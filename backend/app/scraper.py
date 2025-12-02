from __future__ import annotations

import json
from datetime import date
from typing import List

import httpx
from bs4 import BeautifulSoup
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import crud, models, schemas


HEADERS = {"User-Agent": "ct-municipal-jobs-bot/0.1"}


def detect_system(url: str | None) -> str | None:
    if not url:
        return None
    lowered = url.lower()
    if "neogov" in lowered or "governmentjobs.com" in lowered:
        return "neogov"
    if "munisselfservice" in lowered:
        return "munis"
    if "cleargov" in lowered:
        return "cleargov"
    return None


def parse_simple_html_listings(html: str, base_url: str) -> List[schemas.JobPostingCreate]:
    soup = BeautifulSoup(html, "html.parser")
    jobs: List[schemas.JobPostingCreate] = []
    for li in soup.select("li a, .job-listing a"):
        title = li.get_text(strip=True)
        href = li.get("href")
        if not title or not href:
            continue
        jobs.append(
            schemas.JobPostingCreate(
                municipality_id=0,  # placeholder, to be filled by caller
                title=title,
                apply_url=href if href.startswith("http") else base_url.rstrip("/") + "/" + href.lstrip("/"),
                description_text=None,
                department=None,
                employment_type=None,
                location_text=None,
            )
        )
    return jobs


def scrape_municipality(db: Session, municipality: models.Municipality) -> List[models.JobPosting]:
    if not municipality.careers_url:
        return []

    inferred_system = detect_system(municipality.careers_url)
    if inferred_system and municipality.system_type != inferred_system:
        municipality.system_type = inferred_system
        db.commit()

    try:
        response = httpx.get(municipality.careers_url, headers=HEADERS, timeout=10.0)
        response.raise_for_status()
    except Exception as exc:  # pragma: no cover - network errors
        print(f"Failed to fetch {municipality.careers_url}: {exc}")
        return []

    jobs_created: List[models.JobPosting] = []

    if municipality.system_type == "neogov":
        # Simple NEOGOV example: store a raw record pointing to careers page
        payload = schemas.JobPostingCreate(
            municipality_id=municipality.id,
            title="View open positions on NEOGOV",
            employment_type="other",
            location_text=municipality.name,
            description_text=f"{municipality.name} uses NEOGOV. Continue to the portal to view openings.",
            apply_url=municipality.careers_url,
            raw_source_data_json={"ats": "neogov"},
        )
        existing = db.scalar(
            select(models.JobPosting).where(
                models.JobPosting.municipality_id == municipality.id,
                models.JobPosting.apply_url == municipality.careers_url,
            )
        )
        if existing:
            crud.update_job_posting(db, existing, payload)
            jobs_created.append(existing)
        else:
            jobs_created.append(crud.create_job_posting(db, payload))
        return jobs_created

    parsed_jobs = parse_simple_html_listings(response.text, municipality.careers_url)
    for job_payload in parsed_jobs:
        job_payload.municipality_id = municipality.id
        existing = db.scalar(
            select(models.JobPosting).where(
                models.JobPosting.municipality_id == municipality.id,
                models.JobPosting.title == job_payload.title,
            )
        )
        if existing:
            crud.update_job_posting(db, existing, job_payload)
            jobs_created.append(existing)
        else:
            jobs_created.append(crud.create_job_posting(db, job_payload))
    return jobs_created


def scrape_all(db: Session) -> int:
    municipalities = db.scalars(select(models.Municipality)).all()
    total = 0
    for municipality in municipalities:
        scraped = scrape_municipality(db, municipality)
        total += len(scraped)
    return total
