from pydantic import BaseModel, EmailStr

class UserInfo(BaseModel):
    login : str = None
    password : str = None