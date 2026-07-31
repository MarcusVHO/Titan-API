

from pydantic import BaseModel


class User(BaseModel):
    oneid: int
    password: str


class UserResponseSchema(BaseModel):
    id: int
    oneid: int
    name: str
    role: str
    active: bool