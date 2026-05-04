from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.status import HTTP_422_UNPROCESSABLE_ENTITY
from fastapi import Body
from fastapi.testclient import TestClient
from typing import Dict, List
from itertools import count
from threading import Lock

from .exceptions import (
    CustomExceptionA,
    CustomExceptionB,
    custom_exception_a_handler,
    custom_exception_b_handler,
    ErrorModel,
)
from .schemas import UserIn, UserOut, ProductOut
from sqlalchemy.orm import Session
from .database import get_session
from . import models
from .database import engine

app = FastAPI(title="TDSA_KR4_Soldatov Example")

app.add_exception_handler(CustomExceptionA, custom_exception_a_handler)
app.add_exception_handler(CustomExceptionB, custom_exception_b_handler)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Приводим в удобный формат
    errors = []
    for e in exc.errors():
        loc = " -> ".join([str(x) for x in e.get("loc", [])])
        msg = e.get("msg")
        errors.append({"loc": loc, "msg": msg})
    return JSONResponse(status_code=HTTP_422_UNPROCESSABLE_ENTITY, content={"errors": errors})


@app.get("/raise-a", responses={400: {"model": ErrorModel}})
def raise_a():
    raise CustomExceptionA(message="Something went wrong in A", code=1001)


@app.get("/raise-b", responses={404: {"model": ErrorModel}})
def raise_b():
    raise CustomExceptionB(message="Resource not found B", code=2004)


@app.post("/validate-user", response_model=UserOut)
def validate_user(user: UserIn = Body(...)):
    # Если валидация прошла — эмулируем создание пользователя с id=1
    return {"id": 1, "username": user.username, "age": user.age, "email": user.email}


_db: Dict[int, Dict] = {}
_id_seq = count(start=1)
_id_lock = Lock()


def next_user_id() -> int:
    with _id_lock:
        return next(_id_seq)


@app.post("/users", response_model=UserOut, status_code=201)
def create_user(user: UserIn):
    user_id = next_user_id()
    # pydantic v1: use .dict(); pydantic v2 uses .model_dump()
    _db[user_id] = user.dict()
    return {"id": user_id, **_db[user_id]}


@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int):
    if user_id not in _db:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user_id, **_db[user_id]}


@app.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int):
    if _db.pop(user_id, None) is None:
        raise HTTPException(status_code=404, detail="User not found")
    return JSONResponse(status_code=204, content=None)


# Helper for tests to reset in-memory db
@app.post("/testing/reset-db", include_in_schema=False)
def _reset_db():
    _db.clear()
    return {"ok": True}


def get_test_client():
    return TestClient(app)


# --- New endpoints requested: list products and list users ---
@app.get("/products", response_model=List[ProductOut])
def list_products(db: Session = Depends(get_session)):
    """Return all products from the database."""
    products = db.query(models.Product).all()
    return [
        {
            "id": p.id,
            "title": p.title,
            "price": p.price,
            "count": p.count,
            "description": p.description,
        }
        for p in products
    ]


@app.get("/users", response_model=List[UserOut])
def list_users():
    """Return all in-memory users."""
    return [{"id": uid, **data} for uid, data in _db.items()]

