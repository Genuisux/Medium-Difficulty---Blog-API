# routers/posts.py
from fastapi import APIRouter, Query, Body, Depends, HTTPException, status
from typing import List, Optional
from sqlmodel import Session, select # Import Session and select from SQLModel
from database import get_db # Import your database dependency
from models import BlogPost, BlogPostCreate # Import your Pydantic models
from sql_models import Post # Import your SQLAlchemy model

router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)

# Remove or comment out the in-memory posts_db and next_post_id
# posts_db = [...]
# next_post_id = len(posts_db) + 1

@router.get("/", response_model=List[BlogPost], summary="Get all blog posts with filters")
async def get_all_posts(
    session: Session = Depends(get_db), # Inject the database session
    author: Optional[str] = Query(None, description="Filter posts by author name"),
    category: Optional[str] = Query(None, description="Filter posts by category"),
    published: Optional[bool] = Query(None, description="Filter posts by published status"),
    limit: int = Query(10, ge=1, le=100, description="Limit the number of posts returned"),
    skip: int = Query(0, ge=0, description="Skip the first N posts")
):
    """
    Retrieves a list of all blog posts, with options to filter by author, category,
    published status, and to control pagination using `limit` and `skip`.
    """
    query = select(Post) # Start building the query
    if author:
        query = query.where(Post.author.ilike(f"%{author}%")) # Case-insensitive search
    if category:
        query = query.where(Post.category.ilike(f"%{category}%"))
    if published is not None:
        query = query.where(Post.published == published)

    # Apply pagination
    query = query.offset(skip).limit(limit)

    posts = session.exec(query).all() # Execute the query and get all results
    return posts

@router.get("/{post_id}", response_model=BlogPost, summary="Get a blog post by ID")
async def get_post_by_id(post_id: int, session: Session = Depends(get_db)):
    """
    Retrieves a single blog post using its unique integer ID.
    Raises a 404 Not Found error if the post does not exist.
    """
    post = session.get(Post, post_id) # Get a post by its primary key
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return post

# ... (create_post will be updated in the next step)
@router.post("/", response_model=BlogPost, status_code=status.HTTP_201_CREATED, summary="Create a new blog post")
async def create_post(post_create: BlogPostCreate, session: Session = Depends(get_db)):
    """
    Creates a new blog post in the database.
    """
    # Create a Post instance from BlogPostCreate Pydantic model
    db_post = Post.from_orm(post_create)
    session.add(db_post) # Add to session
    session.commit() # Commit to database
    session.refresh(db_post) # Refresh to get the auto-generated ID
    return db_post


@router.put("/{post_id}", response_model=BlogPost, summary="Update an existing blog post")
async def update_post(
    post_id: int,
    post_update: BlogPostCreate, # Using BlogPostCreate for simplicity, could be BlogPostUpdate
    session: Session = Depends(get_db)
):
    """
    Updates an existing blog post identified by its ID.
    Raises a 404 Not Found error if the post does not exist.
    """
    db_post = session.get(Post, post_id)
    if not db_post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    # Update fields from the incoming data
    for key, value in post_update.dict(exclude_unset=True).items():
        setattr(db_post, key, value)

    session.add(db_post) # Add to session (marks for update)
    session.commit() # Commit changes
    session.refresh(db_post) # Refresh to get updated data
    return db_post


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a blog post")
async def delete_post(post_id: int, session: Session = Depends(get_db)):
    """
    Deletes a blog post identified by its ID.
    Raises a 404 Not Found error if the post does not exist.
    """
    post = session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")

    session.delete(post) # Delete from session
    session.commit() # Commit changes
    return # No content for 204
