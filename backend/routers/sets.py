from typing import List

from fastapi import APIRouter, HTTPException, status

from db.schemata import SetSchema
from db.storage.set_storage import SetStorage

router = APIRouter(prefix="/sets", tags=["sets"])


@router.post("/", response_model=SetSchema, status_code=status.HTTP_201_CREATED)
def create_set(set: SetSchema):
    set_storage = SetStorage()
    set = set_storage.create(set)
    return set


@router.get("/", response_model=List[SetSchema])
def get_sets():
    set_storage = SetStorage()
    sets = set_storage.get_all()
    return sets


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
    sets = set_storage.get_by_exercise_id(exercise_id)
    return sets


@router.delete("/{set_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_set(set_id: int):
    set_storage = SetStorage()
    set = set_storage.get(set_id)

    if not set:
        raise HTTPException(status_code=404, detail="Set not found")

    set_storage.delete(set_id)
