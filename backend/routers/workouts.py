from typing import List

from fastapi import APIRouter, HTTPException, status

from db.schemata import WorkoutSchema
from db.storage.workout_storage import WorkoutStorage

router = APIRouter(prefix="/workouts", tags=["workouts"])


@router.get("/", response_model=List[WorkoutSchema])
def get_workouts():
    workout_storage = WorkoutStorage()
    return workout_storage.get_all()


@router.get("/{workout_id}", response_model=WorkoutSchema)
def get_workout(workout_id: int):
    workout_storage = WorkoutStorage()
    workout = workout_storage.get(workout_id)

    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    return workout


@router.post("/", response_model=WorkoutSchema, status_code=status.HTTP_201_CREATED)
def create_workout(workout: WorkoutSchema):
    workout_storage = WorkoutStorage()
    return workout_storage.create(workout)


@router.put("/{workout_id}", response_model=WorkoutSchema)
def update_workout(workout_id: int, workout: WorkoutSchema):
    workout_storage = WorkoutStorage()
    updated = workout_storage.update(workout_id, workout)

    if updated is None:
        raise HTTPException(status_code=404, detail="Workout not found")

    return updated


@router.delete("/{workout_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workout(workout_id: int):
    workout_storage = WorkoutStorage()
    deleted = workout_storage.delete(workout_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Workout not found")
