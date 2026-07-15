from pydantic import BaseModel

class UploadedFile(BaseModel):
    name: str
    file_id: str

class UploadResult(BaseModel):
    folder_name: str
    folder_id: str
    uploaded: list[UploadedFile]