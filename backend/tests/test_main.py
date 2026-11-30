
from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import MagicMock
from app.main import user_collections
import app.main as main
from app.config.security import hash_password, verify_pass
import app.config.security as security
import app.routers.verify as verify
from bson import ObjectId







client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Api working fine"}



def test_register_student_success(monkeypatch):
    mock_collection = MagicMock() #create fake mongo db collection

    mock_collection.find_one.return_value = None # Pretend the email does not already exist


    mock_collection.insert_one.return_value = MagicMock(
        inserted_id="fake-student-id"
    )

     # Replace the real collection with our fake collection
    monkeypatch.setattr(main, "user_collections", mock_collection)

    student_data = {
        "name": "Rahul",
        "email": "rahul@example.com",
        "password": "student123"
    }


    response = client.post("/auth/register", json=student_data)

    assert response.status_code == 200
    assert response.json()["message"] == "Student registered Sucessfully"
    assert response.json()["id"] == "fake-student-id"

    # Verify that MongoDB insert was called
    mock_collection.insert_one.assert_called_once()




def test_register_duplicate_student(monkeypatch):
    mock_collection = MagicMock()

    
    mock_collection.find_one.return_value = {
        "email": "rahul@example.com"  # Pretend the email does  already exist

    }

    monkeypatch.setattr(main, "user_collections", mock_collection)

    student_data = {
        "name": "Rahul",
        "email": "rahul@example.com",
        "password": "student123"
    }

    response = client.post("/auth/register", json=student_data)

    assert response.status_code == 401
    assert response.json()["detail"] == "Student aleraday exits"

    
    mock_collection.insert_one.assert_not_called()



def test_register_student_password_is_hashed(monkeypatch):
    mock_collection  = MagicMock()
    mock_collection.find_one.return_value = None
    mock_collection.insert_one.return_value = MagicMock(
        inserted_id="fake-student-id"
    )

    monkeypatch.setattr(main,"user_collections",mock_collection)

    student_data = {
        "name": "Rahul",
        "email": "rahul@example.com",
        "password": "student123"
    }

    response = client.post("/auth/register", json=student_data)

    saved_student = mock_collection.insert_one.call_args[0][0]    # Get the data passed to MongoDB

    assert response.status_code == 200
    assert saved_student["password"] != "student123"
    assert verify_pass("student123", saved_student["password"]) is True




def test_login_success(monkeypatch):
    mock_collection = MagicMock()

    hashed_password = hash_password("student123")

    mock_collection.find_one.return_value = {
        "_id": "fake-student-id",
        "email": "rahul@example.com",
        "password": hashed_password
    }

    monkeypatch.setattr(main, "user_collections", mock_collection)
    monkeypatch.setattr(security, "JWT_SECRET_KEY", "test-secret-key")
    monkeypatch.setattr(security, "JWT_ALGORITHM", "HS256")

    student_data = {
        "email": "rahul@example.com",
        "password": "student123"
    }

    response = client.post("/auth/login", json=student_data)

    assert response.status_code == 200
    assert response.json()["message"] == "Login successful"
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"] is not None
    assert "access_token" in response.cookies


def test_login_email_not_found(monkeypatch):
    mock_collection = MagicMock()
    mock_collection.find_one.return_value = None

    monkeypatch.setattr(main, "user_collections", mock_collection)

    student_data = {
        "email": "unknown@example.com",
        "password": "student123"
    }

    response = client.post("/auth/login", json=student_data)

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_wrong_password(monkeypatch):
    mock_collection = MagicMock()

    hashed_password = hash_password("student123")

    mock_collection.find_one.return_value = {
        "_id": "fake-student-id",
        "email": "rahul@example.com",
        "password": hashed_password
    }

    monkeypatch.setattr(main, "user_collections", mock_collection)

    student_data = {
        "email": "rahul@example.com",
        "password": "wrongpassword"
    }

    response = client.post("/auth/login", json=student_data)

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid password"




def test_login_creates_valid_jwt(monkeypatch):
    mock_collection = MagicMock()

    hashed_password = hash_password("student123")

    mock_collection.find_one.return_value = {
        "_id": "fake-student-id",
        "email": "rahul@example.com",
        "password": hashed_password
    }

    monkeypatch.setattr(main, "user_collections", mock_collection)
    monkeypatch.setattr(security, "JWT_SECRET_KEY", "test-secret-key")
    monkeypatch.setattr(security, "JWT_ALGORITHM", "HS256")

    student_data = {
        "email": "rahul@example.com",
        "password": "student123"
    }

    response = client.post("/auth/login", json=student_data)

    token = response.json()["access_token"]

    decoded_user_id = security.verify_acess_token(token)

    assert decoded_user_id == "fake-student-id"

def test_auth_me_success(monkeypatch):
    user_id = "507f1f77bcf86cd799439011"

    monkeypatch.setattr(security, "JWT_SECRET_KEY", "test-secret-key")
    monkeypatch.setattr(security, "JWT_ALGORITHM", "HS256")

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = {
        "_id": ObjectId(user_id),
        "name": "Rahul",
        "email": "rahul@example.com"
    }

    monkeypatch.setattr(verify, "user_collections", mock_collection)

    token = security.create_acess_token(user_id)

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["user"]["name"] == "Rahul"
    assert response.json()["user"]["_id"] == user_id


def test_auth_me_without_token():
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_auth_me_invalid_token(monkeypatch):
    monkeypatch.setattr(security, "JWT_SECRET_KEY", "test-secret-key")
    monkeypatch.setattr(security, "JWT_ALGORITHM", "HS256")

    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


def test_auth_me_invalid_user_id(monkeypatch):
    monkeypatch.setattr(security, "JWT_SECRET_KEY", "test-secret-key")
    monkeypatch.setattr(security, "JWT_ALGORITHM", "HS256")

    token = security.create_acess_token("invalid-user-id")

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "User id is not valid"


def test_auth_me_user_not_found(monkeypatch):
    user_id = "507f1f77bcf86cd799439011"

    monkeypatch.setattr(security, "JWT_SECRET_KEY", "test-secret-key")
    monkeypatch.setattr(security, "JWT_ALGORITHM", "HS256")

    mock_collection = MagicMock()
    mock_collection.find_one.return_value = None

    monkeypatch.setattr(verify, "user_collections", mock_collection)

    token = security.create_acess_token(user_id)

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "User not found"




def test_register_invalid_email():
    student_data = {
        "name": "Rahul",
        "email": "invalid-email",
        "password": "student123"
    }

    response = client.post("/auth/register", json=student_data)

    assert response.status_code == 422


def test_register_short_password():
    student_data = {
        "name": "Rahul",
        "email": "rahul@example.com",
        "password": "123"
    }

    response = client.post("/auth/register", json=student_data)

    assert response.status_code == 422


def test_register_missing_name():
    student_data = {
        "email": "rahul@example.com",
        "password": "student123"
    }

    response = client.post("/auth/register", json=student_data)

    assert response.status_code == 422


def test_register_missing_email():
    student_data = {
        "name": "Rahul",
        "password": "student123"
    }

    response = client.post("/auth/register", json=student_data)

    assert response.status_code == 422


def test_register_missing_password():
    student_data = {
        "name": "Rahul",
        "email": "rahul@example.com"
    }

    response = client.post("/auth/register", json=student_data)

    assert response.status_code == 422
