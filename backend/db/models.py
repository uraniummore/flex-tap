from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, Float, Boolean
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from utility.misc_tools import utc_now


class Base(DeclarativeBase):
    pass


class Workout(Base):
    __tablename__ = "workout_session"
    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now)
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_profile.id"))
    user_profile: Mapped["User"] = relationship(back_populates="workouts")
    exercises: Mapped[List["Exercise"]] = relationship(
        back_populates="workout", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"Workout(id={self.id!r}, date={self.date!r}, note={self.note!r})"


class Exercise(Base):
    __tablename__ = "exercise"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    workout_id: Mapped[int] = mapped_column(ForeignKey("workout_session.id"))
    workout: Mapped["Workout"] = relationship(back_populates="exercises")
    sets: Mapped[List["SetModel"]] = relationship(
        back_populates="exercise", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"Exercise(id={self.id!r}, name={self.name!r}, workout_id={self.workout_id!r})"


class SetModel(Base):
    __tablename__ = "set"
    id: Mapped[int] = mapped_column(primary_key=True)
    reps: Mapped[int] = mapped_column(Integer)
    weight: Mapped[float] = mapped_column(Float)
    exercise_id: Mapped[int] = mapped_column(ForeignKey("exercise.id"))
    exercise: Mapped["Exercise"] = relationship(back_populates="sets")

    def __repr__(self) -> str:
        return f"SetModel(id={self.id!r}, reps={self.reps!r}, weight={self.weight!r}, exercise_id={self.exercise_id!r})"


class User(Base):
    __tablename__ = "user_profile"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    workouts: Mapped[List["Workout"]] = relationship(
        back_populates="user_profile", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"User(id={self.id!r}, username={self.username!r}, created_at={self.created_at!r}, updated_at={self.updated_at!r})"
