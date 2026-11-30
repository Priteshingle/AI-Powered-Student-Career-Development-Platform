
import os
import requests
from dotenv import load_dotenv

load_dotenv()

APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")


def search_jobs(skills, location="india"):

    if not APP_ID or not APP_KEY:
        raise ValueError("Adzuna API credentials are missing")

    country = "in" if location.lower() == "india" else "gb"

    url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"

    params = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
        "what": " ".join(skills[:3]),
        "results_per_page": 10,
        "content-type": "application/json"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    jobs = []

    for job in data.get("results", []):
        jobs.append({
            "job_title": job.get("title"),
            "company_name": job.get("company", {}).get("display_name"),
            "location": job.get("location", {}).get("display_name"),
            "description": job.get("description"),
            "apply_link": job.get("redirect_url")
        })

    return jobs
