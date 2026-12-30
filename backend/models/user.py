from sqlalchemy import Column, Integer, String, Enum
import enum
from sqlalchemy.orm import relationship
from db.database import Base

class Role(str, enum.Enum):
    ADMIN = "ADMIN"
    USER = "USER"

class User(Base):
    __tablename__='users'
    id = Column(Integer, primary_key=True, index=True)
    login = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(Enum(Role), default=Role.USER)
    tasks = relationship('Task', back_populates='user', cascade='all, delete-orphan')