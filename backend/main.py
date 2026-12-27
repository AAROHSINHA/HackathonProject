
from fastapi import FastAPI
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI()

engine = create_engine(DATABASE_URL)


@app.on_event("startup")
def check_database():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        print("✅ PostgreSQL Database Connected Successfully!")
    except Exception as e:
        print("❌ PostgreSQL Database Connection Failed!")
        print(f"Error: {e}")


@app.get("/")
def home():
    return {"message": "Backend is running!"}
