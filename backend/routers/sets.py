from typing import List

from fastapi import APIRouter, HTTPException, status

from db.schemata import SetSchema
from db.storage.set_storage import SetStorage

router = APIRouter(prefix="/sets", tags=["sets"])


@router.post("/", response_model=SetSchema, status_code=status.HTTP_201_CREATED)
def create_set(set: SetSchema):
    set_storage = SetStorage()
    return set_storage.create(set)


@router.get("/", response_model=List[SetSchema])
def get_sets():
    set_storage = SetStorage()
    return set_storage.get_all()


@router.get("/{set_id}", response_model=SetSchema)
def get_set(set_id: int):
    set_storage = SetStorage()
    set = set_storage.get(set_id)

    if not set:
        raise HTTPException(status_code=404, detail="Set not found")

    return set


@router.get("/exercise/{exercise_id}", response_model=List[SetSchema])
def get_sets_by_exercise_id(exercise_id: int):
    set_storage = SetStorage()
    return set_storage.get_by_exercise_id(exercise_id)


@router.put("/{set_id}", response_model=SetSchema)
def update_set(set_id: int, set: SetSchema):
    set_storage = SetStorage()
    updated = set_storage.update(set_id, set)

    if updated is None:
        raise HTTPException(status_code=404, detail="Set not found")

    return updated


@router.delete("/{set_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_set(set_id: int):
    set_storage = SetStorage()
    deleted = set_storage.delete(set_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Set not found")
