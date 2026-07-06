from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

router = APIRouter()

templates = Jinja2Templates(directory="app/view")

@router.get("/")
def login(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="auth/login.html"
    )