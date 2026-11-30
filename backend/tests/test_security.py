from app.config.security import hash_password,verify_pass
import app.config.security as security
from jose import jwt

def test_hash_password():
    password = "student123"
    hash_pass = hash_password(password)

    assert hash_pass!=password
    assert isinstance(hash_pass,str)



def test_correct_password():

    pass_1 = "student123"

    hass_pass_1 = hash_password(pass_1)

    result = verify_pass(pass_1,hass_pass_1)

    assert result is True




def test_verify_wrong_password():
    password = "student123"

    hashed_password = hash_password(password)

    result = verify_pass("wrongpassword", hashed_password)

    assert result is False








def test_create_and_verify_access_token(monkeypatch):
    monkeypatch.setattr(security, "JWT_SECRET_KEY", "test-secret-key") #Monkeypatch is a Pytest feature that allows us to temporarily change or replace variables, functions, or objects during testing without permanently changing the original code.
    monkeypatch.setattr(security, "JWT_ALGORITHM", "HS256")

    user_id = "student123"

    token = security.create_acess_token(user_id)
    result = security.verify_acess_token(token)

    assert isinstance(token, str)
    assert result == user_id


def test_verify_invalid_token(monkeypatch):
    monkeypatch.setattr(security, "JWT_SECRET_KEY", "test-secret-key") #Monkeypatch is a Pytest feature that allows us to temporarily change or replace variables, functions, or objects during testing without permanently changing the original code.
    monkeypatch.setattr(security, "JWT_ALGORITHM", "HS256")

    try:
        security.verify_acess_token("invalid-token")
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "Invalid Token"



def test_token_without_user_id(monkeypatch):
    monkeypatch.setattr(security, "JWT_SECRET_KEY", "test-secret-key")
    monkeypatch.setattr(security, "JWT_ALGORITHM", "HS256")

    token = jwt.encode(
        {"role": "student"},
        "test-secret-key",
        algorithm="HS256"
    )

    try:
        security.verify_acess_token(token)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "Token not have user id"
