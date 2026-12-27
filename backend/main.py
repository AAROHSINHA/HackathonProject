
from fastapi import FastAPI

app = FastAPI(title="Hackathon API")


@app.get("/")
def home():
    return {"message": "Hello from FastAPI!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
