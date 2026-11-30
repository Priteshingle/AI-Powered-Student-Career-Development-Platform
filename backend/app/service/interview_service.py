
import json
from app.service.ai_service import MODEL, client


def generate_questions(skills, job_role, difficulty, interview_type):

    prompt = f"""
You are an experienced technical interviewer.

Candidate skills: {skills}
Job role: {job_role}
Difficulty: {difficulty}
Interview type: {interview_type}

Generate 5 relevant interview questions.

Return valid JSON in this format:

{{
    "questions": [
        {{
            "question": "What is Python?",
            "topic": "Python",
            "difficulty": "{difficulty}"
        }}
    ]
}}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are an expert interviewer. Return valid JSON only."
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


def evaluate_answer(question, answer, job_role):

    prompt = f"""
You are an experienced interview evaluator.

Job role: {job_role}

Interview question:
{question}

Student answer:
{answer}

Evaluate the answer based on:
1. Technical correctness
2. Relevance
3. Clarity
4. Completeness

Return valid JSON:

{{
    "score": 8,
    "strengths": ["Good explanation"],
    "improvements": ["Add a practical example"],
    "feedback": "Your answer is clear and relevant."
}}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a fair interview evaluator. Return valid JSON only."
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
