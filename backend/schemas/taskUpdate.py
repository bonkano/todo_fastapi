from datetime import date

from pydantic import BaseModel, Field

from schemas.etat import Etat


class TaskUpdate(BaseModel):
    titre: str = Field(min_length=1)
    description: str = Field(min_length=1)
    etat: Etat
    dateEch: date
    dateMaj: date = Field(default_factory=date.today)
