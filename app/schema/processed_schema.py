from pydantic import BaseModel

class ProcessedResponse(BaseModel):
    number: int
    group_id: int
    customer: str | None = None
    event: str | None = None
    equipment: str | None = None
    equipment_code: str | None = None
    status_name: str
    status: int