
# Job Market Intelligence System

A Python-based job market analytics platform that collects, processes, stores, and analyses job listing data to identify hiring trends, in-demand skills, salary patterns, and employment opportunities.

## Project Overview

The Job Market Intelligence System combines backend development, database management, data processing, and interactive analytics in one application.

It allows users to explore job market trends through a REST API and an interactive Streamlit dashboard.

## Key Features

### 1. Job Data Management
- Import job listings through CSV files.
- Clean and normalize incoming data.
- Handle missing and inconsistent values.
- Detect duplicate job listings.
- Store structured records in an SQLite database.

### 2. Backend API
- Built using FastAPI.
- Retrieve and filter job listings.
- Search by job title, company, location, and skills.
- Support pagination.
- Upload CSV datasets through an API endpoint.

### 3. Job Market Analytics
- Overall job market statistics.
- Most in-demand technical and analytical skills.
- Job distribution by role and location.
- Salary analysis across job roles.
- Top hiring companies.
- Experience-level distribution.
- Skill comparison across multiple job roles.

### 4. Interactive Dashboard
- Built using Streamlit and Plotly.
- Overview of important job market metrics.
- Skills intelligence across different roles.
- Salary and hiring insights.
- Job explorer with search and filters.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Data Processing | Pandas |
| Dashboard | Streamlit |
| Visualizations | Plotly |
| API Testing | Swagger UI |
| Testing | Pytest |

## Dashboard Preview

### Overview
![Dashboard Overview](screenshots/overview.png)

### Skills Intelligence
![Skills Intelligence](screenshots/skills.png)

### Salary & Hiring
![Salary and Hiring](screenshots/salary_and_hiring.png)

### Job Explorer
![Job Explorer](screenshots/job_explorer.png)

## Project Architecture

```text
job_market_intelligence_system/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── data_processor.py
│   ├── analytics.py
│   ├── cli.py
│   │
│   └── sources/
│       ├── __init__.py
│       └── adzuna.py
│
├── data/
│   ├── sample_jobs.csv
│   ├── sample_jobs_large.csv
│   ├── sample_jobs_realistic.csv
│   └── generate_sample_data.py
│
├── tests/
│   ├── test_analytics.py
│   └── test_data_processor.py
│
├── dashboard.py
├── requirements.txt
├── README.md
├── project_requirement.md
├── .env.example
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone <https://github.com/Vanshikaagoyall/job_intelligence_market_system.git>
cd job_market_intelligence_system
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Update `.env` if you want to configure optional external data-source credentials.

### 5. Import sample data

```bash
python -m app.cli import-csv data/sample_jobs_realistic.csv
```

### 6. Generate analytics reports

```bash
python -m app.cli report
```

## Running the Application

The application requires two terminal sessions.

### Terminal 1: Start the FastAPI backend

```bash
uvicorn app.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

### Terminal 2: Start the Streamlit dashboard

```bash
streamlit run dashboard.py
```

Dashboard URL:

http://localhost:8501

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check backend status |
| GET | `/jobs` | Retrieve and filter jobs |
| GET | `/jobs/{job_id}` | Retrieve a specific job |
| POST | `/ingest/csv` | Upload CSV job data |
| GET | `/analytics/overview` | Overall statistics |
| GET | `/analytics/skills` | Skill demand analysis |
| GET | `/analytics/skill-comparison` | Compare skills across roles |
| GET | `/analytics/locations` | Jobs by location |
| GET | `/analytics/roles` | Jobs by role |
| GET | `/analytics/salaries` | Salary analysis |
| GET | `/analytics/companies` | Top hiring companies |
| GET | `/analytics/experience` | Experience distribution |

## Data Notes

The included datasets contain synthetic job listings generated for development, testing, and demonstration.

They do not represent verified live vacancies or actual employer salary offers.

The application also supports CSV imports. An optional Adzuna integration is included for external job data, subject to API credentials, availability, and provider terms.

Analytics reflect only the records imported into the system.

## Testing

Run the automated test suite using:

```bash
pytest -v
```

## Future Improvements

- Integrate additional job data sources.
- Add scheduled data collection.
- Improve job description and skill extraction.
- Introduce advanced salary and hiring trend analysis.
- Add automated data quality monitoring.
- Support PostgreSQL for larger deployments.
- Add user authentication and role-based access.

## Learning Outcomes

This project demonstrates practical implementation of:

- REST API development.
- Database design and ORM-based operations.
- Data cleaning and preprocessing.
- SQL querying and analytics.
- Interactive dashboard development.
- API integration and testing.
- Modular Python application architecture.

## Author

Vanshika Goyal 

Developed as a personal project to explore the intersection of software engineering, data analytics, and job market intelligence.
