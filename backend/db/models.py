from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, Float, Boolean, UniqueConstraint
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
    credentials: Mapped[List["AuthCredential"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    refresh_tokens: Mapped[List["RefreshToken"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"User(id={self.id!r}, username={self.username!r}, created_at={self.created_at!r}, updated_at={self.updated_at!r})"


class AuthCredential(Base):
    __tablename__ = "auth_credential"
    __table_args__ = (
        UniqueConstraint("provider", "subject", name="uq_provider_subject"),
        UniqueConstraint("user_id", "provider", name="uq_user_id_provider"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    provider: Mapped[str] = mapped_column(String(32))
    subject: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("user_profile.id"), index=True)
    user: Mapped["User"] = relationship(back_populates="credentials")

    def __repr__(self) -> str:
        return f"AuthCredential(id={self.id!r}, user_id={self.user_id!r}, provider={self.provider!r}, subject={self.subject!r}, created_at={self.created_at!r}, updated_at={self.updated_at!r})"


class RefreshToken(Base):
    __tablename__ = "refresh_token"
    __table_args__ = (
        UniqueConstraint("token_hash", name="uq_refresh_token_token_hash"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    token_hash: Mapped[str] = mapped_column(String(128))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    user_agent: Mapped[Optional[str]] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_profile.id"), index=True)
    user: Mapped["User"] = relationship(back_populates="refresh_tokens")

    def __repr__(self) -> str:
        return f"RefreshToken(id={self.id!r}, user_id={self.user_id!r}, token_hash={self.token_hash!r}, expires_at={self.expires_at!r}, revoked_at={self.revoked_at!r}, user_agent={self.user_agent!r}, created_at={self.created_at!r})"
