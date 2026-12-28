
from pathlib import Path
import io
import pandas as pd
from typing import Annotated

from fastapi import (
    FastAPI,
    Depends,
    File,
    HTTPException,
    Query,
    UploadFile
)
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.analytics import (
    overview,
    skill_demand,
    jobs_by_location,
    jobs_by_role,
    salary_summary,
    top_companies,
    experience_distribution,
    skill_comparison
)
from app.data_processor import clean_jobs
from app.database import Base, engine, get_db
from app.models import Job


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Job Market Intelligence System",
    version="1.0.0",
    description="Ingest, search, and analyze permitted job-posting data."
)


@app.get("/health")
def health():
    return {"status": "ok"}


def serialize(job):
    return {
        col.name: getattr(job, col.name)
        for col in Job.__table__.columns
    }


@app.get("/jobs")
def list_jobs(
    db: Annotated[Session, Depends(get_db)],
    role: str | None = None,
    location: str | None = None,
    skill: str | None = None,
    search: str | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0)
):
    query = select(Job)

    if role:
        query = query.where(Job.title.ilike(f"%{role.strip()}%"))

    if location:
        query = query.where(Job.location.ilike(f"%{location.strip()}%"))

    if skill:
        query = query.where(Job.skills.ilike(f"%{skill.strip()}%"))

    if search:
        term = f"%{search.strip()}%"
        query = query.where(
            or_(
                Job.title.ilike(term),
                Job.company.ilike(term),
                Job.description.ilike(term)
            )
        )

    rows = db.scalars(
        query.order_by(Job.created_at.desc())
        .offset(offset)
        .limit(limit)
    ).all()

    return [serialize(row) for row in rows]


@app.get("/jobs/{job_id}")
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job listing not found"
        )

    return serialize(job)


@app.post("/ingest/csv")
async def ingest_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Upload a .csv file."
        )

    try:
        frame = pd.read_csv(io.BytesIO(await file.read()))

        cleaned = clean_jobs(
            frame,
            source=f"upload:{Path(file.filename).name}"
        )

        rows = cleaned.astype(object).where(
            pd.notna(cleaned), None
        ).to_dict(orient="records")

        inserted = skipped = 0

        for row in rows:
            exists = db.query(Job.id).filter_by(
                source=row["source"],
                source_job_id=row["source_job_id"]
            ).first()

            if exists:
                skipped += 1
            else:
                db.add(Job(**row))
                inserted += 1

        db.commit()

        return {
            "received": len(rows),
            "inserted": inserted,
            "skipped_duplicates": skipped
        }

    except (ValueError, pd.errors.ParserError) as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc


# Existing analytics endpoints

@app.get("/analytics/overview")
def api_overview(db: Session = Depends(get_db)):
    return overview(db)


@app.get("/analytics/skills")
def api_skills(
    db: Session = Depends(get_db),
    role: str | None = None,
    limit: int = Query(10, ge=1, le=100)
):
    return skill_demand(db, role, limit)


@app.get("/analytics/locations")
def api_locations(db: Session = Depends(get_db)):
    return jobs_by_location(db)


@app.get("/analytics/roles")
def api_roles(db: Session = Depends(get_db)):
    return jobs_by_role(db)


@app.get("/analytics/salaries")
def api_salaries(db: Session = Depends(get_db)):
    return salary_summary(db)


@app.get("/analytics/companies")
def api_companies(
    db: Session = Depends(get_db),
    limit: int = Query(10, ge=1, le=100)
):
    return top_companies(db, limit)


@app.get("/analytics/experience")
def api_experience(db: Session = Depends(get_db)):
    return experience_distribution(db)


# NEW: Skill comparison across selected roles

@app.get("/analytics/skill-comparison")
def api_skill_comparison(
    roles: Annotated[list[str], Query(min_length=1)],
    db: Session = Depends(get_db)
):
    if len(roles) < 2:
        raise HTTPException(
            status_code=400,
            detail="Select at least two job roles for comparison."
        )

    if len(roles) > 5:
        raise HTTPException(
            status_code=400,
            detail="You can compare a maximum of five job roles."
        )

    return skill_comparison(db, roles)
