import pandas as pd
import pytest
from app.data_processor import clean_jobs

def test_clean_and_deduplicate():
    frame = pd.DataFrame([
        {"job_title": " Data Analyst ", "company": " Acme ", "city": " Delhi ", "id": "1", "skills": "Python, SQL"},
        {"job_title": "Data Analyst", "company": "Acme", "city": "Delhi", "id": "1", "skills": "Python, SQL"},
    ])
    result = clean_jobs(frame)
    assert len(result) == 1
    assert result.iloc[0]["title"] == "Data Analyst"
    assert result.iloc[0]["location"] == "Delhi"

def test_title_is_required():
    with pytest.raises(ValueError):
        clean_jobs(pd.DataFrame([{"company": "Acme"}]))
