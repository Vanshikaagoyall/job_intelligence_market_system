import requests
from app.config import settings

class AdzunaClient:
    def __init__(self):
        if not settings.adzuna_app_id or not settings.adzuna_app_key:
            raise RuntimeError("Set ADZUNA_APP_ID and ADZUNA_APP_KEY in .env first.")
        self.app_id, self.app_key = settings.adzuna_app_id, settings.adzuna_app_key
        self.country = settings.adzuna_country

    def search(self, what: str, where: str = "India", page: int = 1) -> list[dict]:
        url = f"https://api.adzuna.com/v1/api/jobs/{self.country}/search/{page}"
        response = requests.get(url, params={
            "app_id": self.app_id, "app_key": self.app_key, "what": what, "where": where,
            "results_per_page": 50, "content-type": "application/json",
        }, timeout=30)
        response.raise_for_status()
        results = []
        for item in response.json().get("results", []):
            results.append({
                "source_job_id": str(item.get("id", "")), "title": item.get("title", ""),
                "company": (item.get("company") or {}).get("display_name", ""),
                "location": (item.get("location") or {}).get("display_name", ""),
                "description": item.get("description", ""), "skills": "",
                "salary_min": item.get("salary_min"), "salary_max": item.get("salary_max"),
                "currency": "INR" if self.country == "in" else "",
                "url": item.get("redirect_url", ""), "posted_at": item.get("created", ""),
            })
        return results
