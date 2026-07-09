import httpx

from fastapi import APIRouter, HTTPException, status

from app.schema.teamwork_schema import TeamWorkRequest
from app.schema.processed_schema import ProcessedResponse
from app.service.teamwork_service import get_project_tasklists
from app.service.spacy_nlp_service import process_tasklists

router = APIRouter(
    prefix="/api/teamwork",
    tags=["TeamWork"]
)

@router.post("/tasklists")
def get_tasks(data: TeamWorkRequest) -> list[ProcessedResponse]:
    try:
        teamwork_data = get_project_tasklists(
            start_date=data.start_date,
            end_date=data.end_date
        )

        return process_tasklists(teamwork_data=teamwork_data)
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