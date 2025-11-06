from pydantic import BaseModel, EmailStr
from datetime import date

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    class Config:
        from_attributes = True

class RoomSearch(BaseModel):
    room_type: str  # simple|doble|suite
    check_in: date
    check_out: date

class BookingCreate(BaseModel):
    room_id: int
    check_in: date
    check_out: date

class PaymentCreate(BaseModel):
    booking_id: int
    method: str  # "card" simulada
