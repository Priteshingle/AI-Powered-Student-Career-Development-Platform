
from fastapi.testclient import TestClient
from app.main import app
from app.routers.verify import get_current_user
from unittest.mock import MagicMock
import app.routers.learning as learning
from bson import ObjectId


client = TestClient(app)

fake_user = {
    "_id": "fake-user-id",
    "name": "Rahul"
}


def authenticate_user():
    app.dependency_overrides[get_current_user] = lambda: fake_user


def test_create_learning_plan_success(monkeypatch):
    resume_id = str(ObjectId())

    mock_resume_collection = MagicMock()
    mock_resume_collection.find_one.return_value = {
        "resume_id": resume_id,
        "user_id": fake_user["_id"],
        "analysis": {
            "skills": ["Python", "FastAPI"],
            "skill_gaps": ["Docker", "AWS"]
        }
    }

    mock_learning_collection = MagicMock()
    mock_learning_collection.insert_one.return_value = MagicMock(
        inserted_id=ObjectId()
    )

    monkeypatch.setattr(
        learning,
        "resume_analyses_collection",
        mock_resume_collection
    )

    monkeypatch.setattr(
        learning,
        "learning_paths_collection",
        mock_learning_collection
    )

    monkeypatch.setattr(
        learning,
        "generate_learning_plan",
        lambda skills, gaps, goal: {
            "learning_plan": [
                {"topic": "Docker", "description": "Learn Docker basics"},
                {"topic": "AWS", "description": "Learn AWS basics"}
            ]
        }
    )

    authenticate_user()

    try:
        response = client.post(
            "/learning/create",
            json={"resume_id": resume_id}
        )

        assert response.status_code == 200
        assert response.json()["message"] == "Learning plan created successfully"
        assert len(response.json()["learning_plan"]) == 2
        assert response.json()["learning_plan"][0]["completed"] is False

        mock_learning_collection.insert_one.assert_called_once()

    finally:
        app.dependency_overrides.clear()


def test_create_learning_plan_invalid_resume_id():
    authenticate_user()

    try:
        response = client.post(
            "/learning/create",
            json={"resume_id": "invalid-id"}
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid resume ID"

    finally:
        app.dependency_overrides.clear()


def test_create_learning_plan_resume_not_found(monkeypatch):
    resume_id = str(ObjectId())

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = None

    monkeypatch.setattr(
        learning,
        "resume_analyses_collection",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.post(
            "/learning/create",
            json={"resume_id": resume_id}
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Resume analysis not found"

    finally:
        app.dependency_overrides.clear()


def test_create_learning_plan_no_skill_gaps(monkeypatch):
    resume_id = str(ObjectId())

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "resume_id": resume_id,
        "user_id": fake_user["_id"],
        "analysis": {
            "skills": ["Python"],
            "skill_gaps": []
        }
    }

    monkeypatch.setattr(
        learning,
        "resume_analyses_collection",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.post(
            "/learning/create",
            json={"resume_id": resume_id}
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "No skill gaps found"

    finally:
        app.dependency_overrides.clear()


def test_create_learning_plan_ai_failure(monkeypatch):
    resume_id = str(ObjectId())

    mock_resume_collection = MagicMock()
    mock_resume_collection.find_one.return_value = {
        "resume_id": resume_id,
        "user_id": fake_user["_id"],
        "analysis": {
            "skills": ["Python"],
            "skill_gaps": ["Docker"]
        }
    }

    monkeypatch.setattr(
        learning,
        "resume_analyses_collection",
        mock_resume_collection
    )

    def raise_error(skills, gaps, goal):
        raise Exception("AI service unavailable")

    monkeypatch.setattr(
        learning,
        "generate_learning_plan",
        raise_error
    )

    authenticate_user()

    try:
        response = client.post(
            "/learning/create",
            json={"resume_id": resume_id}
        )

        assert response.status_code == 502
        assert response.json()["detail"] == "Failed to generate learning plan"

    finally:
        app.dependency_overrides.clear()


def test_create_learning_plan_empty_result(monkeypatch):
    resume_id = str(ObjectId())

    mock_resume_collection = MagicMock()
    mock_resume_collection.find_one.return_value = {
        "resume_id": resume_id,
        "user_id": fake_user["_id"],
        "analysis": {
            "skills": ["Python"],
            "skill_gaps": ["Docker"]
        }
    }

    monkeypatch.setattr(
        learning,
        "resume_analyses_collection",
        mock_resume_collection
    )

    monkeypatch.setattr(
        learning,
        "generate_learning_plan",
        lambda skills, gaps, goal: {"learning_plan": []}
    )

    authenticate_user()

    try:
        response = client.post(
            "/learning/create",
            json={"resume_id": resume_id}
        )

        assert response.status_code == 502
        assert response.json()["detail"] == "Failed to generate learning plan"

    finally:
        app.dependency_overrides.clear()


def test_get_learning_plan_success(monkeypatch):
    learning_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find.return_value.sort.return_value = [
        {
            "_id": learning_id,
            "user_id": fake_user["_id"],
            "learning_plan": [
                {"topic": "Docker", "completed": False}
            ]
        }
    ]

    monkeypatch.setattr(
        learning,
        "learning_paths_collection",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.get("/learning/")

        assert response.status_code == 200
        assert response.json()["total_plans"] == 1
        assert response.json()["plans"][0]["_id"] == str(learning_id)

    finally:
        app.dependency_overrides.clear()


def test_get_learning_plan_empty(monkeypatch):
    mock_collection = MagicMock()
    mock_collection.find.return_value.sort.return_value = []

    monkeypatch.setattr(
        learning,
        "learning_paths_collection",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.get("/learning/")

        assert response.status_code == 200
        assert response.json()["total_plans"] == 0
        assert response.json()["plans"] == []

    finally:
        app.dependency_overrides.clear()


def test_complete_learning_topic_success(monkeypatch):
    learning_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": learning_id,
        "user_id": fake_user["_id"],
        "learning_plan": [
            {"topic": "Docker", "completed": False},
            {"topic": "AWS", "completed": False}
        ]
    }

    monkeypatch.setattr(
        learning,
        "learning_paths_collection",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.patch(
            f"/learning/{learning_id}/complete/0"
        )

        assert response.status_code == 200
        assert response.json()["message"] == "Learning topic completed successfully"

        mock_collection.update_one.assert_called_once_with(
            {
                "_id": learning_id,
                "user_id": fake_user["_id"]
            },
            {
                "$set": {
                    "learning_plan.0.completed": True
                }
            }
        )

    finally:
        app.dependency_overrides.clear()


def test_complete_learning_topic_invalid_id():
    authenticate_user()

    try:
        response = client.patch(
            "/learning/invalid-id/complete/0"
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid learning ID"

    finally:
        app.dependency_overrides.clear()


def test_complete_learning_topic_not_found(monkeypatch):
    learning_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = None

    monkeypatch.setattr(
        learning,
        "learning_paths_collection",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.patch(
            f"/learning/{learning_id}/complete/0"
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Learning plan not found"

    finally:
        app.dependency_overrides.clear()


def test_complete_learning_topic_invalid_index(monkeypatch):
    learning_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": learning_id,
        "user_id": fake_user["_id"],
        "learning_plan": [
            {"topic": "Docker", "completed": False}
        ]
    }

    monkeypatch.setattr(
        learning,
        "learning_paths_collection",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.patch(
            f"/learning/{learning_id}/complete/5"
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid topic index"

        mock_collection.update_one.assert_not_called()

    finally:
        app.dependency_overrides.clear()


def test_complete_learning_topic_negative_index(monkeypatch):
    learning_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": learning_id,
        "user_id": fake_user["_id"],
        "learning_plan": [
            {"topic": "Docker", "completed": False}
        ]
    }

    monkeypatch.setattr(
        learning,
        "learning_paths_collection",
        mock_collection
    )

    authenticate_user()

    try:
        response = client.patch(
            f"/learning/{learning_id}/complete/-1"
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid topic index"

        mock_collection.update_one.assert_not_called()

    finally:
        app.dependency_overrides.clear()
