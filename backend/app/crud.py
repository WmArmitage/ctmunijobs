from __future__ import annotations

from typing import List, Optional

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from . import models, schemas


def get_municipalities(db: Session) -> List[models.Municipality]:
    return list(db.scalars(select(models.Municipality).order_by(models.Municipality.name)).all())


def upsert_municipality(db: Session, data: schemas.MunicipalityBase) -> models.Municipality:
    municipality = db.scalar(select(models.Municipality).where(models.Municipality.name == data.name))
    if not municipality:
        municipality = models.Municipality(name=data.name)
        db.add(municipality)
    municipality.website_url = data.website_url
    municipality.careers_url = data.careers_url
    municipality.system_type = data.system_type
    municipality.notes = data.notes
    db.commit()
    db.refresh(municipality)
    return municipality


def create_job_posting(db: Session, data: schemas.JobPostingCreate) -> models.JobPosting:
    job = models.JobPosting(**data.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def update_job_posting(db: Session, job: models.JobPosting, data: schemas.JobPostingCreate) -> models.JobPosting:
    for field, value in data.model_dump().items():
        setattr(job, field, value)
    db.commit()
    db.refresh(job)
    return job


def get_job_posting(db: Session, job_id: int) -> Optional[models.JobPosting]:
    return db.get(models.JobPosting, job_id)


def list_jobs(
    db: Session,
    municipality_id: Optional[int] = None,
    keyword: Optional[str] = None,
    employment_type: Optional[str] = None,
) -> List[models.JobPosting]:
    stmt = select(models.JobPosting).join(models.JobPosting.municipality)
    if municipality_id:
        stmt = stmt.where(models.JobPosting.municipality_id == municipality_id)
    if employment_type:
        stmt = stmt.where(models.JobPosting.employment_type == employment_type)
    if keyword:
        kw = f"%{keyword.lower()}%"
        stmt = stmt.where(
            or_(
                models.JobPosting.title.ilike(kw),
                models.JobPosting.department.ilike(kw),
                models.JobPosting.description_text.ilike(kw),
            )
        )
    stmt = stmt.order_by(models.JobPosting.posted_date.desc().nullslast(), models.JobPosting.id.desc())
    return list(db.scalars(stmt).unique().all())


def upsert_profile(db: Session, payload: schemas.UserProfileBase) -> models.UserProfile:
    profile = db.scalar(select(models.UserProfile).where(models.UserProfile.email == payload.email))
    if not profile:
        profile = models.UserProfile(email=payload.email, name_first=payload.name_first, name_last=payload.name_last)
        db.add(profile)
    for field, value in payload.model_dump().items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile


def get_profile(db: Session, profile_id: int) -> Optional[models.UserProfile]:
    return db.get(models.UserProfile, profile_id)


def get_form_mapping(db: Session, municipality_id: int) -> Optional[models.FormMapping]:
    return db.scalar(select(models.FormMapping).where(models.FormMapping.municipality_id == municipality_id))


def create_sample_data(db: Session) -> None:
    newington = upsert_municipality(
        db,
        schemas.MunicipalityBase(
            name="Newington",
            website_url="https://www.newingtonct.gov/",
            careers_url="https://www.newingtonct.gov/jobs",
            system_type="pdf",
            notes="Uploads PDF forms",
        ),
    )
    hartford = upsert_municipality(
        db,
        schemas.MunicipalityBase(
            name="Hartford",
            website_url="https://www.hartfordct.gov/",
            careers_url="https://www.hartfordct.gov/jobs",
            system_type="neogov",
            notes="Uses NEOGOV",
        ),
    )

    existing_jobs = list(db.scalars(select(models.JobPosting)).all())
    if existing_jobs:
        return

    create_job_posting(
        db,
        schemas.JobPostingCreate(
            municipality_id=newington.id,
            title="Assistant Town Planner",
            department="Planning",
            employment_type="full-time",
            location_text="Newington, CT",
            description_text="Assist with community planning initiatives and zoning research.",
            apply_url="https://www.newingtonct.gov/jobs/planner",
        ),
    )
    create_job_posting(
        db,
        schemas.JobPostingCreate(
            municipality_id=hartford.id,
            title="Public Works Crew Member",
            department="Public Works",
            employment_type="full-time",
            location_text="Hartford, CT",
            description_text="Support street maintenance and snow operations.",
            apply_url="https://www.governmentjobs.com/careers/hartford",
            raw_source_data_json={"ats": "neogov"},
        ),
    )
