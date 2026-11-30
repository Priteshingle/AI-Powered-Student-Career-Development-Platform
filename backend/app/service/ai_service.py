import os
import json
from dotenv import load_dotenv
from groq import Groq


load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL ="openai/gpt-oss-20b"


def analyze_resume(resume_text: str):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": """
                You are an expert resume analyzer.

                Analyze the supplied resume and return valid JSON only.

                Include these fields:
                skills, projects, educatiodn, experience,
                strengths, skill_gaps, recommendations.

                Do not invent information missing from the resume.
                Use empty arrays when information is unavailable.
                """
            },
            {
                "role": "user",
                "content": resume_text
            }
        ],
        response_format={"type": "json_object"}
    )

    result = response.choices[0].message.content

    return json.loads(result)