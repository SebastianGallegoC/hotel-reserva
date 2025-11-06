from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import users, rooms, bookings, payments
from app.database import init_db

app = FastAPI(title="Hotel Reservas", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

# Registrar routers
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(rooms.router, prefix="/api/rooms", tags=["rooms"])
app.include_router(bookings.router, prefix="/api/bookings", tags=["bookings"])
app.include_router(payments.router, prefix="/api/payments", tags=["payments"])

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/")
def read_root():
    return {
        "message": "Bienvenido a la API de Hotel Reservas",
        "version": "0.1.0",
        "endpoints": {
            "documentación": "/docs",
            "usuarios": "/api/users",
            "habitaciones": "/api/rooms",
            "reservas": "/api/bookings",
            "pagos": "/api/payments"
        }
    }

@app.get("/health")
def health():
    return {"status": "ok"}
