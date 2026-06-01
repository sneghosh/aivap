from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from aivap.config import database_url


class Base(DeclarativeBase):
    pass


engine = create_engine(database_url(), future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def init_db() -> None:
    from aivap import models  # noqa: F401

    Base.metadata.create_all(bind=engine)


def session_scope():
    return SessionLocal()


def get_session():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
