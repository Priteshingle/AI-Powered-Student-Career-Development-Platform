from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List,Literal


class UpdateProfile(BaseModel):
    name: Optional[str] = None
    education: Optional[str] = None
    skills: Optional[List[str]] = None
    experience: Optional[str] = None
    career_goal: Optional[str] = None
    interests: Optional[List[str]] = None


class Schema(BaseModel):
    name: str = Field(...)
    email: EmailStr = Field(...)
    course: str


class RegisterStudent(BaseModel):
    name: str = Field(...,description="For entring a name")
    email: EmailStr = Field(...)
    password: str = Field(..., min_length=8)


class LoginStudent(BaseModel):
    email: EmailStr = Field(...)
    password: str = Field(...,min_length=8)





class InterviewScehma(BaseModel):
    job_role:str
    difficulty:Literal["Easy","Medium","Hard"]
    interview_type:Literal["Technical","HR"]



class InterviewAnswerSchema(BaseModel):
    question_index: int
    answer: str



class LearningPlanSchema(BaseModel):
    resume_id: str