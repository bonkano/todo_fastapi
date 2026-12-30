from datetime import date

from pydantic import BaseModel, Field

from schemas.etat import Etat


class TaskCreation(BaseModel):
    titre: str = Field(min_length=1)
    description: str = Field(min_length=1)
    etat: Etat
    dateEch: date
    dateCre: date = Field(default_factory=date.today)
    dateMaj: date = Field(default_factory=date.today)
