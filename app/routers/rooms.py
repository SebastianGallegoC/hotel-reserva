from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from datetime import date, timedelta
from typing import Optional, List
from app.database import get_db
from app import models

router = APIRouter()

@router.get("/types")
def list_types(db: Session = Depends(get_db)):
    types = db.query(models.RoomType).all()
    return [{"id": t.id, "name": t.name.value, "base_price": t.base_price} for t in types]

@router.get("/search")
def search(
    room_type: Optional[str] = None,
    check_in: date = Query(..., description="Fecha de entrada"),
    check_out: date = Query(..., description="Fecha de salida"),
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort_by: Optional[str] = Query(None, enum=["price_asc", "price_desc", "number_asc"]),
    page: int = Query(1, gt=0),
    per_page: int = Query(10, gt=0, le=100),
    db: Session = Depends(get_db)
):
    # Validaciones de fechas
    if check_in >= check_out:
        raise HTTPException(status_code=400, detail="La fecha de salida debe ser posterior a la de entrada")
    if check_in < date.today():
        raise HTTPException(status_code=400, detail="No se pueden buscar habitaciones en fechas pasadas")
    if (check_out - check_in).days > 30:
        raise HTTPException(status_code=400, detail="No se pueden hacer reservas por más de 30 días")

    # Base query
    q = db.query(models.Room).join(models.Room.room_type)
    
    # Filtrar habitaciones ocupadas en el rango
    subq = db.query(models.Booking.room_id).filter(
        models.Booking.check_in < check_out,
        models.Booking.check_out > check_in,
        models.Booking.status != "cancelled"
    )
    q = q.filter(~models.Room.id.in_(subq))

    # Aplicar filtros
    if room_type:
        q = q.filter(models.RoomType.name == room_type)
    if min_price is not None:
        q = q.filter(models.RoomType.base_price >= min_price)
    if max_price is not None:
        q = q.filter(models.RoomType.base_price <= max_price)

    # Ordenamiento
    if sort_by == "price_asc":
        q = q.order_by(models.RoomType.base_price.asc())
    elif sort_by == "price_desc":
        q = q.order_by(models.RoomType.base_price.desc())
    elif sort_by == "number_asc":
        q = q.order_by(models.Room.number.asc())

    # Paginación
    total = q.count()
    q = q.offset((page - 1) * per_page).limit(per_page)
    rooms = q.all()

    # Calcular precio total por la estancia
    nights = (check_out - check_in).days
    
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page,
        "rooms": [{
            "room_id": r.id,
            "number": r.number,
            "type": r.room_type.name.value,
            "price_per_night": r.room_type.base_price,
            "total_price": r.room_type.base_price * nights
        } for r in rooms]
    }

@router.get("/availability/{room_id}")
def check_availability(
    room_id: int,
    start_date: date = Query(...),
    days: int = Query(30, gt=0, le=365),
    db: Session = Depends(get_db)
):
    # Verificar que la habitación existe
    room = db.query(models.Room).get(room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Habitación no encontrada")
    
    # Obtener reservas existentes
    end_date = start_date + timedelta(days=days)
    bookings = db.query(models.Booking).filter(
        models.Booking.room_id == room_id,
        models.Booking.status != "cancelled",
        models.Booking.check_in < end_date,
        models.Booking.check_out > start_date
    ).order_by(models.Booking.check_in).all()
    
    # Construir calendario de disponibilidad
    availability = []
    current_date = start_date
    
    while current_date < end_date:
        is_available = True
        for booking in bookings:
            if booking.check_in <= current_date < booking.check_out:
                is_available = False
                break
        
        availability.append({
            "date": current_date,
            "available": is_available
        })
        current_date += timedelta(days=1)
    
    return {
        "room_id": room_id,
        "room_number": room.number,
        "room_type": room.room_type.name.value,
        "price_per_night": room.room_type.base_price,
        "availability": availability
    }
