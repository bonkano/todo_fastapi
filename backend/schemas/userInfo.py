from pydantic import BaseModel


class UserInfo(BaseModel):
    login: str | None = None
    password: str | None = None
