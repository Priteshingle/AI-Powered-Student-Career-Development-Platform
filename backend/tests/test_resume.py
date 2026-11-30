
from fastapi.testclient import TestClient
from app.main import app
from app.routers.users import get_current_user
from unittest.mock import MagicMock
import app.routers.resume as resume
from bson import ObjectId


client = TestClient(app)

fake_user = {
    "_id": "fake-user-id",
    "name": "Rahul"
}


def authenticate_user():
    app.dependency_overrides[get_current_user] = lambda: fake_user


def test_upload_resume_success(monkeypatch, tmp_path):
    mock_collection = MagicMock()
    mock_collection.insert_one.return_value = MagicMock(
        inserted_id=ObjectId()
    )

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    monkeypatch.setattr(resume, "UPLOAD_RESUME", tmp_path)

    authenticate_user()

    try:
        response = client.post(
            "/resume/uploads",
            files={
                "file": (
                    "resume.pdf",
                    b"%PDF-1.4 fake pdf content",
                    "application/pdf"
                )
            }
        )

        assert response.status_code == 200
        assert response.json()["message"] == "Resume uploaded successfully"
        assert response.json()["filename"] == "resume.pdf"
        mock_collection.insert_one.assert_called_once()
    finally:
        app.dependency_overrides.clear()


def test_upload_resume_invalid_file_type():
    authenticate_user()

    try:
        response = client.post(
            "/resume/uploads",
            files={
                "file": (
                    "resume.txt",
                    b"Some text",
                    "text/plain"
                )
            }
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Only PDF files are allowed"
    finally:
        app.dependency_overrides.clear()


def test_upload_resume_file_too_large():
    authenticate_user()

    try:
        response = client.post(
            "/resume/uploads",
            files={
                "file": (
                    "resume.pdf",
                    b"%PDF-" + b"A" * (5 * 1024 * 1024 + 1),
                    "application/pdf"
                )
            }
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "File size must be below 5 MB"
    finally:
        app.dependency_overrides.clear()


def test_upload_resume_invalid_pdf_content():
    authenticate_user()

    try:
        response = client.post(
            "/resume/uploads",
            files={
                "file": (
                    "resume.pdf",
                    b"This is not a PDF",
                    "application/pdf"
                )
            }
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid PDF file"
    finally:
        app.dependency_overrides.clear()


def test_get_all_resume(monkeypatch):
    resume_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find.return_value = [
        {
            "_id": resume_id,
            "filename": "resume.pdf",
            "user_id": fake_user["_id"]
        }
    ]

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    authenticate_user()

    try:
        response = client.get("/resume/")

        assert response.status_code == 200
        assert response.json()["total_resumes"] == 1
        assert response.json()["resumes"][0]["_id"] == str(resume_id)

        mock_collection.find.assert_called_once_with({
            "user_id": fake_user["_id"]
        })
    finally:
        app.dependency_overrides.clear()


def test_get_resume_success(monkeypatch):
    resume_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": resume_id,
        "filename": "resume.pdf",
        "user_id": fake_user["_id"]
    }

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    authenticate_user()

    try:
        response = client.get(f"/resume/{resume_id}")

        assert response.status_code == 200
        assert response.json()["resume"]["_id"] == str(resume_id)
    finally:
        app.dependency_overrides.clear()


def test_get_resume_invalid_id():
    authenticate_user()

    try:
        response = client.get("/resume/invalid-id")

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid resume ID"
    finally:
        app.dependency_overrides.clear()


def test_get_resume_not_found(monkeypatch):
    resume_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = None

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    authenticate_user()

    try:
        response = client.get(f"/resume/{resume_id}")

        assert response.status_code == 404
        assert response.json()["detail"] == "Resume not found"
    finally:
        app.dependency_overrides.clear()


def test_download_resume_success(monkeypatch, tmp_path):
    resume_id = ObjectId()
    filename = "stored-resume.pdf"

    file_path = tmp_path / filename
    file_path.write_bytes(b"%PDF-1.4 fake pdf content")

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": resume_id,
        "filename": "original-resume.pdf",
        "stored_filename": filename,
        "user_id": fake_user["_id"]
    }

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    monkeypatch.setattr(resume, "UPLOAD_RESUME", tmp_path)
    authenticate_user()

    try:
        response = client.get(f"/resume/{resume_id}/download")

        assert response.status_code == 200
        assert response.content == b"%PDF-1.4 fake pdf content"
        assert response.headers["content-type"] == "application/pdf"
    finally:
        app.dependency_overrides.clear()


def test_download_resume_not_found(monkeypatch):
    resume_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = None

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    authenticate_user()

    try:
        response = client.get(f"/resume/{resume_id}/download")

        assert response.status_code == 404
        assert response.json()["detail"] == "Resume not found"
    finally:
        app.dependency_overrides.clear()


def test_download_resume_file_missing(monkeypatch, tmp_path):
    resume_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": resume_id,
        "filename": "resume.pdf",
        "stored_filename": "missing.pdf",
        "user_id": fake_user["_id"]
    }

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    monkeypatch.setattr(resume, "UPLOAD_RESUME", tmp_path)
    authenticate_user()

    try:
        response = client.get(f"/resume/{resume_id}/download")

        assert response.status_code == 404
        assert response.json()["detail"] == "Resume file not found"
    finally:
        app.dependency_overrides.clear()


def test_delete_resume_success(monkeypatch, tmp_path):
    resume_id = ObjectId()
    filename = "stored-resume.pdf"

    file_path = tmp_path / filename
    file_path.write_bytes(b"%PDF-1.4 fake pdf content")

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": resume_id,
        "stored_filename": filename,
        "user_id": fake_user["_id"]
    }

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    monkeypatch.setattr(resume, "UPLOAD_RESUME", tmp_path)
    authenticate_user()

    try:
        response = client.delete(f"/resume/{resume_id}")

        assert response.status_code == 200
        assert response.json()["message"] == "Resume deleted successfully"
        assert not file_path.exists()
        mock_collection.delete_one.assert_called_once()
    finally:
        app.dependency_overrides.clear()


def test_delete_resume_invalid_id():
    authenticate_user()

    try:
        response = client.delete("/resume/invalid-id")

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid resume ID"
    finally:
        app.dependency_overrides.clear()


def test_delete_resume_not_found(monkeypatch):
    resume_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = None

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    authenticate_user()

    try:
        response = client.delete(f"/resume/{resume_id}")

        assert response.status_code == 404
        assert response.json()["detail"] == "Resume not found"
    finally:
        app.dependency_overrides.clear()


def test_analyze_resume_success(monkeypatch, tmp_path):
    resume_id = ObjectId()
    filename = "stored-resume.pdf"

    file_path = tmp_path / filename
    file_path.write_bytes(b"%PDF-1.4 fake pdf content")

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": resume_id,
        "stored_filename": filename,
        "user_id": fake_user["_id"]
    }

    mock_analysis_collection = MagicMock()
    mock_analysis_collection.insert_one.return_value = MagicMock(
        inserted_id=ObjectId()
    )

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    monkeypatch.setattr(
        resume,
        "resume_analyses_collection",
        mock_analysis_collection
    )
    monkeypatch.setattr(resume, "UPLOAD_RESUME", tmp_path)
    monkeypatch.setattr(
        resume,
        "extract_resume_text",
        lambda path: "Python FastAPI MongoDB"
    )
    monkeypatch.setattr(
        resume,
        "analyze_resume",
        lambda text: {"score": 85, "skills": ["Python", "FastAPI"]}
    )

    authenticate_user()

    try:
        response = client.post(f"/resume/{resume_id}/analyze")

        assert response.status_code == 200
        assert response.json()["msg"] == "Resume analyzed successfully"
        assert response.json()["analysis"]["score"] == 85
        mock_analysis_collection.insert_one.assert_called_once()
    finally:
        app.dependency_overrides.clear()


def test_analyze_resume_invalid_id():
    authenticate_user()

    try:
        response = client.post("/resume/invalid-id/analyze")

        assert response.status_code == 400
        assert response.json()["detail"] == "Invalid resume ID"
    finally:
        app.dependency_overrides.clear()


def test_analyze_resume_not_found(monkeypatch):
    resume_id = ObjectId()

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = None

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    authenticate_user()

    try:
        response = client.post(f"/resume/{resume_id}/analyze")

        assert response.status_code == 404
        assert response.json()["detail"] == "Resume not found"
    finally:
        app.dependency_overrides.clear()


def test_analyze_resume_text_not_extracted(monkeypatch, tmp_path):
    resume_id = ObjectId()
    filename = "stored-resume.pdf"

    (tmp_path / filename).write_bytes(b"%PDF-1.4 fake pdf content")

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": resume_id,
        "stored_filename": filename,
        "user_id": fake_user["_id"]
    }

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    monkeypatch.setattr(resume, "UPLOAD_RESUME", tmp_path)
    monkeypatch.setattr(resume, "extract_resume_text", lambda path: "")

    authenticate_user()

    try:
        response = client.post(f"/resume/{resume_id}/analyze")

        assert response.status_code == 400
        assert response.json()["detail"] == "Could not extract text from resume"
    finally:
        app.dependency_overrides.clear()


def test_analyze_resume_ai_failure(monkeypatch, tmp_path):
    resume_id = ObjectId()
    filename = "stored-resume.pdf"

    (tmp_path / filename).write_bytes(b"%PDF-1.4 fake pdf content")

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": resume_id,
        "stored_filename": filename,
        "user_id": fake_user["_id"]
    }

    monkeypatch.setattr(resume, "resume_collection", mock_collection)
    monkeypatch.setattr(resume, "UPLOAD_RESUME", tmp_path)
    monkeypatch.setattr(
        resume,
        "extract_resume_text",
        lambda path: "Python FastAPI"
    )

    def raise_ai_error(text):
        raise Exception("AI service unavailable")

    monkeypatch.setattr(resume, "analyze_resume", raise_ai_error)

    authenticate_user()

    try:
        response = client.post(f"/resume/{resume_id}/analyze")

        assert response.status_code == 502
        assert "AI resume analysis failed" in response.json()["detail"]
    finally:
        app.dependency_overrides.clear()
