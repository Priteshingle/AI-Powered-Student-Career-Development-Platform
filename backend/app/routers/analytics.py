from fastapi import APIRouter, Depends

from app.routers.verify import get_current_user

from app.database.connection import (
    resume_collection,
    resume_analyses_collection,
    job_recommendations_collection,
    interview_collections,
    interview_answer_collections,
    interview_feedback_collections
)


router = APIRouter(
    prefix="/analytics",
    tags=["Progress Analytics"]
)


@router.get("/dashboard")
def get_dashboard_analytics(
    current_user=Depends(get_current_user)
):

    user_id = current_user["_id"]

   
    total_resumes = resume_collection.count_documents({
        "user_id": user_id
    })


    total_analyses = resume_analyses_collection.count_documents({
        "user_id": user_id
    })


    total_job_recommendations = job_recommendations_collection.count_documents({
        "user_id": user_id
    })


    total_interviews = interview_collections.count_documents({
        "user_id": user_id
    })


    completed_interviews = interview_collections.count_documents({
        "user_id": user_id,
        "status": "completed"
    })

    total_answers = interview_answer_collections.count_documents({
        "user_id": user_id
    })

    
    feedbacks = list(interview_feedback_collections.find({
        "user_id": user_id
    }))

    scores = []

    for item in feedbacks:

        feedback = item.get("feedback", {})

        if isinstance(feedback, dict):

            score = feedback.get("score")

            if isinstance(score, (int, float)):
                scores.append(score)

    
    average_score = 0

    if scores:
        average_score = round(
            sum(scores) / len(scores),
            2
        )

    return {
        "message": "Analytics retrieved successfully",

        "resume_statistics": {
            "total_uploaded": total_resumes,
            "total_analyzed": total_analyses
        },

        "job_statistics": {
            "total_recommendations": total_job_recommendations
        },

        "interview_statistics": {
            "total_interviews": total_interviews,
            "completed_interviews": completed_interviews,
            "total_answers": total_answers,
            "average_score": average_score
        }
    }


