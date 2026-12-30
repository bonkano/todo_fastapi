from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from schemas.etat import Etat


class TaskDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    titre: str = Field(min_length=1)
    description: str = Field(min_length=1)
    etat: Etat
    dateEch: date
    dateCre: date = Field(default_factory=date.today)
    dateMaj: date = Field(default_factory=date.today)
    user_id: int
