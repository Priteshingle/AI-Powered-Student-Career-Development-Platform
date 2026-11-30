
from fastapi.testclient import TestClient
from app.main import app
from app.routers.verify import get_current_user
from unittest.mock import MagicMock
import app.routers.analytics as analytics


client = TestClient(app)

fake_user = {
    "_id": "fake-user-id",
    "name": "Rahul"
}


def authenticate_user():
    app.dependency_overrides[get_current_user] = lambda: fake_user


def test_get_dashboard_analytics_success(monkeypatch):
    mock_resume_collection = MagicMock()
    mock_resume_collection.count_documents.return_value = 5

    mock_analysis_collection = MagicMock()
    mock_analysis_collection.count_documents.return_value = 4

    mock_job_collection = MagicMock()
    mock_job_collection.count_documents.return_value = 3

    mock_interview_collection = MagicMock()
    mock_interview_collection.count_documents.side_effect = [6, 2]

    mock_answer_collection = MagicMock()
    mock_answer_collection.count_documents.return_value = 10

    mock_feedback_collection = MagicMock()
    mock_feedback_collection.find.return_value = [
        {"feedback": {"score": 8}},
        {"feedback": {"score": 6}},
        {"feedback": {"score": 10}}
    ]

    monkeypatch.setattr(analytics, "resume_collection", mock_resume_collection)
    monkeypatch.setattr(analytics, "resume_analyses_collection", mock_analysis_collection)
    monkeypatch.setattr(analytics, "job_recommendations_collection", mock_job_collection)
    monkeypatch.setattr(analytics, "interview_collections", mock_interview_collection)
    monkeypatch.setattr(analytics, "interview_answer_collections", mock_answer_collection)
    monkeypatch.setattr(analytics, "interview_feedback_collections", mock_feedback_collection)

    authenticate_user()

    try:
        response = client.get("/analytics/dashboard")

        assert response.status_code == 200

        data = response.json()

        assert data["message"] == "Analytics retrieved successfully"

        assert data["resume_statistics"]["total_uploaded"] == 5
        assert data["resume_statistics"]["total_analyzed"] == 4

        assert data["job_statistics"]["total_recommendations"] == 3

        assert data["interview_statistics"]["total_interviews"] == 6
        assert data["interview_statistics"]["completed_interviews"] == 2
        assert data["interview_statistics"]["total_answers"] == 10
        assert data["interview_statistics"]["average_score"] == 8

    finally:
        app.dependency_overrides.clear()


def test_get_dashboard_analytics_empty(monkeypatch):
    mock_resume_collection = MagicMock()
    mock_resume_collection.count_documents.return_value = 0

    mock_analysis_collection = MagicMock()
    mock_analysis_collection.count_documents.return_value = 0

    mock_job_collection = MagicMock()
    mock_job_collection.count_documents.return_value = 0

    mock_interview_collection = MagicMock()
    mock_interview_collection.count_documents.return_value = 0

    mock_answer_collection = MagicMock()
    mock_answer_collection.count_documents.return_value = 0

    mock_feedback_collection = MagicMock()
    mock_feedback_collection.find.return_value = []

    monkeypatch.setattr(analytics, "resume_collection", mock_resume_collection)
    monkeypatch.setattr(analytics, "resume_analyses_collection", mock_analysis_collection)
    monkeypatch.setattr(analytics, "job_recommendations_collection", mock_job_collection)
    monkeypatch.setattr(analytics, "interview_collections", mock_interview_collection)
    monkeypatch.setattr(analytics, "interview_answer_collections", mock_answer_collection)
    monkeypatch.setattr(analytics, "interview_feedback_collections", mock_feedback_collection)

    authenticate_user()

    try:
        response = client.get("/analytics/dashboard")

        assert response.status_code == 200

        data = response.json()

        assert data["resume_statistics"]["total_uploaded"] == 0
        assert data["resume_statistics"]["total_analyzed"] == 0
        assert data["job_statistics"]["total_recommendations"] == 0
        assert data["interview_statistics"]["total_interviews"] == 0
        assert data["interview_statistics"]["completed_interviews"] == 0
        assert data["interview_statistics"]["total_answers"] == 0
        assert data["interview_statistics"]["average_score"] == 0

    finally:
        app.dependency_overrides.clear()


def test_get_dashboard_analytics_invalid_feedback(monkeypatch):
    mock_resume_collection = MagicMock()
    mock_resume_collection.count_documents.return_value = 1

    mock_analysis_collection = MagicMock()
    mock_analysis_collection.count_documents.return_value = 1

    mock_job_collection = MagicMock()
    mock_job_collection.count_documents.return_value = 1

    mock_interview_collection = MagicMock()
    mock_interview_collection.count_documents.side_effect = [2, 1]

    mock_answer_collection = MagicMock()
    mock_answer_collection.count_documents.return_value = 3

    mock_feedback_collection = MagicMock()
    mock_feedback_collection.find.return_value = [
        {"feedback": {"score": 8}},
        {"feedback": {"score": "Good"}},
        {"feedback": {"score": None}},
        {"feedback": "Invalid feedback"},
        {"feedback": {"score": 6}}
    ]

    monkeypatch.setattr(analytics, "resume_collection", mock_resume_collection)
    monkeypatch.setattr(analytics, "resume_analyses_collection", mock_analysis_collection)
    monkeypatch.setattr(analytics, "job_recommendations_collection", mock_job_collection)
    monkeypatch.setattr(analytics, "interview_collections", mock_interview_collection)
    monkeypatch.setattr(analytics, "interview_answer_collections", mock_answer_collection)
    monkeypatch.setattr(analytics, "interview_feedback_collections", mock_feedback_collection)

    authenticate_user()

    try:
        response = client.get("/analytics/dashboard")

        assert response.status_code == 200
        assert response.json()["interview_statistics"]["average_score"] == 7

    finally:
        app.dependency_overrides.clear()


def test_get_dashboard_analytics_database_queries(monkeypatch):
    mock_resume_collection = MagicMock()
    mock_analysis_collection = MagicMock()
    mock_job_collection = MagicMock()
    mock_interview_collection = MagicMock()
    mock_answer_collection = MagicMock()
    mock_feedback_collection = MagicMock()

    mock_interview_collection.count_documents.side_effect = [5, 2]

    monkeypatch.setattr(analytics, "resume_collection", mock_resume_collection)
    monkeypatch.setattr(analytics, "resume_analyses_collection", mock_analysis_collection)
    monkeypatch.setattr(analytics, "job_recommendations_collection", mock_job_collection)
    monkeypatch.setattr(analytics, "interview_collections", mock_interview_collection)
    monkeypatch.setattr(analytics, "interview_answer_collections", mock_answer_collection)
    monkeypatch.setattr(analytics, "interview_feedback_collections", mock_feedback_collection)

    authenticate_user()

    try:
        response = client.get("/analytics/dashboard")

        assert response.status_code == 200

        expected_query = {"user_id": fake_user["_id"]}

        mock_resume_collection.count_documents.assert_called_once_with(expected_query)
        mock_analysis_collection.count_documents.assert_called_once_with(expected_query)
        mock_job_collection.count_documents.assert_called_once_with(expected_query)
        mock_answer_collection.count_documents.assert_called_once_with(expected_query)
        mock_feedback_collection.find.assert_called_once_with(expected_query)

        assert mock_interview_collection.count_documents.call_count == 2

    finally:
        app.dependency_overrides.clear()
