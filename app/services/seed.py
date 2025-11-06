from sqlalchemy.orm import Session
from app import models
from datetime import date, timedelta
import random

def generate_room_number(floor: int, number: int) -> str:
    return f"{floor}{number:02d}"

def seed(db: Session):
    # Solo poblar si no hay datos
    if not db.query(models.RoomType).count():
        # Crear tipos de habitación
        room_types = {
            "simple": models.RoomType(name=models.RoomTypeEnum.simple, base_price=50.0),
            "doble": models.RoomType(name=models.RoomTypeEnum.doble, base_price=80.0),
            "suite": models.RoomType(name=models.RoomTypeEnum.suite, base_price=150.0)
        }
        db.add_all(room_types.values())
        db.flush()

        # Crear habitaciones (5 pisos, múltiples habitaciones por piso)
        rooms = []
        room_distribution = {
            1: ("simple", 8),    # Piso 1: 8 habitaciones simples
            2: ("simple", 8),    # Piso 2: 8 habitaciones simples
            3: ("doble", 6),     # Piso 3: 6 habitaciones dobles
            4: ("doble", 6),     # Piso 4: 6 habitaciones dobles
            5: ("suite", 4),     # Piso 5: 4 suites
        }

        for floor, (room_type, count) in room_distribution.items():
            for i in range(1, count + 1):
                rooms.append(models.Room(
                    number=generate_room_number(floor, i),
                    room_type=room_types[room_type]
                ))
        
        db.add_all(rooms)
        db.flush()

        # Crear algunos usuarios de ejemplo
        users = [
            models.User(
                email="cliente1@example.com",
                password_hash="$2b$12$LQy4Dim4JwNjxMxEUNflTeGAq0F8krGvNRhOKvC5uqLN3DqBaRyIy",  # password123
                full_name="Cliente Ejemplo 1"
            ),
            models.User(
                email="cliente2@example.com",
                password_hash="$2b$12$LQy4Dim4JwNjxMxEUNflTeGAq0F8krGvNRhOKvC5uqLN3DqBaRyIy",  # password123
                full_name="Cliente Ejemplo 2"
            )
        ]
        db.add_all(users)
        db.flush()

        # Crear algunas reservas de ejemplo
        today = date.today()
        bookings = []
        
        # Reservas pasadas
        for _ in range(5):
            start_date = today - timedelta(days=random.randint(5, 30))
            end_date = start_date + timedelta(days=random.randint(1, 5))
            room = random.choice(rooms)
            user = random.choice(users)
            
            booking = models.Booking(
                user_id=user.id,
                room_id=room.id,
                check_in=start_date,
                check_out=end_date,
                status="paid"
            )
            bookings.append(booking)
            
            # Agregar pago para cada reserva pasada
            payment = models.Payment(
                booking=booking,
                amount=room.room_type.base_price * (end_date - start_date).days,
                method="card",
                status="captured"
            )
            db.add(payment)

        # Reservas futuras
        for _ in range(3):
            start_date = today + timedelta(days=random.randint(1, 30))
            end_date = start_date + timedelta(days=random.randint(1, 5))
            room = random.choice(rooms)
            user = random.choice(users)
            
            booking = models.Booking(
                user_id=user.id,
                room_id=room.id,
                check_in=start_date,
                check_out=end_date,
                status="reserved"
            )
            bookings.append(booking)

        db.add_all(bookings)
        db.commit()
