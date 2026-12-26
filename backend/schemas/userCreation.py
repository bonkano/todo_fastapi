from pydantic import BaseModel, EmailStr

class UserCreation(BaseModel):
    login : str = None
    email : EmailStr = None
    password : str = None