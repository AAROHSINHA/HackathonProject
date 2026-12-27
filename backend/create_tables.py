"""Creates any missing tables. Existing tables and their data are left alone."""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine

from models import Base


def main():
    load_dotenv()
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise SystemExit("DATABASE_URL is not set. Add it to backend/.env")

    Base.metadata.create_all(create_engine(database_url))
    print(f"Tables ready: {', '.join(sorted(Base.metadata.tables))}")


if __name__ == "__main__":
    main()
