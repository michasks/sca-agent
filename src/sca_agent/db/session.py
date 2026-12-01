from collections.abc import Generator
from contextlib import contextmanager

from sqlalchemy.orm import Session, sessionmaker
from collections.abc import Iterator
from .engine import engine

SessionFactory = sessionmaker(engine, autoflush=True, expire_on_commit=True)


def _obtain_db_session() -> Iterator[Session]:
    try:
        db_session: Session = SessionFactory()
        yield db_session
        db_session.commit()
    except Exception:
        db_session.rollback()
        raise
    finally:
        db_session.close()

def obtain_db_session() -> Iterator[Session]:
    yield from _obtain_db_session()

@contextmanager
def obtain_db_session_context() -> Iterator[Session]:
    yield from _obtain_db_session()