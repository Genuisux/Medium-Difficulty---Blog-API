# main.py
from fastapi import FastAPI
from router import posts
from database import create_db_and_tables # Import the function

app = FastAPI(
    title="Simple Blog API",
    description="A beginner-friendly API for managing blog posts.",
    version="0.1.0"
)

# Include the posts router
app.include_router(posts.router)

@app.on_event("startup")
def on_startup():
    """Event handler to create database tables on application startup."""
    create_db_and_tables()

@app.get("/")
async def read_root():
    return {"message": "Welcome to the Simple Blog API!"}

