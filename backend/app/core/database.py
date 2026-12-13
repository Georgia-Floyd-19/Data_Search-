from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

engine = create_engine(
    f"postgresql+psycopg2://{settings.INTERNAL_DB_USER}:{settings.INTERNAL_DB_PASSWORD}"
    f"@{settings.INTERNAL_DB_HOST}:{settings.INTERNAL_DB_PORT}/{settings.INTERNAL_DB_NAME}",
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()