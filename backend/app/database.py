from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL) if DATABASE_URL else None
SessionLocal = (
    sessionmaker(autocommit=False, autoflush=False, bind=engine)
    if engine
    else None
)
Base = declarative_base()


def is_database_configured():
    return SessionLocal is not None


def get_db():
    if SessionLocal is None:
        raise RuntimeError("DATABASE_URL no esta configurada")

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
