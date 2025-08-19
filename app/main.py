from typing import Optional
from fastapi import FastAPI, Response, status, HTTPException
from fastapi.params import Body
from pydantic import BaseModel
from random import randrange
import psycopg2
from psycopg2.extras import RealDictCursor
import time

# Initialize FastAPI app
app = FastAPI()

# Define the schema for a Post using Pydantic
class Post(BaseModel):
    title: str
    content: str
    published: bool = True        # Optional field with default value True

while True:
    try:
        conn = psycopg2.connect(host = 'localhost', database = 'fastapi', user = 'postgres', password = '1234', cursor_factory= RealDictCursor)
        cursor = conn.cursor()
        print("Database connection was successful!")
        break
    except Exception as error:
        print("Connecting to DB failed")
        print("Error: ", error)
        time.sleep(2)

# In-memory storage for posts (simulating a database)
my_posts = [
    {"title": "title of post 1", "content": "this is content", "id": 1},
    {"title": "fav food", "content": "burgers", "id": 2}
]

# Helper function to find a post by ID
def find_post(id):
    for p in my_posts:
        if p['id'] == id:
            return p

# Helper function to find the index of a post by ID
def find_post_index(id):
    for i, p in enumerate(my_posts):
        if id == p['id']:
            return i

# Root endpoint
@app.get("/")
def read_root():
    return {"Hello": "World"}

# Endpoint to retrieve all posts
@app.get("/posts")
def get_posts():
    cursor.execute("""SELECT * FROM posts""")
    posts = cursor.fetchall()
    return {"Data": posts}

# Endpoint to create a new post
@app.post("/posts", status_code=status.HTTP_201_CREATED)
def create_post(post: Post):
    cursor.execute("""INSERT into posts (title, content, published) VALUES (%s, %s, %s) RETURNING *""", (post.title, post.content, post.published))
    new_post = cursor.fetchone()
    conn.commit()
    return {"data": new_post}

# Endpoint to retrieve a specific post by ID
@app.get("/posts/{id}")
def get_post(id: int):
    cursor.execute("""SELECT * FROM posts WHERE id = %s""", (str(id)))
    post = cursor.fetchone()
    if not post:
        # Raise 404 error if post not found
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id: {id} was not found"
        )
    return {"post": post}

# Endpoint to delete a post by ID
@app.delete("/posts/{id}", status_code=status.HTTP_200_OK)
def delete_post(id: int):
    cursor.execute("""DELETE FROM posts where id = %s returning *""", (id,))
    deleted_post = cursor.fetchone()
    conn.commit()
    if deleted_post is None:
        # Raise 404 error if post not found
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id: {id} does not exist."
        )
    return {"message": "Post was successfully deleted."}

@app.put("/posts/{id}")
def update_post(id: int, post: Post):
    cursor.execute("""UPDATE posts SET title = %s, content = %s, published = %s WHERE id = %s RETURNING *""",
                   (post.title, post.content, post.published, str(id)))
    updated_post = cursor.fetchone()
    conn.commit()
    if updated_post == None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail= "post was not found, incorrect id"
        )
    return {"data" : updated_post}