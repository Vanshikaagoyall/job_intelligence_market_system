# Job Market Intelligence System

## Problem
Job seekers need a clearer view of skills, roles, locations, and salary ranges represented in job listings. Listings from different sources have inconsistent formats and incomplete fields.

## Objective
Build a modular backend that ingests permitted job-posting data, standardizes and validates it, stores it, exposes search/filter APIs, and generates explainable insights.

## SDE Features
- Modular Python application
- CSV ingestion and optional external API connector
- Validation, normalization, and deduplication
- SQLite default; PostgreSQL support
- REST API for search, filtering, ingestion, and analytics
- Automated tests and environment configuration

## Analytics
- Skill demand overall and by role
- Job counts by location and role
- Salary summaries by role and currency when available
- Dataset overview metrics

## Technology
Python, Pandas, FastAPI, SQLAlchemy, SQLite/PostgreSQL, Pydantic, Requests, pytest.

Sample records are synthetic development data. Missing salary/experience is allowed. Insights describe the ingested dataset, not necessarily the entire labor market. External data must be accessed according to provider terms and rate limits.
