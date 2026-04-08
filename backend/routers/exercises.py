from typing import List

from fastapi import APIRouter, HTTPException, status

from db.schemata import ExerciseSchema
from db.storage.exercise_storage import ExerciseStorage

router = APIRouter(prefix="/exercises", tags=["exercises"])


@router.post("/", response_model=ExerciseSchema, status_code=status.HTTP_201_CREATED)
def create_exercise(exercise: ExerciseSchema):
    exercise_storage = ExerciseStorage()
    exercise = exercise_storage.create(exercise)
    return exercise


@router.get("/", response_model=List[ExerciseSchema])
def get_exercises():
    exercise_storage = ExerciseStorage()
    exercises = exercise_storage.get_all()
    return exercises


@router.get("/{exercise_id}", response_model=ExerciseSchema)
def get_exercise(exercise_id: int):
    exercise_storage = ExerciseStorage()
    exercise = exercise_storage.get(exercise_id)

    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")

    return exercise


@router.get("/workout/{workout_id}", response_model=List[ExerciseSchema])
def get_exercises_by_workout_id(workout_id: int):
    exercise_storage = ExerciseStorage()
    exercises = exercise_storage.get_by_workout_id(workout_id)
    return exercises


@router.delete("/{exercise_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_exercise(exercise_id: int):
    exercise_storage = ExerciseStorage()
    exercise = exercise_storage.get(exercise_id)

    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")

    exercise_storage.delete(exercise_id)


@router.put("/{exercise_id}", response_model=ExerciseSchema)
def update_exercise(exercise_id: int, exercise: ExerciseSchema):
    exercise_storage = ExerciseStorage()
    db_exercise = exercise_storage.get(exercise_id)

    if not db_exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")

    db_exercise.name = exercise.name
    db_exercise = exercise_storage.update(db_exercise)
    return db_exercise
