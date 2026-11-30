from app.routers.users import get_current_user

from fastapi import (UploadFile,File,Depends,HTTPException,APIRouter)

from app.database.connection import resume_collection,resume_analyses_collection
from bson import ObjectId
from fastapi.responses import FileResponse
import os
import uuid
from pathlib import Path
from app.service.resume_parser import extract_resume_text
from app.service.ai_service import analyze_resume
from datetime import datetime,timezone




router = APIRouter(
    prefix="/resume",
    tags=["Resumes"]
)



UPLOAD_RESUME = Path("uploads/resumes")


UPLOAD_RESUME.mkdir(parents=True, exist_ok=True)




@router.post("/uploads")
async def upload_resume(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user)
):

   
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    content = await file.read()

   
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File size must be below 5 MB"
        )


    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

 
    resume_id = str(uuid.uuid4())

    filename = f"{resume_id}.pdf"

    file_path = UPLOAD_RESUME / filename

    
    original_filename = os.path.basename(
        file.filename or "resume.pdf"
    )

    
    resume_data = {
        "user_id": current_user["_id"],
        "filename": original_filename,
        "stored_filename": filename,
        "file_path": str(file_path),
        "content_type": "application/pdf"
    }

    try:

       
        with open(file_path, "wb") as f:
            f.write(content)

       
        result = resume_collection.insert_one(resume_data)

    except Exception:

        
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Resume upload failed"
        )

    return {
        "message": "Resume uploaded successfully",
        "resume_id": str(result.inserted_id),
        "filename": original_filename
    }




@router.get("/")
def get_all_resume(
    current_user=Depends(get_current_user)
):

    resumes = list(
        resume_collection.find({
            "user_id": current_user["_id"]
        })
    )

    
    for resume in resumes:
        resume["_id"] = str(resume["_id"])

    return {
        "message": "Resume Fetch",
        "total_resumes": len(resumes),
        "resumes": resumes
    }



@router.get("/{resume_id}")
def get_resume(
    resume_id: str,
    current_user=Depends(get_current_user)
):

    
    if not ObjectId.is_valid(resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    resume = resume_collection.find_one({
        "_id": ObjectId(resume_id),
        "user_id": current_user["_id"]
    })

    if resume is None:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )


    resume["_id"] = str(resume["_id"])

    return {
        "message": "Resume retrieved successfully",
        "resume": resume
    }




@router.get("/{resume_id}/download")
def download_resume(
    resume_id: str,
    current_user=Depends(get_current_user)
):

    
    if not ObjectId.is_valid(resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    
    resume = resume_collection.find_one({
        "_id": ObjectId(resume_id),
        "user_id": current_user["_id"]
    })

    if resume is None:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

   
    stored_filename = resume.get("stored_filename")

    if not stored_filename:
        raise HTTPException(
            status_code=404,
            detail="Resume file not found"
        )

    if Path(stored_filename).name != stored_filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid resume filename"
        )

    file_path = UPLOAD_RESUME / stored_filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Resume file not found"
        )

    
    return FileResponse(
        path=str(file_path),
        media_type="application/pdf",
        filename=resume["filename"]
    )


@router.delete("/{resume_id}")
def delete_resume(
    resume_id: str,
    current_user=Depends(get_current_user)
):

    if not ObjectId.is_valid(resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    
    resume = resume_collection.find_one({
        "_id": ObjectId(resume_id),
        "user_id": current_user["_id"]
    })

    if resume is None:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )


    stored_filename = resume.get("stored_filename")

    if not stored_filename:
        raise HTTPException(
            status_code=500,
            detail="Invalid stored resume filename"
        )

    
    if Path(stored_filename).name != stored_filename:
        raise HTTPException(
            status_code=500,
            detail="Invalid stored resume filename"
        )

    
    file_path = UPLOAD_RESUME / stored_filename


    if file_path.is_file():
        file_path.unlink()


    resume_collection.delete_one({
        "_id": ObjectId(resume_id),
        "user_id": current_user["_id"]
    })

    return {
        "message": "Resume deleted successfully",
        "resume_id": resume_id
    }










@router.post("/{resume_id}/analyze")
def analyze_updated_resume(
    resume_id: str,
    current_user=Depends(get_current_user)
):
    if not ObjectId.is_valid(resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    resume = resume_collection.find_one({
        "_id": ObjectId(resume_id),
        "user_id": current_user["_id"]
    })

    if resume is None:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    stored_filename = resume.get("stored_filename")

    if not stored_filename or Path(stored_filename).name != stored_filename:
        raise HTTPException(
            status_code=404,
            detail="Resume file not found"
        )

    file_path = UPLOAD_RESUME / stored_filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Resume file not found"
        )

    resume_text = extract_resume_text(str(file_path))

    if not resume_text:
        raise HTTPException(
            status_code=400,
            detail="Could not extract text from resume"
        )

    try:
        analysis = analyze_resume(resume_text)

    except Exception as e:
        print("GROQ ERROR:", e)

        raise HTTPException(
            status_code=502,
            detail=f"AI resume analysis failed: {str(e)}"
        )

    analysis_data = {
        "resume_id": str(resume["_id"]),
        "user_id": current_user["_id"],
        "analysis": analysis,
        "created_at": datetime.now(timezone.utc)
    }

    result = resume_analyses_collection.insert_one(analysis_data)

    return {
        "msg": "Resume analyzed successfully",
        "analysis_id": str(result.inserted_id),
        "analysis": analysis
    }