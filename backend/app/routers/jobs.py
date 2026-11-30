from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from datetime import datetime, timezone

from app.routers.verify import get_current_user
from app.database.connection import resume_analyses_collection,job_recommendations_collection

from app.service.job_recommendation import recommoned_job
from app.service.job_search import search_jobs


router = APIRouter(
    prefix="/jobs",
    tags=["Job Recommendations"]

)

@router.post("/recommend/{resume_id}")
def job_recommd(
    resume_id:str,current_user=Depends(get_current_user)
):

    if not ObjectId.is_valid(resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume id"
        )

    resume_analysis = resume_analyses_collection.find_one({
        "resume_id":resume_id,
        "user_id":current_user["_id"]
    })


    if resume_analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Resume Analysis Not Found"
        )
    skills = resume_analysis.get("analysis",{}).get("skills",[])

    if not skills:
        raise HTTPException(
            status_code=400,
            detail="Skills not Found"
        )

    try:
        jobs = search_jobs(skills, location="india")

        recommend = recommoned_job(skills, jobs)

    except Exception as e:
        print("JOB RECOMMENDATION ERROR:", e)

        raise HTTPException(
            status_code=502,
            detail=f"Job recommendation failed : {str((e))}"
        )

    
    recommendation_data = {
        "user_id": current_user["_id"],
        "resume_id": resume_id,
        "recommendations": recommend.get("recommendations",[]),
        "created_at": datetime.now(timezone.utc)
    }

    result = job_recommendations_collection.insert_one(
        recommendation_data
    )

    return {
        "message": "Job recommendations generated successfully",
        "recommendation_id": str(result.inserted_id),
        "recommendations": recommendation_data["recommendations"]
    }