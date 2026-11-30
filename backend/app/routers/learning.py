from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone
from bson import ObjectId

from app.routers.verify import get_current_user

from app.database.connection import (
    resume_analyses_collection,
    learning_paths_collection
)

from app.schemas.schema import LearningPlanSchema
from app.service.learning_service import generate_learning_plan


router = APIRouter(
    prefix="/learning",
    tags=["Learning Management"]
)



@router.post("/create")
def create_learning_plan(
    request: LearningPlanSchema,
    current_user=Depends(get_current_user)
):

    if not ObjectId.is_valid(request.resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    resume_analysis = resume_analyses_collection.find_one({
        "resume_id": request.resume_id,
        "user_id": current_user["_id"]
    })

    if resume_analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Resume analysis not found"
        )

    analysis = resume_analysis.get("analysis", {})

    skills = analysis.get("skills", [])
    skill_gaps = analysis.get("skill_gaps", [])

    if not skill_gaps:
        raise HTTPException(
            status_code=400,
            detail="No skill gaps found"
        )

    try:
        result = generate_learning_plan(
            skills,
            skill_gaps,
            "Student career development"
        )

        learning_plan = result.get("learning_plan", [])

        if not learning_plan:
            raise ValueError("No learning plan generated")

    except Exception as e:
        print("LEARNING ERROR:", repr(e))

        raise HTTPException(
            status_code=502,
            detail="Failed to generate learning plan"
        )

    for topic in learning_plan:
        topic["completed"] = False

    learning_data = {
        "user_id": current_user["_id"],
        "resume_id": request.resume_id,
        "learning_plan": learning_plan,
        "created_at": datetime.now(timezone.utc)
    }

    result = learning_paths_collection.insert_one(learning_data)

    return {
        "message": "Learning plan created successfully",
        "learning_id": str(result.inserted_id),
        "learning_plan": learning_plan
    }



@router.get("/")
def get_learning_plan(
    current_user=Depends(get_current_user)
):

    plans = list(learning_paths_collection.find({
        "user_id": current_user["_id"]
    }).sort("created_at", -1))

    for plan in plans:
        plan["_id"] = str(plan["_id"])

    return {
        "total_plans": len(plans),
        "plans": plans
    }




@router.patch("/{learning_id}/complete/{topic_index}")
def complete_learning_topic(
    learning_id: str,
    topic_index: int,
    current_user=Depends(get_current_user)
):

    if not ObjectId.is_valid(learning_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid learning ID"
        )

    plan = learning_paths_collection.find_one({
        "_id": ObjectId(learning_id),
        "user_id": current_user["_id"]
    })

    if plan is None:
        raise HTTPException(
            status_code=404,
            detail="Learning plan not found"
        )

    topics = plan.get("learning_plan", [])

    if topic_index < 0 or topic_index >= len(topics):
        raise HTTPException(
            status_code=400,
            detail="Invalid topic index"
        )

    learning_paths_collection.update_one(
        {
            "_id": ObjectId(learning_id),
            "user_id": current_user["_id"]
        },
        {
            "$set": {
                f"learning_plan.{topic_index}.completed": True
            }
        }
    )

    return {
        "message": "Learning topic completed successfully"
    }