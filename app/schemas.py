from pydantic import BaseModel, conint, EmailStr, constr
from typing import Optional


class ErrorResponse(BaseModel):
    code: int
    message: str


class UserIn(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = "Unknown"


class UserOut(BaseModel):
    id: int
    username: str
    age: int
    email: EmailStr


class ProductOut(BaseModel):
    id: int
    title: str
    price: float
    count: int
    description: str


