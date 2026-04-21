from typing import List

from fastapi import APIRouter, HTTPException, status

from db.schemata import UserSchema
from db.storage.user_storage import UserStorage

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
def create_user(user: UserSchema) -> UserSchema:
    user_storage = UserStorage()
    user = user_storage.create(user)
    return user


@router.get("/", response_model=List[UserSchema])
def get_all_users() -> List[UserSchema]:
    user_storage = UserStorage()
    users = user_storage.get_all()
    return users


@router.get("/{user_id}", response_model=UserSchema)
def get_user(user_id: int) -> UserSchema | None:
    user_storage = UserStorage()
    user = user_storage.get(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
        )

    return user


@router.put("/{user_id}", response_model=UserSchema)
def update_user(user_id: int, user: UserSchema) -> UserSchema | None:
    user_storage = UserStorage()

    db_user = user_storage.update(user_id, user)

    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
        )

    return db_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int) -> None:
    user_storage = UserStorage()
    deleted = user_storage.delete(user_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
        )
