
from fastapi import HTTPException, Depends
from app.database.connection import user_collections
from bson import ObjectId
from app.config.security import verify_acess_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# Authentication Dependency

security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    token = credentials.credentials

    try:
        user_id = verify_acess_token(token)

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    if not ObjectId.is_valid(user_id):
        raise HTTPException(
            status_code=401,
            detail="User id is not valid"
        )

    users = user_collections.find_one(
        {"_id": ObjectId(user_id)},
        {"password": 0}
    )

    print(users)

    if users is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    users["_id"] = str(users["_id"])

    return users




