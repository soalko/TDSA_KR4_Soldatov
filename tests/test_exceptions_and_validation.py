import pytest
from fastapi.testclient import TestClient
from app.main import app, get_test_client


client = TestClient(app)


def test_raise_a_returns_custom_format():
    r = client.get("/raise-a")
    assert r.status_code == 400
    data = r.json()
    assert "code" in data and "message" in data


def test_raise_b_returns_custom_format():
    r = client.get("/raise-b")
    assert r.status_code == 404
    data = r.json()
    assert data["code"] == 2004


def test_validation_success():
    payload = {"username": "alice", "age": 30, "email": "a@example.com", "password": "strongpass"}
    r = client.post("/validate-user", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["username"] == "alice"


def test_validation_failure():
    # age too small and email invalid
    payload = {"username": "bob", "age": 16, "email": "not-an-email", "password": "short"}
    r = client.post("/validate-user", json=payload)
    assert r.status_code == 422
    data = r.json()
    assert "errors" in data

