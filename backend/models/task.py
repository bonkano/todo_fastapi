from ast import For

from sqlalchemy import Column, Integer, String, Date, ForeignKey
from db.database import Base
from sqlalchemy.orm import relationship

class Task(Base):
    __tablename__='tasks'
    id = Column(Integer, primary_key=True, index=True)
    titre = Column(String)
    description = Column(String)
    etat = Column(String)
    dateEch = Column(Date)
    dateCre = Column(Date)
    dateMaj = Column(Date)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    user = relationship('User', back_populates='tasks')