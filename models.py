# models.py
from pydantic import BaseModel
from typing import Optional

# Base model for common fields
class BlogPostBase(BaseModel):
    title: str
    content: str
    author: str
    category: str
    published: bool = True

# Model for creating new posts (ID is not required from client)
class BlogPostCreate(BlogPostBase):
    pass

# Model for reading/responding with posts (ID is included)
class BlogPost(BlogPostBase):
    id: int # ID is now required as it comes from the database

    class Config:
        orm_mode = True # This tells Pydantic to read data even if it's not a dict, but an ORM model

