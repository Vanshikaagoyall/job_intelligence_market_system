
from collections import Counter
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Job


def split_skills(value: str) -> list[str]:
    if not value:
        return []

    return [
        x.strip()
        for x in value.replace(";", ",").replace("|", ",").split(",")
        if x.strip()
    ]


def overview(db: Session) -> dict:
    return {
        "total_jobs": db.scalar(select(func.count(Job.id))) or 0,
        "distinct_roles": db.scalar(
            select(func.count(func.distinct(Job.title)))
        ) or 0,
        "distinct_locations": db.scalar(
            select(func.count(func.distinct(Job.location))).where(
                Job.location != ""
            )
        ) or 0,
        "jobs_with_salary_data": db.scalar(
            select(func.count(Job.id)).where(
                Job.salary_min.is_not(None) | Job.salary_max.is_not(None)
            )
        ) or 0,
    }


def skill_demand(
    db: Session,
    role: str | None = None,
    limit: int = 10
) -> list[dict]:

    query = select(Job.skills)

    if role:
        query = query.where(
            func.lower(Job.title) == role.strip().lower()
        )

    counts = Counter()

    for value in db.scalars(query):
        counts.update(x.lower() for x in split_skills(value))

    return [
        {"skill": k, "count": v}
        for k, v in counts.most_common(limit)
    ]


def jobs_by_location(db: Session) -> list[dict]:
    rows = db.execute(
        select(Job.location, func.count(Job.id))
        .where(Job.location != "")
        .group_by(Job.location)
        .order_by(func.count(Job.id).desc())
    ).all()

    return [
        {"location": loc, "count": count}
        for loc, count in rows
    ]


def jobs_by_role(db: Session) -> list[dict]:
    rows = db.execute(
        select(Job.title, func.count(Job.id))
        .group_by(Job.title)
        .order_by(func.count(Job.id).desc())
    ).all()

    return [
        {"role": role, "count": count}
        for role, count in rows
    ]


def salary_summary(db: Session) -> list[dict]:
    rows = db.execute(
        select(
            Job.title,
            Job.currency,
            func.avg((Job.salary_min + Job.salary_max) / 2.0),
            func.min(Job.salary_min),
            func.max(Job.salary_max),
            func.count(Job.id)
        )
        .where(
            Job.salary_min.is_not(None) | Job.salary_max.is_not(None)
        )
        .group_by(Job.title, Job.currency)
    ).all()

    return [
        {
            "role": title,
            "currency": currency or "unspecified",
            "average_midpoint": round(float(avg), 2) if avg is not None else None,
            "minimum": low,
            "maximum": high,
            "listings_with_salary": count
        }
        for title, currency, avg, low, high, count in rows
    ]


# ANALYTIC 1: Top companies hiring

def top_companies(db: Session, limit: int = 10) -> list[dict]:
    rows = db.execute(
        select(Job.company, func.count(Job.id))
        .where(Job.company != "")
        .group_by(Job.company)
        .order_by(func.count(Job.id).desc(), Job.company.asc())
        .limit(limit)
    ).all()

    return [
        {"company": company, "job_count": count}
        for company, count in rows
    ]


# ANALYTIC 2: Experience-level distribution

def experience_distribution(db: Session) -> list[dict]:
    rows = db.execute(
        select(Job.experience, func.count(Job.id))
        .where(Job.experience != "")
        .group_by(Job.experience)
        .order_by(func.count(Job.id).desc(), Job.experience.asc())
    ).all()

    return [
        {"experience": experience, "job_count": count}
        for experience, count in rows
    ]


# ANALYTIC 3: Skill comparison across job roles

def skill_comparison(
    db: Session,
    roles: list[str]
) -> list[dict]:

    query = select(Job.title, Job.skills).where(
        func.lower(Job.title).in_(
            [role.strip().lower() for role in roles]
        )
    )

    counts = {}

    for title, skills in db.execute(query):
        role = title.strip()
        
        if role not in counts:
            counts[role] = Counter()

        # Count a skill only once per job listing
        unique_skills = {
            skill.lower()
            for skill in split_skills(skills)
        }

        counts[role].update(unique_skills)

    result = []

    for role, skill_counts in counts.items():
        for skill, count in skill_counts.items():
            result.append({
                "role": role,
                "skill": skill,
                "count": count
            })

    return result
