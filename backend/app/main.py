from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import SessionLocal, engine

# Create tables on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Connecticut Municipal Jobs Widget")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/api/municipalities", response_model=list[schemas.MunicipalityRead])
def list_municipalities(db: Session = Depends(get_db)):
    return crud.get_municipalities(db)


@app.get("/api/jobs", response_model=list[schemas.JobPostingRead])
def list_job_postings(
    municipality_id: Optional[int] = None,
    keyword: Optional[str] = None,
    employment_type: Optional[str] = None,
    db: Session = Depends(get_db),
):
    return crud.list_jobs(db, municipality_id=municipality_id, keyword=keyword, employment_type=employment_type)


@app.get("/api/jobs/{job_id}", response_model=schemas.JobPostingRead)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = crud.get_job_posting(db, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.post("/api/profile", response_model=schemas.UserProfileRead)
def create_or_update_profile(payload: schemas.UserProfileCreate, db: Session = Depends(get_db)):
    return crud.upsert_profile(db, payload)


@app.get("/api/profile/{profile_id}", response_model=schemas.UserProfileRead)
def get_profile(profile_id: int, db: Session = Depends(get_db)):
    profile = crud.get_profile(db, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@app.post("/api/autofill-preview", response_model=schemas.AutofillPreview)
def autofill_preview(payload: schemas.AutofillRequest, db: Session = Depends(get_db)):
    job = crud.get_job_posting(db, payload.job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    profile = crud.get_profile(db, payload.profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    municipality = job.municipality
    mapping = crud.get_form_mapping(db, municipality.id) if municipality else None

    profile_fields = {
        "name_first": profile.name_first,
        "name_last": profile.name_last,
        "email": profile.email,
        "phone": profile.phone,
        "address_line1": profile.address_line1,
        "address_line2": profile.address_line2,
        "city": profile.city,
        "state": profile.state,
        "zip": profile.zip,
    }

    form_fill = {}
    if mapping and mapping.field_mappings_json:
        for form_key, canonical in mapping.field_mappings_json.items():
            canonical_key = canonical.replace("profile.", "")
            form_fill[form_key] = profile_fields.get(canonical_key)

    return schemas.AutofillPreview(
        job_id=job.id,
        municipality=municipality.name if municipality else None,
        system_type=municipality.system_type if municipality else None,
        profile_fields=profile_fields,
        form_fill=form_fill,
    )


# Static files (frontend build). If the frontend is built to frontend/dist, serve it.
FRONTEND_DIST = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="static")


@app.get("/health")
def health_check():
    return {"status": "ok"}
