from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.config import DATABASE_URL

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set. Add it to backend/.env")

engine = create_engine(DATABASE_URL)


def get_session():
    with Session(engine) as session:
        yield session
