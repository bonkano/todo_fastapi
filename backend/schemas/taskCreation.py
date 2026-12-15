from datetime import date
from enum import Enum
from pydantic import BaseModel, Field

class Etat(str, Enum):
    AFAIRE = "A faire"
    ENCOURS = "En Cours"
    TERMINE = "Terminée"

class TaskCreation(BaseModel):
    titre : str = Field(min_length=1)
    description : str = Field(min_length=1)
    etat : Etat
    dateEch : date
    dateCre : date = date.today()
    dateMaj : date = date.today()


