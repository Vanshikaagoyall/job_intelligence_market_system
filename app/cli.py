import argparse
import pandas as pd
from app.data_processor import read_csv_jobs, clean_jobs
from app.database import Base, SessionLocal, engine
from app.models import Job
from app.analytics import overview, skill_demand, jobs_by_location, jobs_by_role, salary_summary
from app.sources.adzuna import AdzunaClient

def save_records(db, records):
    inserted = skipped = 0
    for row in records:
        exists = db.query(Job.id).filter_by(source=row["source"], source_job_id=row["source_job_id"]).first()
        if exists:
            skipped += 1
        else:
            db.add(Job(**row))
            inserted += 1
    db.commit()
    return {"received": len(records), "inserted": inserted, "skipped_duplicates": skipped}

def import_csv(path):
    frame = read_csv_jobs(path)
    rows = frame.astype(object).where(pd.notna(frame), None).to_dict(orient="records")
    with SessionLocal() as db:
        print(save_records(db, rows))

def fetch_adzuna(what, where, pages):
    client = AdzunaClient()
    raw = []
    for page in range(1, pages + 1):
        raw.extend(client.search(what, where, page))
    if not raw:
        print("No listings returned.")
        return
    frame = clean_jobs(pd.DataFrame(raw), source="adzuna")
    rows = frame.astype(object).where(pd.notna(frame), None).to_dict(orient="records")
    with SessionLocal() as db:
        print(save_records(db, rows))

def report():
    with SessionLocal() as db:
        print("Overview:", overview(db))
        print("Top skills:", skill_demand(db))
        print("Locations:", jobs_by_location(db))
        print("Roles:", jobs_by_role(db))
        print("Salaries:", salary_summary(db))

def main():
    Base.metadata.create_all(bind=engine)
    parser = argparse.ArgumentParser(description="Job Market Intelligence System")
    sub = parser.add_subparsers(dest="command", required=True)
    csv_cmd = sub.add_parser("import-csv")
    csv_cmd.add_argument("path")
    api_cmd = sub.add_parser("fetch-adzuna")
    api_cmd.add_argument("--what", required=True)
    api_cmd.add_argument("--where", default="India")
    api_cmd.add_argument("--pages", type=int, default=1)
    sub.add_parser("report")
    args = parser.parse_args()
    if args.command == "import-csv":
        import_csv(args.path)
    elif args.command == "fetch-adzuna":
        fetch_adzuna(args.what, args.where, args.pages)
    else:
        report()

if __name__ == "__main__":
    main()
