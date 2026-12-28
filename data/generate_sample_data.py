
import csv
import random
from pathlib import Path

random.seed(42)

NUM_JOBS = 500

# Job roles and their relevant skills
ROLE_SKILLS = {
    "Data Analyst": [
        "Python", "SQL", "Excel", "Power BI", "Tableau",
        "Statistics", "Pandas", "NumPy", "Communication"
    ],
    "Business Analyst": [
        "SQL", "Excel", "Power BI", "Tableau",
        "Business Analysis", "Communication", "Problem Solving"
    ],
    "Product Analyst": [
        "SQL", "Python", "Excel", "Statistics",
        "A/B Testing", "Product Analytics", "Communication"
    ],
    "Software Engineer": [
        "C++", "Java", "Python", "Data Structures",
        "Algorithms", "OOP", "Git", "Problem Solving"
    ],
    "Python Developer": [
        "Python", "FastAPI", "Flask", "SQL",
        "PostgreSQL", "Git", "Docker", "REST APIs"
    ],
    "Data Scientist": [
        "Python", "SQL", "Statistics", "Machine Learning",
        "Pandas", "NumPy", "Scikit-learn"
    ],
    "Machine Learning Engineer": [
        "Python", "Machine Learning", "Deep Learning",
        "TensorFlow", "Docker", "AWS", "Git"
    ],
    "Backend Developer": [
        "Python", "Java", "FastAPI", "PostgreSQL",
        "MongoDB", "REST APIs", "Docker", "Git"
    ],
    "Database Developer": [
        "SQL", "PostgreSQL", "MySQL", "Database Design",
        "Query Optimization", "Python"
    ],
    "BI Analyst": [
        "SQL", "Power BI", "Tableau", "Excel",
        "Data Visualization", "DAX", "Statistics"
    ]
}

COMPANIES = [
    "TechNova", "Infosys", "DataWorks", "Innovate Labs",
    "CloudSphere", "NextGen Solutions", "Alpha Technologies",
    "Digital Minds", "Insight Corp", "CodeCraft",
    "Future Systems", "DataBridge", "Nexora Technologies"
]

LOCATIONS = [
    "Bangalore", "Mumbai", "Delhi", "Hyderabad",
    "Pune", "Chennai", "Gurgaon", "Noida",
    "Kolkata", "Ahmedabad"
]

EXPERIENCE_LEVELS = [
    ("0-1 years", 0, 1),
    ("1-2 years", 1, 2),
    ("2-3 years", 2, 3),
    ("3-5 years", 3, 5),
    ("5-7 years", 5, 7)
]

# Illustrative annual salary ranges in INR
ROLE_SALARIES = {
    "Data Analyst": (350000, 1200000),
    "Business Analyst": (400000, 1300000),
    "Product Analyst": (450000, 1400000),
    "Software Engineer": (450000, 1600000),
    "Python Developer": (400000, 1400000),
    "Data Scientist": (500000, 1800000),
    "Machine Learning Engineer": (550000, 2000000),
    "Backend Developer": (450000, 1600000),
    "Database Developer": (400000, 1400000),
    "BI Analyst": (350000, 1200000)
}

jobs = []

for i in range(1, NUM_JOBS + 1):

    title = random.choice(list(ROLE_SKILLS.keys()))
    company = random.choice(COMPANIES)
    location = random.choice(LOCATIONS)

    exp_label, exp_min, exp_max = random.choice(EXPERIENCE_LEVELS)

    base_min, base_max = ROLE_SALARIES[title]

    # Salary increases with experience.
    experience_factor = 1 + (exp_min * 0.12)

    salary_min = int(
        random.uniform(base_min, (base_min + base_max) / 2)
        * experience_factor
    )

    salary_max = int(
        random.uniform((base_min + base_max) / 2, base_max)
        * experience_factor
    )

    salary_max = max(salary_max, salary_min + 50000)

    available_skills = ROLE_SKILLS[title]
    job_skills = random.sample(
        available_skills,
        k=min(random.randint(4, 7), len(available_skills))
    )

    job = {
        "source_job_id": f"realistic-{i:04d}",
        "title": title,
        "company": company,
        "location": location,
        "experience": exp_label,
        "salary_min": salary_min,
        "salary_max": salary_max,
        "currency": "INR",
        "skills": ", ".join(job_skills),
        "url": f"https://example.com/jobs/realistic-{i}",
        "description": (
            f"We are hiring a {title} at {company}. "
            f"Candidates should have {exp_label} of experience. "
            f"Required skills include {', '.join(job_skills)}."
        )
    }

    jobs.append(job)

output_file = Path(__file__).parent / "sample_jobs_realistic.csv"

with open(output_file, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=jobs[0].keys())
    writer.writeheader()
    writer.writerows(jobs)

print(f"Successfully generated {NUM_JOBS} realistic synthetic job listings.")
print(f"File saved at: {output_file}")
