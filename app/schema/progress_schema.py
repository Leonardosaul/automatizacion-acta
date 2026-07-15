from pydantic import BaseModel

class ProgressEvent(BaseModel):
    percent: int
    message: str
    completed: bool = False
    error: bool = False