from pydantic import BaseModel, EmailStr


class UserCreation(BaseModel):
    login: str | None = None
    email: EmailStr | None = None
    password: str | None = None
