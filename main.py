from fastapi import FastAPI,Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static",StaticFiles(directory="static"),name="static")

posts: list[dict] = [
    {
        "id": "1",
        "author": "Ahmed",
        "title": "Getting Started with FastAPI",
        "content": "My first blog post about learning FastAPI.",
        "date_posted": "2026-12-13"
    },
    {
        "id": "2",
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
@app.get("/api/posts")
def get_posts():
    return posts

