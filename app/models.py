from sqlalchemy import Column, Integer, String, ForeignKey, Date, DateTime, Float, Enum, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base
import enum
from datetime import datetime

class RoomTypeEnum(str, enum.Enum):
    simple = "simple"
    doble = "doble"
    suite = "suite"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    bookings = relationship("Booking", back_populates="user")

class RoomType(Base):
    __tablename__ = "room_types"
    id = Column(Integer, primary_key=True)
    name = Column(Enum(RoomTypeEnum), unique=True, nullable=False)
    base_price = Column(Float, nullable=False)

    rooms = relationship("Room", back_populates="room_type")

class Room(Base):
    __tablename__ = "rooms"
    id = Column(Integer, primary_key=True)
    number = Column(String, unique=True, nullable=False)
    room_type_id = Column(Integer, ForeignKey("room_types.id"), nullable=False)

    room_type = relationship("RoomType", back_populates="rooms")
    bookings = relationship("Booking", back_populates="room")

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    check_in = Column(Date, nullable=False)
    check_out = Column(Date, nullable=False)
    status = Column(String, default="reserved")  # reserved / cancelled / paid
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="bookings")
    room = relationship("Room", back_populates="bookings")
    payment = relationship("Payment", back_populates="booking", uselist=False)

    __table_args__ = (
        UniqueConstraint("room_id", "check_in", "check_out", name="unique_room_dates"),
    )

class Payment(Base):
    __tablename__ = "payments"
    id = Column(Integer, primary_key=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), unique=True)
    amount = Column(Float, nullable=False)
    method = Column(String, nullable=False)  # "card" (simulada)
    status = Column(String, default="authorized")  # authorized / failed / captured
    created_at = Column(DateTime, default=datetime.utcnow)

    booking = relationship("Booking", back_populates="payment")
