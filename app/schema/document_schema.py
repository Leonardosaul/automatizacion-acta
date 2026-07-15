from pydantic import BaseModel

class EquipmentDetail(BaseModel):
    equipment: str
    quantity: int
    codes: list[str]

class DocumentData(BaseModel):
    group_id: int
    customer: str
    event: str
    equipments: list[EquipmentDetail]

class DocumentResponse(BaseModel):

    files: list[str]