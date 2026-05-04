from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Read DATABASE_URL from environment. If not provided, fall back to SQLite for
# local development. The user may set a Postgres URL in `.env`.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")

# Use SQLAlchemy 2.0 style Engine
engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

