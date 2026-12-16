from fastapi import FastAPI,Request,HTTPException,status
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from schemas import PostCreate,PostResponse

app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static",StaticFiles(directory="static"),name="static")

posts: list[dict] = [
    {
        "id": 1,
        "author": "Ahmed",
        "title": "Getting Started with FastAPI",
        "content": "My first blog post about learning FastAPI.",
        "date_posted": "2026-12-13"
    },
    {
        "id": 2,
        "author": "John",
        "title": "Understanding Python Dictionaries",
        "content": "A beginner-friendly introduction to Python dictionaries.",
        "date_posted": "2026-12-12"
    }
]

@app.get("/",include_in_schema=False) #include for removing html from docs
@app.get("/posts",include_in_schema=False)  #stacking so both page show same content
def home(request:Request):
    # return {"message": "Hello World"}
    return templates.TemplateResponse(request,"home.html",{"posts":posts})

@app.get("/api/posts",response_model=list[PostResponse])
def get_posts():
    return posts

@app.get("/posts/{post_id}",include_in_schema=False)
def get_post_page(request:Request,post_id: int):
    for post in posts:
        if post.get('id') == post_id:
            return templates.TemplateResponse(request,"post.html",{"post":post})
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Post was not found")
    
@app.get("/api/posts/{post_id}",response_model=PostResponse)
def get_post(post_id: int):
    for post in posts:
        if post.get('id') == post_id:
            return post
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Post was not found")

## Create Post
@app.post(
    "/api/posts",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_post(post: PostCreate):
    new_id = max(p["id"] for p in posts) + 1 if posts else 1
    new_post = {
        "id": new_id,
        "author": post.author,
        "title": post.title,
        "content": post.content,
        "date_posted": "April 23, 2025",
    }
    posts.append(new_post)
    return new_post


## StarletteHTTPException Handler
@app.exception_handler(StarletteHTTPException)
def general_http_exception_handler(request: Request, exception: StarletteHTTPException):
    message = (
        exception.detail
        if exception.detail
        else "An error occurred. Please check your request and try again."
    )

    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=exception.status_code,
            content={"detail": message},
        )
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": exception.status_code,
            "title": exception.status_code,
            "message": message,
        },
        status_code=exception.status_code,
    )


### RequestValidationError Handler
@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exception: RequestValidationError):
    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": exception.errors()},
        )
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "title": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "message": "Invalid request. Please check your input and try again.",
        },
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    )
