import pytest
import asyncio
from httpx import AsyncClient
from httpx import AsyncClient
from httpx import ASGITransport
from faker import Faker
from app.main import app

fake = Faker()


@pytest.fixture(autouse=True)
async def reset_db():
    async with AsyncClient(app=app, transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/testing/reset-db")
    yield


@pytest.mark.asyncio
async def test_create_user_and_get_and_delete():
    username = fake.user_name()
    age = fake.random_int(min=19, max=80)
    email = fake.email()
    password = "password123"

    async with AsyncClient(app=app, transport=ASGITransport(app=app), base_url="http://test") as ac:
        # create
        r = await ac.post("/users", json={"username": username, "age": age, "email": email, "password": password})
        assert r.status_code == 201
        data = r.json()
        user_id = data["id"]
        assert data["username"] == username

        # get existing
        r = await ac.get(f"/users/{user_id}")
        assert r.status_code == 200
        data = r.json()
        assert data["id"] == user_id

        # delete
        r = await ac.delete(f"/users/{user_id}")
        assert r.status_code == 204

        # delete again -> 404
        r = await ac.delete(f"/users/{user_id}")
        assert r.status_code == 404

        # get non-existent
        r = await ac.get(f"/users/{user_id}")
        assert r.status_code == 404

