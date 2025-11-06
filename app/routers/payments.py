from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.schemas import PaymentCreate
from app.auth import get_current_user
from datetime import datetime

router = APIRouter()

@router.post("/simulate")
def simulate_payment(
    payload: PaymentCreate, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    booking = db.query(models.Booking).get(payload.booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Reserva no encontrada")
    
    # Verificar que la reserva pertenece al usuario
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="No tienes permiso para pagar esta reserva")
    
    if booking.payment:
        raise HTTPException(status_code=400, detail="Reserva ya tiene pago")
    
    # Calcular precio total por las noches
    nights = (booking.check_out - booking.check_in).days
    base_price = booking.room.room_type.base_price
    total_amount = nights * base_price
    
    # Simular procesamiento de pago
    payment = models.Payment(
        booking_id=booking.id,
        amount=total_amount,
        method=payload.method,
        status="captured",
        created_at=datetime.utcnow()
    )
    booking.status = "paid"
    db.add(payment)
    db.commit()
    db.refresh(payment)
    
    return {
        "payment_id": payment.id,
        "status": payment.status,
        "amount": payment.amount,
        "method": payment.method,
        "booking_id": booking.id
    }

@router.get("/my-payments")
def list_my_payments(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    payments = db.query(models.Payment).join(models.Booking).filter(
        models.Booking.user_id == current_user.id
    ).all()
    
    return [{
        "payment_id": p.id,
        "booking_id": p.booking_id,
        "amount": p.amount,
        "method": p.method,
        "status": p.status,
        "created_at": p.created_at
    } for p in payments]
