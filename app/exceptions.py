from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel


class CustomExceptionA(Exception):
    def __init__(self, message: str = "Custom A error", code: int = 4001):
        self.message = message
        self.code = code


class CustomExceptionB(Exception):
    def __init__(self, message: str = "Custom B error", code: int = 4002):
        self.message = message
        self.code = code


class ErrorModel(BaseModel):
    code: int
    message: str


async def custom_exception_a_handler(request: Request, exc: CustomExceptionA):
    return JSONResponse(status_code=400, content=ErrorModel(code=exc.code, message=exc.message).dict())


async def custom_exception_b_handler(request: Request, exc: CustomExceptionB):
    return JSONResponse(status_code=404, content=ErrorModel(code=exc.code, message=exc.message).dict())

