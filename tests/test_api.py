from datetime import date, timedelta

def test_register_user(client):
    response = client.post("/api/users/register", json={
        "email": "test@example.com",
        "password": "password123",
        "full_name": "Test User"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["full_name"] == "Test User"
    assert "id" in data

def test_login_user(client, test_user):
    response = client.post("/api/users/token", data={
        "username": test_user["email"],
        "password": "password123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_room_search(client, test_rooms):
    today = date.today()
    response = client.get("/api/rooms/search", params={
        "check_in": str(today + timedelta(days=1)),
        "check_out": str(today + timedelta(days=2))
    })
    assert response.status_code == 200
    data = response.json()
    assert "rooms" in data
    assert "total" in data
    assert "page" in data
    assert len(data["rooms"]) > 0
    assert data["total"] == 4  # Total de habitaciones creadas en test_rooms

def test_create_booking(client, test_rooms, user_token):
    today = date.today()
    # Obtener una habitación disponible
    rooms_response = client.get("/api/rooms/search", params={
        "check_in": str(today + timedelta(days=1)),
        "check_out": str(today + timedelta(days=2))
    })
    room = rooms_response.json()["rooms"][0]
    
    # Crear reserva
    response = client.post(
        "/api/bookings",
        json={
            "room_id": room["room_id"],
            "check_in": str(today + timedelta(days=1)),
            "check_out": str(today + timedelta(days=2))
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "booking_id" in data
    assert data["status"] == "reserved"

def test_simulate_payment(client, test_rooms, user_token):
    today = date.today()
    # Obtener una habitación y hacer una reserva
    rooms_response = client.get("/api/rooms/search", params={
        "check_in": str(today + timedelta(days=1)),
        "check_out": str(today + timedelta(days=2))
    })
    room = rooms_response.json()["rooms"][0]
    
    # Crear reserva
    booking_response = client.post(
        "/api/bookings",
        json={
            "room_id": room["room_id"],
            "check_in": str(today + timedelta(days=1)),
            "check_out": str(today + timedelta(days=2))
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    booking_id = booking_response.json()["booking_id"]
    
    # Simular pago
    response = client.post(
        "/api/payments/simulate",
        json={
            "booking_id": booking_id,
            "method": "card"
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "captured"
    assert data["method"] == "card"
    assert data["amount"] == room["price_per_night"]  # Un día