from fastapi import FastAPI,HTTPException,Depends,Response
from app.database.connection import user_collections,check_database_connection
from bson import ObjectId
from app.config.security import ph,verify_acess_token,create_acess_token,verify_pass
from fastapi.security import HTTPBearer , HTTPAuthorizationCredentials
from app.routers.verify import get_current_user
from app.routers.users import router as users_router
from app.schemas.schema import Schema,RegisterStudent,LoginStudent
from app.routers.resume import router as resume_router
from app.routers.jobs import router as recommend
from app.routers.interview import router as interview
from app.routers.learning import router as learning_router
from app.routers.analytics import router as analytics_router
from fastapi.middleware.cors import CORSMiddleware




app = FastAPI(title="AI-Powered Student Career Development Platform")


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(users_router)
app.include_router(resume_router)
app.include_router(recommend)
app.include_router(interview)
app.include_router(learning_router)
app.include_router(analytics_router)





@app.get('/')
def home():
    return {"message":"Api working fine"}


@app.get('/database-check')
def check_db():
    if check_database_connection():
        return {"message":"Connection will be fine"}
    else:
        raise HTTPException(
            status_code=500,
            detail="Connection fail"
            
        )

@app.post('/add_data')
def create_student(data:Schema):
    data_dump = data.model_dump() #We want data in json formt
    result = user_collections.insert_one(data_dump)

    return {
        "message":"Student created succesfully",
        "student_id":str(result.inserted_id)
    }

@app.get("/students")
def get_student():
    student = []

    for stu in user_collections.find():
        stu["_id"]=str(stu["_id"])
        student.append(stu)

    return student



@app.get("/student/{student_id}")
def get_one_student(student_id:str):
    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student id"

        )
    student = user_collections.find_one(
        {
            "_id":ObjectId(student_id)
        }
    )

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student Not Found"
        )

    student["_id"] = str(student["_id"])

    return student



@app.post("/auth/register")
def register_student(student:RegisterStudent):
    existing_student = user_collections.find_one({
        "email":student.email
    })  
    if existing_student:
        raise HTTPException(
            status_code=401,
            detail="Student aleraday exits"
        )

    hased_pass = ph.hash(student.password)

    student_data = {
        "name":student.name,
        "email":student.email,
        "password":hased_pass
    }

    result = user_collections.insert_one(student_data)

    return {
        "message":"Student registered Sucessfully",
        "id":str(result.inserted_id)
    }

@app.post("/auth/login")
def login_student(student: LoginStudent,response:Response):

    existing_student = user_collections.find_one(
        {"email": student.email}
    )

    if not existing_student:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    password = verify_pass(
        student.password,
        existing_student["password"]
    )

    if not password:
        raise HTTPException(
            status_code=401,
            detail="Invalid password"
        )

    access_token = create_acess_token(
        str(existing_student["_id"])
    )
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,
        max_age=30
    )

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.get("/auth/me")
def get_user(current_user = Depends(get_current_user)):
  return {
        "message": "Authenticated ",
        "user": current_user
    }





