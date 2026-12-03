from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

database_url = settings.database_url.replace(
    "postgresql://",
    "postgresql+psycopg2://",
    1
).replace(
    "postgres://",
    "postgresql+psycopg2://",
    1
)

engine = create_engine(database_url, pool_pre_ping=True)

sessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()

