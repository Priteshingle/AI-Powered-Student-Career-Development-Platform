from argon2 import PasswordHasher
from jose import jwt,JWTError
import os
from argon2.exceptions import VerifyMismatchError


ph = PasswordHasher()


JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM")



def hash_password(password:str)->str:
    return ph.hash(password)


def verify_pass(password: str, hashed_password: str):
    try:
        return ph.verify(hashed_password, password)

    except VerifyMismatchError:
        return False


def create_acess_token(user_id:str)->str:
    payload = {
        "sub":user_id
    }

    token = jwt.encode(
        payload,
        key=JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM)

    return token




def verify_acess_token(token:str)->str:
    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM]
        )

        user_id = payload.get("sub")

        if user_id is None:
            raise ValueError("Token not have user id")

        return user_id

    except JWTError:
        raise ValueError("Invalid Token")