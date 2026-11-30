
from fastapi.testclient import TestClient
from app.main import app
from app.routers.verify import get_current_user
from unittest.mock import MagicMock
import app.routers.interview as interview
from bson import ObjectId


client = TestClient(app)

fake_user = {
    "_id": "fake-user-id",
    "name": "Rahul"
}


def authenticate_user():
    app.dependency_overrides[get_current_user] = lambda: fake_user


def test_create_interview_success(monkeypatch):
    resume_id = str(ObjectId())

    mock_resume_collection = MagicMock()
    mock_resume_collection.find_one.return_value = {
        "resume_id": resume_id,
        "user_id": fake_user["_id"],
        "analysis": {
            "skills": ["Python", "FastAPI"]
        }
    }

    mock_interview_collection = MagicMock()
    mock_interview_collection.insert_one.return_value = MagicMock(
        inserted_id=ObjectId()
    )

    monkeypatch.setattr(
        interview,
        "resume_analyses_collection",
        mock_resume_collection
    )
    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_interview_collection
    )
    monkeypatch.setattr(
        interview,
        "generate_questions",
        lambda skills, role, difficulty, interview_type: {
            "questions": [
                {"question": "What is Python?"},
                {"question": "What is FastAPI?"}
            ]
        }
    )

    authenticate_user()

    try:
        response = client.post(
            f"/interviews/create/{resume_id}",
            json={
                "job_role": "Python Developer",
                "difficulty": "Easy",
                "interview_type": "Technical"
            }
        )

        assert response.status_code == 200
        assert response.json()["message"] == "Interview created successfully"
        assert len(response.json()["questions"]) == 2
        mock_interview_collection.insert_one.assert_called_once()
    finally:
        app.dependency_overrides.clear()


def test_create_interview_invalid_resume_id():
    authenticate_user()

    try:
        response = client.post(
            "/interviews/create/invalid-id",
            json={
                "job_role": "Python Developer",
                "difficulty": "Easy",
                "interview_type": "Technical"
            }
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid Id"
    finally:
        app.dependency_overrides.clear()


def test_create_interview_resume_not_found(monkeypatch):
    resume_id = str(ObjectId())

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = None

    monkeypatch.setattr(
        interview,
        "resume_analyses_collection",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.post(
            f"/interviews/create/{resume_id}",
            json={
                "job_role": "Python Developer",
                "difficulty": "Easy",
                "interview_type": "Technical"
            }
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Resume analysis not found"
    finally:
        app.dependency_overrides.clear()


def test_create_interview_no_skills(monkeypatch):
    resume_id = str(ObjectId())

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "resume_id": resume_id,
        "user_id": fake_user["_id"],
        "analysis": {
            "skills": []
        }
    }

    monkeypatch.setattr(
        interview,
        "resume_analyses_collection",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.post(
            f"/interviews/create/{resume_id}",
            json={
                "job_role": "Python Developer",
                "difficulty": "Easy",
                "interview_type": "Technical"
            }
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "No skills found in resume analysis"
    finally:
        app.dependency_overrides.clear()


def test_create_interview_ai_failure(monkeypatch):
    resume_id = str(ObjectId())

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "resume_id": resume_id,
        "user_id": fake_user["_id"],
        "analysis": {
            "skills": ["Python"]
        }
    }

    monkeypatch.setattr(
        interview,
        "resume_analyses_collection",
        mock_collection
    )

    def raise_error(*args):
        raise Exception("AI service unavailable")

    monkeypatch.setattr(interview, "generate_questions", raise_error)

    authenticate_user()

    try:
        response = client.post(
            f"/interviews/create/{resume_id}",
            json={
                "job_role": "Python Developer",
                "difficulty": "Easy",
                "interview_type": "Technical"
            }
        )

        assert response.status_code == 502
        assert response.json()["detail"] == "Failed to generate interview questions"
    finally:
        app.dependency_overrides.clear()


def test_create_interview_empty_questions(monkeypatch):
    resume_id = str(ObjectId())

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "resume_id": resume_id,
        "user_id": fake_user["_id"],
        "analysis": {
            "skills": ["Python"]
        }
    }

    monkeypatch.setattr(
        interview,
        "resume_analyses_collection",
        mock_collection
    )
    monkeypatch.setattr(
        interview,
        "generate_questions",
        lambda *args: {"questions": []}
    )

    authenticate_user()

    try:
        response = client.post(
            f"/interviews/create/{resume_id}",
            json={
                "job_role": "Python Developer",
                "difficulty": "Easy",
                "interview_type": "Technical"
            }
        )

        assert response.status_code == 502
        assert response.json()["detail"] == "Failed to generate interview questions"
    finally:
        app.dependency_overrides.clear()


def test_create_interview_invalid_difficulty():
    resume_id = str(ObjectId())

    authenticate_user()

    try:
        response = client.post(
            f"/interviews/create/{resume_id}",
            json={
                "job_role": "Python Developer",
                "difficulty": "Very Easy",
                "interview_type": "Technical"
            }
        )

        assert response.status_code == 422
    finally:
        app.dependency_overrides.clear()


def test_create_interview_invalid_interview_type():
    resume_id = str(ObjectId())

    authenticate_user()

    try:
        response = client.post(
            f"/interviews/create/{resume_id}",
            json={
                "job_role": "Python Developer",
                "difficulty": "Easy",
                "interview_type": "Coding"
            }
        )

        assert response.status_code == 422
    finally:
        app.dependency_overrides.clear()


def test_submit_answer_success(monkeypatch):
    interview_id = str(ObjectId())
    answer_id = ObjectId()

    mock_interview_collection = MagicMock()
    mock_interview_collection.find_one.return_value = {
        "_id": ObjectId(interview_id),
        "user_id": fake_user["_id"],
        "job_role": "Python Developer",
        "questions": [
            {"question": "What is Python?"}
        ]
    }

    mock_answer_collection = MagicMock()
    mock_answer_collection.insert_one.return_value = MagicMock(
        inserted_id=answer_id
    )

    mock_feedback_collection = MagicMock()

    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_interview_collection
    )
    monkeypatch.setattr(
        interview,
        "interview_answer_collections",
        mock_answer_collection
    )
    monkeypatch.setattr(
        interview,
        "interview_feedback_collections",
        mock_feedback_collection
    )
    monkeypatch.setattr(
        interview,
        "evaluate_answer",
        lambda question, answer, role: {
            "score": 8,
            "feedback": "Good answer"
        }
    )

    authenticate_user()

    try:
        response = client.post(
            f"/interviews/{interview_id}/answer",
            json={
                "question_index": 0,
                "answer": "Python is a programming language."
            }
        )

        assert response.status_code == 200
        assert response.json()["message"] == "Answer submitted successfully"
        assert response.json()["feedback"]["score"] == 8

        mock_answer_collection.insert_one.assert_called_once()
        mock_feedback_collection.insert_one.assert_called_once()
    finally:
        app.dependency_overrides.clear()


def test_submit_answer_invalid_interview_id():
    authenticate_user()

    try:
        response = client.post(
            "/interviews/invalid-id/answer",
            json={
                "question_index": 0,
                "answer": "My answer"
            }
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid interview ID"
    finally:
        app.dependency_overrides.clear()


def test_submit_answer_interview_not_found(monkeypatch):
    interview_id = str(ObjectId())

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = None

    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.post(
            f"/interviews/{interview_id}/answer",
            json={
                "question_index": 0,
                "answer": "My answer"
            }
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Interview id not found"
    finally:
        app.dependency_overrides.clear()


def test_submit_answer_invalid_question_index(monkeypatch):
    interview_id = str(ObjectId())

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": ObjectId(interview_id),
        "user_id": fake_user["_id"],
        "job_role": "Python Developer",
        "questions": [
            {"question": "What is Python?"}
        ]
    }

    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.post(
            f"/interviews/{interview_id}/answer",
            json={
                "question_index": 5,
                "answer": "My answer"
            }
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid question index"
    finally:
        app.dependency_overrides.clear()


def test_submit_answer_negative_question_index(monkeypatch):
    interview_id = str(ObjectId())

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": ObjectId(interview_id),
        "user_id": fake_user["_id"],
        "job_role": "Python Developer",
        "questions": [
            {"question": "What is Python?"}
        ]
    }

    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.post(
            f"/interviews/{interview_id}/answer",
            json={
                "question_index": -1,
                "answer": "My answer"
            }
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid question index"
    finally:
        app.dependency_overrides.clear()


def test_submit_answer_ai_failure(monkeypatch):
    interview_id = str(ObjectId())

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": ObjectId(interview_id),
        "user_id": fake_user["_id"],
        "job_role": "Python Developer",
        "questions": [
            {"question": "What is Python?"}
        ]
    }

    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_collection
    )

    def raise_error(*args):
        raise Exception("AI service unavailable")

    monkeypatch.setattr(interview, "evaluate_answer", raise_error)

    authenticate_user()

    try:
        response = client.post(
            f"/interviews/{interview_id}/answer",
            json={
                "question_index": 0,
                "answer": "Python is a programming language."
            }
        )

        assert response.status_code == 502
        assert response.json()["detail"] == "Failed to evaluate answer"
    finally:
        app.dependency_overrides.clear()


def test_get_interview_history_success(monkeypatch):
    interview_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find.return_value.sort.return_value = [
        {
            "_id": interview_id,
            "user_id": fake_user["_id"],
            "job_role": "Python Developer",
            "status": "in_progress"
        }
    ]

    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.get("/interviews/history")

        assert response.status_code == 200
        assert response.json()["total_interviews"] == 1
        assert response.json()["interviews"][0]["_id"] == str(interview_id)
    finally:
        app.dependency_overrides.clear()


def test_get_interview_history_empty(monkeypatch):
    mock_collection = MagicMock()
    mock_collection.find.return_value.sort.return_value = []

    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.get("/interviews/history")

        assert response.status_code == 200
        assert response.json()["total_interviews"] == 0
        assert response.json()["interviews"] == []
    finally:
        app.dependency_overrides.clear()


def test_get_interview_results_success(monkeypatch):
    interview_id = str(ObjectId())
    answer_id = ObjectId()

    mock_interview_collection = MagicMock()
    mock_interview_collection.find_one.return_value = {
        "_id": ObjectId(interview_id),
        "user_id": fake_user["_id"],
        "job_role": "Python Developer",
        "questions": [
            {"question": "What is Python?"},
            {"question": "What is FastAPI?"}
        ]
    }

    mock_answer_collection = MagicMock()
    mock_answer_collection.find.return_value = [
        {
            "_id": answer_id,
            "interview_id": interview_id,
            "user_id": fake_user["_id"],
            "question": "What is Python?",
            "answer": "Python is a programming language."
        }
    ]

    mock_feedback_collection = MagicMock()
    mock_feedback_collection.find_one.return_value = {
        "answer_id": answer_id,
        "feedback": {
            "score": 8,
            "feedback": "Good answer"
        }
    }

    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_interview_collection
    )
    monkeypatch.setattr(
        interview,
        "interview_answer_collections",
        mock_answer_collection
    )
    monkeypatch.setattr(
        interview,
        "interview_feedback_collections",
        mock_feedback_collection
    )

    authenticate_user()

    try:
        response = client.get(
            f"/interviews/{interview_id}/results"
        )

        assert response.status_code == 200
        assert response.json()["total_questions"] == 2
        assert response.json()["answered_questions"] == 1
        assert response.json()["results"][0]["feedback"]["score"] == 8
    finally:
        app.dependency_overrides.clear()


def test_get_interview_results_invalid_id():
    authenticate_user()

    try:
        response = client.get("/interviews/invalid-id/results")

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid interview ID"
    finally:
        app.dependency_overrides.clear()


def test_get_interview_results_not_found(monkeypatch):
    interview_id = str(ObjectId())

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = None

    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.get(
            f"/interviews/{interview_id}/results"
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Interview not found"
    finally:
        app.dependency_overrides.clear()


def test_get_interview_score_success(monkeypatch):
    interview_id = str(ObjectId())

    mock_interview_collection = MagicMock()
    mock_interview_collection.find_one.return_value = {
        "_id": ObjectId(interview_id),
        "user_id": fake_user["_id"],
        "job_role": "Python Developer"
    }

    mock_feedback_collection = MagicMock()
    mock_feedback_collection.find.return_value = [
        {"feedback": {"score": 8}},
        {"feedback": {"score": 6}},
        {"feedback": {"score": 10}}
    ]

    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_interview_collection
    )
    monkeypatch.setattr(
        interview,
        "interview_feedback_collections",
        mock_feedback_collection
    )

    authenticate_user()

    try:
        response = client.get(
            f"/interviews/{interview_id}/score"
        )

        assert response.status_code == 200
        assert response.json()["total_answers"] == 3
        assert response.json()["average_score"] == 8
        assert response.json()["maximum_score"] == 10
    finally:
        app.dependency_overrides.clear()


def test_get_interview_score_invalid_id():
    authenticate_user()

    try:
        response = client.get("/interviews/invalid-id/score")

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid interview ID"
    finally:
        app.dependency_overrides.clear()


def test_get_interview_score_not_found(monkeypatch):
    interview_id = str(ObjectId())

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = None

    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.get(
            f"/interviews/{interview_id}/score"
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Interview not found"
    finally:
        app.dependency_overrides.clear()


def test_get_interview_score_without_feedback(monkeypatch):
    interview_id = str(ObjectId())

    mock_interview_collection = MagicMock()
    mock_interview_collection.find_one.return_value = {
        "_id": ObjectId(interview_id),
        "user_id": fake_user["_id"],
        "job_role": "Python Developer"
    }

    mock_feedback_collection = MagicMock()
    mock_feedback_collection.find.return_value = []

    monkeypatch.setattr(
        interview,
        "interview_collections",
        mock_interview_collection
    )
    monkeypatch.setattr(
        interview,
        "interview_feedback_collections",
        mock_feedback_collection
    )

    authenticate_user()

    try:
        response = client.get(
            f"/interviews/{interview_id}/score"
        )

        assert response.status_code == 200
        assert response.json()["total_answers"] == 0
        assert response.json()["average_score"] == 0
    finally:
        app.dependency_overrides.clear()
