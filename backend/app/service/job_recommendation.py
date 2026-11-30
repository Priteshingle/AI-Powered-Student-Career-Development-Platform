
import json
from app.service.ai_service import MODEL, client


def recommoned_job(skills, jobs):

    if not jobs:
        return {"recommendations": []}

    prompt = f"""
You are an expert career advisor.

Candidate skills:
{skills}

Real job listings:
{json.dumps(jobs)}

Your task:
1. Compare candidate skills with each job description.
2. Rank jobs based on skill matching.
3. Recommend the best 5 jobs.
4. Identify matching and missing skills.
5. Explain why each job is suitable.

IMPORTANT:
- Only recommend jobs from the provided listings.
- Never invent company names or job URLs.
- Preserve the original apply_link exactly.
- Return valid JSON only.

Expected format:

{{
    "recommendations": [
        {{
            "job_title": "Job title",
            "company_name": "Company",
            "location": "Job location",
            "matching_skills": [],
            "missing_skills": [],
            "reason": "Reason for recommendation",
            "apply_link": "Original URL"
        }}
    ]
}}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a career recommendation assistant. Return valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"}
    )

    result = response.choices[0].message.content

    return json.loads(result)
