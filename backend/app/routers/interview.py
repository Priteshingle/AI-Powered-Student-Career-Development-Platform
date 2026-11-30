from fastapi import APIRouter,Depends,HTTPException
from app.service.interview_service import evaluate_answer,generate_questions
from app.schemas.schema import InterviewScehma,InterviewAnswerSchema
from bson import ObjectId
from datetime import timezone,datetime
from app.routers.verify import get_current_user
from app.database.connection import resume_analyses_collection,interview_collections,interview_answer_collections,interview_feedback_collections



router = APIRouter(
    prefix="/interviews",
    tags=["AI Mock Interview"]
)



@router.post("/create/{resume_id}")
def create_resume(
    resume_id:str,request:InterviewScehma,current_user = Depends(get_current_user)
):


    if not ObjectId.is_valid(resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid Id"
        )

    resume_analysis = resume_analyses_collection.find_one({
        "resume_id":resume_id,
        "user_id":current_user["_id"]
    })

    

    if resume_analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Resume analysis not found"
        )

    skills = resume_analysis.get("analysis",{}).get("skills",[])

    if not skills:
        raise HTTPException(
            status_code=400,
            detail="No skills found in resume analysis"
        )

    try:
        result = generate_questions(

            skills,
            request.job_role,
            request.difficulty,
            request.interview_type)

        questions = result.get("questions", [])

        if not isinstance(questions, list) or not questions:
            raise ValueError("AI did not generate valid questions")

    except Exception as e:
        print("INTERVIEW GENERATION ERROR:", repr(e))

        raise HTTPException(
            status_code=502,
            detail="Failed to generate interview questions"
        )

    
    interview_data = {
        "user_id": current_user["_id"],
        "resume_id": resume_id,
        "job_role": request.job_role,
        "difficulty": request.difficulty,
        "interview_type": request.interview_type,
        "questions": questions,
        "status": "in_progress",
        "created_at": datetime.now(timezone.utc)
    }

    result = interview_collections.insert_one(interview_data)

    
    return {
        "message": "Interview created successfully",
        "interview_id": str(result.inserted_id),
        "questions": questions
    }


        




@router.post("/{interview_id}/answer")
def sumbit_answer(
    interview_id: str,
    request: InterviewAnswerSchema,
    current_user=Depends(get_current_user)
):

    if not ObjectId.is_valid(interview_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid interview ID"
        )

    interview = interview_collections.find_one({
        "_id": ObjectId(interview_id),
        "user_id": current_user["_id"]
    })

    if interview is None:
        raise HTTPException(
            status_code=404,
            detail="Interview id not found"
        )

    questions = interview.get("questions", [])

    if request.question_index < 0 or request.question_index >= len(questions):
        raise HTTPException(
            status_code=400,
            detail="Invalid question index"
        )

    question = questions[request.question_index]["question"]

    try:
        feedback = evaluate_answer(
            question,
            request.answer,
            interview["job_role"]
        )
    except Exception as e:
        print("ANSWER EVALUATION ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail="Failed to evaluate answer"
        )

    answer_data = {
        "interview_id": interview_id,
        "user_id": current_user["_id"],
        "question_index": request.question_index,
        "question": question,
        "answer": request.answer,
        "created_at": datetime.now(timezone.utc)
    }
    answer_result = interview_answer_collections.insert_one(answer_data)

    feedback_data = {
        "interview_id": interview_id,
        "user_id": current_user["_id"],
        "answer_id": answer_result.inserted_id,
        "feedback": feedback,
        "created_at": datetime.now(timezone.utc)
    }

    interview_feedback_collections.insert_one(feedback_data)

    return {
        "message": "Answer submitted successfully",
        "feedback": feedback
    }


@router.get("/history")
def get_interview_history(
    current_user=Depends(get_current_user)
):
    interviews = list(interview_collections.find(
        {"user_id": current_user["_id"]}
    ).sort("created_at", -1))

    for interview in interviews:
        interview["_id"] = str(interview["_id"])

    return {
        "total_interviews": len(interviews),
        "interviews": interviews
    }


@router.get("/{interview_id}/results")
def get_interview_results(
    interview_id: str,
    current_user=Depends(get_current_user)
):
    if not ObjectId.is_valid(interview_id):
        raise HTTPException(status_code=400, detail="Invalid interview ID")

    interview = interview_collections.find_one({
        "_id": ObjectId(interview_id),
        "user_id": current_user["_id"]
    })

    if interview is None:
        raise HTTPException(status_code=404, detail="Interview not found")

    answers = list(interview_answer_collections.find({
        "interview_id": interview_id,
        "user_id": current_user["_id"]
    }))

    results = []

    for answer in answers:
        feedback = interview_feedback_collections.find_one({
            "answer_id": answer["_id"],
            "user_id": current_user["_id"]
        })

        results.append({
            "question": answer["question"],
            "answer": answer["answer"],
            "feedback": feedback["feedback"] if feedback else None
        })

    return {
        "interview_id": interview_id,
        "job_role": interview["job_role"],
        "total_questions": len(interview.get("questions", [])),
        "answered_questions": len(answers),
        "results": results
    }


@router.get("/{interview_id}/score")
def get_interview_score(
    interview_id: str,
    current_user=Depends(get_current_user)
):
    if not ObjectId.is_valid(interview_id):
        raise HTTPException(status_code=400, detail="Invalid interview ID")

    interview = interview_collections.find_one({
        "_id": ObjectId(interview_id),
        "user_id": current_user["_id"]
    })

    if interview is None:
        raise HTTPException(status_code=404, detail="Interview not found")

    feedbacks = list(interview_feedback_collections.find({
        "interview_id": interview_id,
        "user_id": current_user["_id"]
    }))

    scores = [
        item["feedback"]["score"]
        for item in feedbacks
        if isinstance(item.get("feedback"), dict)
        and isinstance(item["feedback"].get("score"), (int, float))
    ]

    average_score = round(sum(scores) / len(scores), 2) if scores else 0
    
    return {
        "total_answers": len(scores),
        "average_score": average_score,
        "maximum_score": 10
    }