from sqlalchemy import Column, Date, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from db.database import Base


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    titre = Column(String)
    description = Column(String)
    etat = Column(String)
    dateEch = Column(Date)
    dateCre = Column(Date)
    dateMaj = Column(Date)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="tasks")
