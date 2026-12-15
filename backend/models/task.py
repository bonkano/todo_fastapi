from sqlalchemy import Column, Integer, String, Date
from db.database import Base

class Task(Base):
    __tablename__='task'
    id = Column(Integer, primary_key=True, index=True)
    titre = Column(String)
    description = Column(String)
    etat = Column(String)
    dateEch = Column(Date)
    dateCre = Column(Date)
    dateMaj = Column(Date)