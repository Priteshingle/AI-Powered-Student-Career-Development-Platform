from fastapi import APIRouter,Depends,HTTPException
from app.routers.verify import get_current_user
from app.schemas.schema import UpdateProfile
from app.database.connection import user_collections
from bson import ObjectId


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/me")
def get_user_profile(current_user = Depends(get_current_user)):
     return {
        "message": "Profile retrieved successfully",
        "user": current_user
    }



@router.put("/me")
def update_user_data(
     data:UpdateProfile,current_user = Depends(get_current_user)):


     update_data = data.model_dump(exclude_unset=True)


     if not update_data:
          raise HTTPException(
               status_code=400,
               detail='No files provided'

          )
     user_collections.update_one({"_id":ObjectId(current_user["_id"])},
                                 {"$set":update_data})


     updated_user = user_collections.find_one(
        {"_id": ObjectId(current_user["_id"])},
        {"password": 0}
    )

     updated_user["_id"] = str(updated_user["_id"])

     return {
        "message": "Profile updated successfully",
        "user": updated_user
    }

