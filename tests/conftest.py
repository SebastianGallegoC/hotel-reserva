import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from datetime import date, timedelta

from app.database import Base, get_db
from app.main import app
from app import models

# Crear base de datos en memoria para tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db():
    # Crear las tablas
    Base.metadata.create_all(bind=engine)
    
    # Crear una nueva sesión para cada test
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        # Limpiar las tablas después de cada test
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)

@pytest.fixture
def test_user(client, db):
    user_data = {
        "email": "test@example.com",
        "password": "password123",
        "full_name": "Test User"
    }
    response = client.post("/api/users/register", json=user_data)
    assert response.status_code == 200
    return response.json()

@pytest.fixture
def user_token(client, test_user):
    response = client.post("/api/users/token", data={
        "username": test_user["email"],
        "password": "password123"
    })
    assert response.status_code == 200
    return response.json()["access_token"]

@pytest.fixture
def test_rooms(db):
    # Crear tipos de habitación
    room_types = {
        "simple": models.RoomType(name="simple", base_price=50.0),
        "doble": models.RoomType(name="doble", base_price=80.0),
        "suite": models.RoomType(name="suite", base_price=150.0)
    }
    db.add_all(room_types.values())
    db.flush()

    # Crear habitaciones
    rooms = [
        models.Room(number="101", room_type=room_types["simple"]),
        models.Room(number="102", room_type=room_types["simple"]),
        models.Room(number="201", room_type=room_types["doble"]),
        models.Room(number="301", room_type=room_types["suite"])
    ]
    db.add_all(rooms)
    db.commit()
    return rooms