import calendar
from datetime import date

from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from app.core.security import verify_session

router = APIRouter()

templates = Jinja2Templates(directory="app/view")

@router.get("/dashboard")
def dashboard(request: Request):
    session_token = request.cookies.get("session")

    if not session_token:
        return RedirectResponse(
            url="/",
            status_code=302
        )

    session = verify_session(session_token)

    if session is None:
        return RedirectResponse(
            url="/",
            status_code=302
        )
    
    today = date.today()

    start_date = today.replace(day=1)

    last_day = calendar.monthrange(today.year, today.month)[1]

    end_date = today.replace(
        day=last_day
    )

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "start_date": start_date,
            "end_date": end_date,
            "username": session["username"]
        }
    )