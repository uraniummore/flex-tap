from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.session import Session

from db.models import Base
from settings import DATABASE_ENGINE


class DatabaseBuilder:
    def __init__(self, engine: str = None) -> None:
        self.engine = create_engine(
            engine or DATABASE_ENGINE
        )

    def create_all(self) -> None:
        Base.metadata.create_all(self.engine)

    @contextmanager
    def get_session(self) -> Session:
        session = sessionmaker(bind=self.engine)()

        try:
            yield session
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
