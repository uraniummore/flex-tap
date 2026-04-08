from datetime import datetime
from typing import List

from fastapi import APIRouter, HTTPException, status

from db.schemata import WorkoutSchema
from db.storage.workout_storage import WorkoutStorage

router = APIRouter(prefix="/workouts", tags=["workouts"])


@router.get("/", response_model=List[WorkoutSchema])
def get_workouts():
    workout_storage = WorkoutStorage()
    workouts = workout_storage.get_all()
    return workouts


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
    workout = workout_storage.create(workout)
    return workout


@router.put("/{workout_id}", response_model=WorkoutSchema)
def update_workout(workout_id: int, workout: WorkoutSchema):
    workout_storage = WorkoutStorage()
    db_workout = workout_storage.get(workout_id)

    if not db_workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    db_workout.date = workout.date or datetime.now()
    db_workout.note = workout.note

    workout = workout_storage.update(db_workout)
    return workout


@router.delete("/{workout_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workout(workout_id: int):
    workout_storage = WorkoutStorage()
    workout = workout_storage.get(workout_id)

    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")

    workout_storage.delete(workout_id)
