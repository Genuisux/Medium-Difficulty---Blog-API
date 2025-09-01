# database.py
from sqlmodel import create_engine, Session, SQLModel
from typing import Generator

# SQLite database URL for simplicity
DATABASE_URL = "sqlite:///./blog.db"

# Create the engine
# connect_args={"check_same_thread": False} is needed for SQLite
# because SQLModel/SQLAlchemy expects to run in a single thread by default,
# but FastAPI runs in multiple threads.
engine = create_engine(DATABASE_URL, echo=True, connect_args={"check_same_thread": False})

def create_db_and_tables():
    """Creates all database tables defined by SQLModel metadata."""
    SQLModel.metadata.create_all(engine)

def get_db() -> Generator[Session, None, None]:
    """
    Dependency to get a database session.
    Yields a session that is automatically closed after the request.
    """
    with Session(engine) as session:
        yield session

