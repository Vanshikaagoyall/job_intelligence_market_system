import re
import pandas as pd

ALIASES = {
    "job_title": "title", "position": "title", "role": "title",
    "employer": "company", "organization": "company", "city": "location",
    "job_location": "location", "job_description": "description",
    "required_skills": "skills", "skill": "skills", "min_salary": "salary_min",
    "max_salary": "salary_max", "salary": "salary_min", "job_url": "url", "id": "source_job_id",
}

def clean_jobs(frame: pd.DataFrame, source: str = "csv") -> pd.DataFrame:
    # Standardize column names and common aliases from different sources.
    data = frame.copy()
    data.columns = [re.sub(r"[^a-z0-9]+", "_", str(c).strip().lower()).strip("_") for c in data.columns]
    data = data.rename(columns={k: v for k, v in ALIASES.items() if k in data.columns})
    if "title" not in data.columns:
        raise ValueError("A job title column is required (title, job_title, position, or role).")
    defaults = {
        "source_job_id": "", "company": "", "location": "", "description": "",
        "skills": "", "experience": "", "salary_min": None, "salary_max": None,
        "currency": "INR", "url": "", "posted_at": None,
    }
    for col, default in defaults.items():
        if col not in data.columns:
            data[col] = default
    text_cols = ["source_job_id", "title", "company", "location", "description", "skills", "experience", "currency", "url"]
    for col in text_cols:
        data[col] = data[col].fillna("").astype(str).str.strip()
    data["title"] = data["title"].str.replace(r"\s+", " ", regex=True)
    data["skills"] = data["skills"].str.replace(r"\s*,\s*", ", ", regex=True)
    data["salary_min"] = pd.to_numeric(data["salary_min"], errors="coerce")
    data["salary_max"] = pd.to_numeric(data["salary_max"], errors="coerce")
    data["posted_at"] = pd.to_datetime(data["posted_at"], errors="coerce", utc=True).dt.tz_localize(None)
    data["source"] = source
    fallback = data["title"].str.lower() + "|" + data["company"].str.lower() + "|" + data["location"].str.lower()
    data["source_job_id"] = data["source_job_id"].where(data["source_job_id"].ne(""), fallback)
    data = data[data["title"].ne("")]
    data = data.drop_duplicates(subset=["source", "source_job_id"], keep="first")
    cols = ["source", "source_job_id", "title", "company", "location", "description", "skills",
            "experience", "salary_min", "salary_max", "currency", "url", "posted_at"]
    return data[cols].reset_index(drop=True)

def read_csv_jobs(path: str, source: str = "csv") -> pd.DataFrame:
    return clean_jobs(pd.read_csv(path), source=source)
