from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from app.database import Base
from app.models import Job
from app.analytics import skill_demand, jobs_by_location, overview

def test_analytics_counts():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add_all([
            Job(source="test", source_job_id="1", title="Data Analyst", company="A", location="Delhi", skills="Python, SQL"),
            Job(source="test", source_job_id="2", title="Data Analyst", company="B", location="Delhi", skills="Python, Excel"),
        ])
        db.commit()
        assert skill_demand(db)[0] == {"skill": "python", "count": 2}
        assert jobs_by_location(db) == [{"location": "Delhi", "count": 2}]
        assert overview(db)["total_jobs"] == 2
