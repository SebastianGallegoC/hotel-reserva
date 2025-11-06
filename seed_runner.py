from app.database import SessionLocal, init_db
from app.services.seed import seed

if __name__ == "__main__":
    init_db()
    db = SessionLocal()
    try:
        seed(db)
        print("Datos de ejemplo cargados.")
    finally:
        db.close()
