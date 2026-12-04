from fastapi.testclient import TestClient
import importlib
import pytest

from src.main import app
from src.fake_db.database import Database

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_database(monkeypatch):
    """Keep the original seed and make every test independent."""
    user_router = importlib.import_module("src.routers.user")
    monkeypatch.setattr(user_router, "db", Database())

# Существующие пользователи
users = [
    {
        'id': 1,
        'name': 'Ivan Ivanov',
        'email': 'i.i.ivanov@mail.com',
    },
    {
        'id': 2,
        'name': 'Petr Petrov',
        'email': 'p.p.petrov@mail.com',
    }
]

def test_get_existed_user():
    '''Получение существующего пользователя'''
    response = client.get("/api/v1/user", params={'email': users[0]['email']})
    assert response.status_code == 200
    assert response.json() == users[0]

def test_get_unexisted_user():
    '''Получение несуществующего пользователя'''
    response = client.get("/api/v1/user", params={'email': 'missing@example.test'})
    assert response.status_code == 404
    assert response.json() == {'detail': 'User not found'}

def test_create_user_with_valid_email():
    '''Создание пользователя с уникальной почтой'''
    user = {'name': 'Matvey Petenin', 'email': 'matvey@example.test'}
    response = client.post("/api/v1/user", json=user)
    assert response.status_code == 201
    assert isinstance(response.json(), int)
    created_id = response.json()
    saved = client.get("/api/v1/user", params={'email': user['email']})
    assert saved.status_code == 200
    assert saved.json() == {'id': created_id, **user}

def test_create_user_with_invalid_email():
    '''Создание пользователя с почтой, которую использует другой пользователь'''
    response = client.post("/api/v1/user", json={
        'name': 'Duplicate User', 'email': users[0]['email']
    })
    assert response.status_code == 409
    assert response.json() == {'detail': 'User with this email already exists'}
    saved = client.get("/api/v1/user", params={'email': users[0]['email']})
    assert saved.status_code == 200
    assert saved.json() == users[0]

def test_delete_user():
    '''Удаление пользователя'''
    response = client.delete("/api/v1/user", params={'email': users[1]['email']})
    assert response.status_code == 204
    assert response.content == b''
    missing = client.get("/api/v1/user", params={'email': users[1]['email']})
    assert missing.status_code == 404
    assert missing.json() == {'detail': 'User not found'}
    remaining = client.get("/api/v1/user", params={'email': users[0]['email']})
    assert remaining.status_code == 200
    assert remaining.json() == users[0]
