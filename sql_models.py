# sql_models.py
from sqlmodel import Field, SQLModel, Relationship
from typing import Optional, List

class Post(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    content: str
    author: str = Field(index=True)
    category: str = Field(index=True)
    published: bool = Field(default=True)

    # You could add relationships here later if you had a User model, for example.
    # For now, keep it simple.

