from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL")

client  = MongoClient(MONGODB_URL)


database = client["carrer_patform"]
user_collections = database["users"]
resume_collection = database['resumes']
resume_analyses_collection = database["resume_analyses"]
job_recommendations_collection = database["job_recommendations"]
interview_collections = database["interview_collections"]
interview_answer_collections = database["interview_answer_collections"]
interview_feedback_collections = database["interview_feedback_collections"]
learning_paths_collection = database["learning_paths"]

def check_database_connection():
    try:
        client.admin.command("ping")
        print("MongoDB connected successfully!")
        return True

    except Exception as error:
        print("MongoDB connection failed:", error)
        return False