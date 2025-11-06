from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.schemas import BookingCreate
from app.auth import get_current_user
from datetime import date

router = APIRouter()

@router.post("")
def create_booking(
    payload: BookingCreate, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Validar fechas
    if payload.check_in >= payload.check_out:
        raise HTTPException(status_code=400, detail="La fecha de salida debe ser posterior a la de entrada")
    if payload.check_in < date.today():
        raise HTTPException(status_code=400, detail="No se pueden hacer reservas en fechas pasadas")
    
    # Validar disponibilidad por solapamiento
    overlap = db.query(models.Booking).filter(
        models.Booking.room_id == payload.room_id,
        models.Booking.check_in < payload.check_out,
        models.Booking.check_out > payload.check_in,
        models.Booking.status != "cancelled"
    ).first()
    
    if overlap:
        raise HTTPException(status_code=409, detail="Habitación no disponible en ese rango")
    
    # Crear la reserva
    booking = models.Booking(
        user_id=current_user.id,
        room_id=payload.room_id,
        check_in=payload.check_in,
        check_out=payload.check_out
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    
    return {
        "booking_id": booking.id, 
        "status": booking.status,
        "check_in": booking.check_in,
        "check_out": booking.check_out
    }

@router.get("/my-bookings")
def list_my_bookings(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    bookings = db.query(models.Booking).filter(
        models.Booking.user_id == current_user.id
    ).all()
    
    return [{
        "booking_id": b.id,
        "room_number": b.room.number,
        "room_type": b.room.room_type.name.value,
        "check_in": b.check_in,
        "check_out": b.check_out,
        "status": b.status
    } for b in bookings]
