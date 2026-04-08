from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class SetSchema(BaseModel):
    id: int = None
    reps: int
    weight: float
    exercise_id: int

    class Config:
        from_attributes = True


class ExerciseSchema(BaseModel):
    id: int = None
    name: str
    workout_id: int = None
    sets: List[SetSchema] = []

    class Config:
        from_attributes = True


class WorkoutSchema(BaseModel):
    id: int = None
    date: Optional[datetime] = None
    note: Optional[str] = None
    exercises: List[ExerciseSchema] = []

    class Config:
        from_attributes = True
