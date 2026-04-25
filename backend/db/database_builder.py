from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.session import Session

from db.models import Base
from settings import settings


class DatabaseBuilder:
    def __init__(self, engine: str = None) -> None:
        self.engine = create_engine(
            engine or settings.database_engine
        )

    def create_all(self) -> None:
        Base.metadata.create_all(self.engine)

    def dispose(self) -> None:
        self.engine.dispose()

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
