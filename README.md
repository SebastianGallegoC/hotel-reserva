# Sistema de Reservas de Hotel

Este proyecto implementa una API REST para un sistema de reservas de hotel utilizando FastAPI y SQLAlchemy.

## Características

- 🔐 Autenticación de usuarios con JWT
- 🏨 Gestión de habitaciones y tipos
- 🔍 Búsqueda de habitaciones disponibles
- 📅 Sistema de reservas con validaciones
- 💳 Simulación de pagos
- 📊 Sistema de métricas y dashboards
- 🧪 Tests automatizados

## Requisitos

- Python 3.11+
- SQLite

## Instalación

1. Clonar el repositorio:

```bash
git clone https://github.com/tu-usuario/hotel-reservas.git
cd hotel-reservas
```

2. Crear y activar entorno virtual:

```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows
source .venv/bin/activate      # Linux/Mac
```

3. Instalar dependencias:

```bash
pip install -r requirements.txt
```

## Configuración

1. La base de datos SQLite se crea automáticamente al iniciar la aplicación
2. Para cargar datos de prueba:

```bash
python seed_runner.py
```

## Ejecución

1. Iniciar el servidor:

```bash
uvicorn app.main:app --reload
```

2. Acceder a la documentación:

- OpenAPI (Swagger): http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Estructura del Proyecto

```
hotel-reservas/
├── app/
│   ├── routers/           # Endpoints de la API
│   ├── services/          # Lógica de negocio
│   ├── models.py          # Modelos SQLAlchemy
│   ├── schemas.py         # Esquemas Pydantic
│   ├── database.py        # Configuración BD
│   └── auth.py           # Autenticación
├── tests/                 # Tests automáticos
├── sistema_metricas.py    # Sistema de métricas
└── requirements.txt       # Dependencias
```

## API Endpoints

### Usuarios

- `POST /api/users/register` - Registro de usuario
- `POST /api/users/login` - Login (obtener token JWT)

### Habitaciones

- `GET /api/rooms/search` - Buscar habitaciones disponibles
- `GET /api/rooms/{id}` - Obtener detalles de habitación

### Reservas

- `POST /api/bookings` - Crear reserva
- `GET /api/bookings/my-bookings` - Listar mis reservas

### Pagos

- `POST /api/payments` - Simular pago de reserva

## Métricas Disponibles

El sistema incluye las siguientes métricas:

1. Tasa de ocupación
2. Ingresos totales
3. Duración promedio de estancia
4. Tasa de cancelación
5. Distribución por tipo de habitación
6. Nuevos usuarios registrados
7. Tasa de conversión de reservas
8. Ingresos por tipo de habitación
9. Tiempo promedio entre reserva y check-in

Para generar los dashboards:

```bash
python sistema_metricas.py
```

## Tests

Para ejecutar los tests:

```bash
pytest tests/ -v
```

## Documentos Generados

- `hotel_reservas.db`: Base de datos SQLite con datos de prueba
- `dashboard_dia_[1-5].html`: Snapshots diarios del dashboard de métricas

## Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.
