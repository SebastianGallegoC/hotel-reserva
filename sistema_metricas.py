from datetime import datetime, timedelta
from sqlalchemy import func, and_
from app.database import get_db
from app.models import Booking, Room, RoomType, Payment, User
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

def get_metrics(start_date=None, end_date=None):
    """Calcula métricas clave del sistema de reservas"""
    db = next(get_db())
    
    if not start_date:
        start_date = datetime.now() - timedelta(days=30)
    if not end_date:
        end_date = datetime.now()

    # 1. Tasa de ocupación
    total_rooms = db.query(Room).count()
    occupied_rooms = db.query(Booking).filter(
        and_(
            Booking.check_in <= end_date,
            Booking.check_out >= start_date,
            Booking.status == 'confirmed'
        )
    ).count()
    occupancy_rate = (occupied_rooms / total_rooms) * 100 if total_rooms > 0 else 0

    # 2. Ingresos totales
    total_revenue = db.query(func.sum(Payment.amount)).filter(
        and_(
            Payment.created_at >= start_date,
            Payment.created_at <= end_date,
            Payment.status == 'completed'
        )
    ).scalar() or 0

    # 3. Duración promedio de estancia
    avg_stay = db.query(
        func.avg(Booking.check_out - Booking.check_in)
    ).filter(
        Booking.status == 'confirmed'
    ).scalar()
    avg_stay = float(avg_stay.days) if avg_stay else 0

    # 4. Tasa de cancelación
    total_bookings = db.query(Booking).filter(
        and_(
            Booking.created_at >= start_date,
            Booking.created_at <= end_date
        )
    ).count()
    
    cancelled_bookings = db.query(Booking).filter(
        and_(
            Booking.created_at >= start_date,
            Booking.created_at <= end_date,
            Booking.status == 'cancelled'
        )
    ).count()
    
    cancellation_rate = (cancelled_bookings / total_bookings * 100) if total_bookings > 0 else 0

    # 5. Distribución por tipo de habitación
    room_type_dist = db.query(
        RoomType.name,
        func.count(Booking.id)
    ).select_from(RoomType).join(Room).join(Booking).filter(
        and_(
            Booking.check_in <= end_date,
            Booking.check_out >= start_date,
            Booking.status == 'confirmed'
        )
    ).group_by(RoomType.name).all()

    # 6. Nuevos usuarios registrados
    new_users = db.query(User).filter(
        and_(
            User.created_at >= start_date,
            User.created_at <= end_date
        )
    ).count()

    # 7. Tasa de conversión de reservas
    total_searches = db.query(func.count()).select_from(Room).scalar()  # Simplificado
    booking_conversion = (total_bookings / total_searches * 100) if total_searches > 0 else 0

    # 8. Ingresos por tipo de habitación
    revenue_by_type = db.query(
        RoomType.name,
        func.sum(Payment.amount)
    ).select_from(RoomType).join(Room).join(Booking).join(Payment).filter(
        and_(
            Payment.created_at >= start_date,
            Payment.created_at <= end_date,
            Payment.status == 'completed'
        )
    ).group_by(RoomType.name).all()

    # 9. Tiempo promedio entre reserva y check-in
    avg_booking_lead = db.query(
        func.avg(Booking.check_in - Booking.created_at)
    ).filter(Booking.status == 'confirmed').scalar()
    avg_booking_lead = float(avg_booking_lead.days) if avg_booking_lead else 0

    return {
        "occupancy_rate": round(occupancy_rate, 2),
        "total_revenue": round(total_revenue, 2),
        "average_stay_duration": round(avg_stay, 2),
        "cancellation_rate": round(cancellation_rate, 2),
        "room_type_distribution": dict(room_type_dist),
        "new_users": new_users,
        "booking_conversion_rate": round(booking_conversion, 2),
        "revenue_by_room_type": dict(revenue_by_type),
        "average_booking_lead_time": round(avg_booking_lead, 2)
    }

def generate_dashboard(metrics, output_file):
    """Genera un dashboard HTML con las métricas"""
    # Crear figura con subplots
    fig = go.Figure()

    # 1. Tasa de ocupación - Gauge
    fig.add_trace(go.Indicator(
        mode = "gauge+number",
        value = metrics['occupancy_rate'],
        title = {'text': "Tasa de Ocupación (%)"},
        domain = {'row': 0, 'column': 0}
    ))

    # 2. Distribución por tipo de habitación - Pie chart
    if metrics['room_type_distribution']:
        fig.add_trace(go.Pie(
            labels=list(metrics['room_type_distribution'].keys()),
            values=list(metrics['room_type_distribution'].values()),
            name="Distribución por Tipo"
        ))

    # 3. Métricas clave - Tabla
    key_metrics = go.Table(
        header=dict(values=['Métrica', 'Valor']),
        cells=dict(values=[
            ['Ingresos Totales', 'Duración Promedio Estancia', 'Tasa de Cancelación',
             'Nuevos Usuarios', 'Tasa de Conversión', 'Tiempo Promedio Reserva-Check-in'],
            [f"${metrics['total_revenue']}", f"{metrics['average_stay_duration']} días",
             f"{metrics['cancellation_rate']}%", metrics['new_users'],
             f"{metrics['booking_conversion_rate']}%", f"{metrics['average_booking_lead_time']} días"]
        ])
    )
    fig.add_trace(key_metrics)

    # Actualizar layout
    fig.update_layout(
        title_text="Dashboard de Métricas del Hotel",
        showlegend=True,
        grid={'rows': 2, 'columns': 2},
        height=800
    )

    # Guardar como HTML
    fig.write_html(output_file)

def generate_daily_snapshots():
    """Genera 5 snapshots diarios del dashboard"""
    today = datetime.now()
    
    for i in range(5):
        date = today - timedelta(days=i)
        metrics = get_metrics(
            start_date=date - timedelta(days=30),
            end_date=date
        )
        generate_dashboard(
            metrics,
            f"dashboard_dia_{i+1}.html"
        )

if __name__ == "__main__":
    # Generar dashboards
    generate_daily_snapshots()