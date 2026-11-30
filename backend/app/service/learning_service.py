import json

from app.service.ai_service import MODEL, client


def generate_learning_plan(skills, skill_gaps, career_goal):

    prompt = f"""
    You are an expert career learning advisor.

    Student skills: {skills}
    Student skill gaps: {skill_gaps}
    Career goal: {career_goal}

    Create a learning plan with 5 learning topics.

    Return valid JSON in this format:

    {{
        "learning_plan": [
            {{
                "topic": "FastAPI",
                "level": "Beginner",
                "objective": "Learn API development",
                "tasks": [
                    "Understand FastAPI",
                    "Learn routing",
                    "Build a small API"
                ],
                "estimated_hours": 5
            }}
        ]
    }}

    Generate practical learning topics.
    Do not generate URLs.
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are an expert learning advisor. Return valid JSON only."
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