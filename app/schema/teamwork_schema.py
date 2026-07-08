from datetime import date
from typing import Self

from pydantic import BaseModel, model_validator

class TeamWorkRequest(BaseModel):
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_date_range(self) -> Self:
        if self.start_date > self.end_date:
            raise ValueError("La fecha inicial no puede ser posterior a la fecha final")
        
        return self
    