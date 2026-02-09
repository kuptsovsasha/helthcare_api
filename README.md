# Homecare Visit Management API

A Django REST Framework service for managing homecare visits between caregivers and patients.

## Features

- JWT authentication
- Visit scheduling and management
- Duty tracking with completion status
- Caregiver statistics
- Soft delete for completed visits
- Celery tasks for automated status updates
- Swagger/ReDoc API documentation

## Tech Stack

- Django 6.0 + DRF
- Simple JWT for authentication
- Celery + Redis for async tasks
- drf-yasg for Swagger docs
- SQLite (default) / PostgreSQL ready

## Quick Start

- email: admin@example.com
- password: admin

### With Docker

```bash
docker-compose up --build
```

Access:
- API: http://localhost:8000
- Admin: http://localhost:8000/admin (admin@example.com / admin)
- Swagger: http://localhost:8000/swagger

### Local Development

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py create_superuser
python manage.py runserver
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/token/` | Obtain JWT token |
| POST | `/api/token/refresh/` | Refresh token |
| GET | `/api/visits/` | List visits (paginated, filterable) |
| POST | `/api/visits/` | Create visit |
| GET | `/api/visits/{id}/` | Get visit details |
| PUT/PATCH | `/api/visits/{id}/` | Update visit |
| DELETE | `/api/visits/{id}/` | Delete visit |
| GET | `/api/visits/caregivers/{id}/stats/` | Get caregiver stats |

## Project Structure

```
homecare_app/
├── core/           # Settings, URLs, Celery config
│   └── common/     # Shared mixins (TimestampMixin, SoftDeleteMixin)
├── users/          # Custom User model with email auth
└── visits/         # Visit, Duty, DutyResult models + API
```

---

## Migrating to FastAPI

### What Transfers Directly

**Models**: Django ORM models can be replaced with SQLAlchemy models. Field definitions are similar:

```python
# Django
class Visit(models.Model):
    number = models.CharField(max_length=4)
    status = models.CharField(choices=VisitStatus.choices)

# SQLAlchemy
class Visit(Base):
    __tablename__ = "visits"
    number = Column(String(4))
    status = Column(Enum(VisitStatus))
```

**Serializers → Pydantic**: DRF serializers map to Pydantic models:

```python
# DRF Serializer
class VisitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Visit
        fields = ['id', 'number', 'status']

# Pydantic
class VisitSchema(BaseModel):
    id: int
    number: str
    status: VisitStatus

    class Config:
        from_attributes = True
```

**Services**: Business logic in `services.py` transfers with minimal changes.

### Key Replacements

| Django/DRF | FastAPI |
|------------|---------|
| `djangorestframework` | `fastapi` + `uvicorn` |
| `djangorestframework-simplejwt` | `python-jose` + `passlib` |
| `django-filter` | Query params + Depends |
| `drf-yasg` | Built-in OpenAPI (automatic) |
| Django ORM | SQLAlchemy + `databases` or `sqlmodel` |
| Celery | Celery (same) or `arq` |
| `django.contrib.admin` | `sqladmin` or custom |

### Authentication

Replace Simple JWT with `python-jose`:

```python
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import jwt

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return payload
```

### Async Database

Use `databases` or `sqlmodel` for async support:

```python
from sqlmodel import SQLModel, Field, Session
from fastapi import Depends

def get_session():
    with Session(engine) as session:
        yield session

@app.get("/visits/")
async def list_visits(session: Session = Depends(get_session)):
    return session.query(Visit).all()
```

### Migration Steps

1. Set up FastAPI project with `uvicorn`
2. Convert Django models → SQLAlchemy/SQLModel
3. Convert serializers → Pydantic schemas
4. Convert views → FastAPI path operations
5. Replace JWT auth with `python-jose`
6. Keep Celery for background tasks (works with FastAPI)
7. Use `sqladmin` if admin panel needed
