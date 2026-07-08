import httpx

from fastapi import APIRouter, HTTPException, status

from app.schema.teamwork_schema import TeamWorkRequest
from app.service.teamwork_service import get_project_tasklists

router = APIRouter(
    prefix="/api/teamwork",
    tags=["TeamWork"]
)

@router.post("/tasklists")
def get_tasks(data: TeamWorkRequest) -> dict:
    try:
        return get_project_tasklists(
            start_date=data.start_date,
            end_date=data.end_date
        )
    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Teamwork rechazó la solicitud"
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No se pudo conectar con Teamwork"
        )