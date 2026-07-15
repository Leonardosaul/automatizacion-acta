import httpx
import traceback
import asyncio
import json

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse

from app.core.progress import progress

from app.schema.teamwork_schema import TeamWorkRequest
from app.schema.processed_schema import ProcessedResponse
from app.schema.drive_schema import UploadResult

from app.service.teamwork_service import get_project_tasklists
from app.service.spacy_nlp_service import process_tasklists
from app.service.document_service import build_documents
from app.service.word_service import generate_documents
from app.service.drive_service import DriveService

router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)

@router.post("/teamwork/tasklists")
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
    
@router.post("/documents", response_model=UploadResult)
def prepare_documents(data: list[ProcessedResponse]):
    try:
        progress.clear()

        progress.publish(
            percent=0,
            message="Iniciando proceso..."
        )

        documents = build_documents(data)

        progress.publish(
            percent=5,
            message="Preparando documentos..."
        )

        files = generate_documents(documents=documents)

        drive = DriveService()

        try:
            upload_result = drive.upload_documents(files)

            return upload_result
        finally:
            drive.delete_local_files(files=files)
    except Exception as error:
        traceback.print_exc()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(error))
    
@router.get("/progress")
async def progress_events():
    async def event_stream():
        while True:
            event = progress.next_event()

            if event:
                yield f"data: {json.dumps(event.model_dump())}\n\n"

                if event.completed or event.error:
                    return

            await asyncio.sleep(0.1)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )