# Visitor Management System

Secure visitor management system for government/high-security facilities.

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL 15+ (async via asyncpg)
- **ORM**: SQLAlchemy 2.0
- **Migrations**: Alembic
- **Cache/Queue**: Redis 7+
- **Background Jobs**: ARQ
- **File Storage**: AWS S3
- **Auth**: JWT with device binding

## Project Structure

```
visitor-management/
├── server/
│   ├── app.py              # FastAPI app instance
│   ├── main.py             # App factory (lifespan, middleware)
│   ├── entry.py            # Uvicorn entry point
│   ├── config.py           # Pydantic Settings
│   ├── constants.py        # Shared constants
│   ├── container.py        # Dependency Injection (dependency-injector)
│   ├── exceptions.py       # Base exceptions
│   ├── routes.py           # Route registration
│   │
│   ├── api/                # HTTP interface
│   │   ├── schemas.py      # Base schemas
│   │   ├── exceptions.py   # API exceptions
│   │   ├── root/           # Health checks
│   │   ├── auth/           # Authentication
│   │   ├── visits/         # Visit management
│   │   └── ...
│   │
│   ├── handlers/           # Business logic
│   ├── domain/             # Pydantic domain models
│   ├── models/             # SQLAlchemy ORM models
│   ├── uow/                # Unit of Work + repositories
│   ├── adapters/           # External services (S3, JWT, etc.)
│   └── jobs/               # Background jobs
│
├── alembic/                # Database migrations
├── docker-compose.yml      # PostgreSQL + Redis
├── pyproject.toml          # Dependencies
└── .env.example            # Environment template
```

## Quick Start

### 1. Prerequisites

- Python 3.11+
- Docker Desktop (includes Docker Compose)

### 2. Clone and Setup

```bash
# Clone repository
git clone <repo-url>
cd visitor-management

# Create virtual environment
python3.11 -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Install dependencies
pip install -e ".[dev]"

# Copy environment config
cp .env.example .env
```

### 3. Start Services

```bash
# Start PostgreSQL and Redis
docker compose up -d

# Verify services are running
docker compose ps
```

### 4. Run the Server

```bash
# Option 1: Using entry point
python -m server.entry

# Option 2: Using uvicorn directly
uvicorn server.main:create_app --factory --reload
```

### 5. Access the App

- **API**: http://localhost:8000
- **Health**: http://localhost:8000/health
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Development

### Run Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=server --cov-report=html

# Specific test file
pytest server/tests/unit/test_health.py -v
```

### Code Quality

```bash
# Linting
ruff check server

# Format
ruff format server

# Type checking
mypy server
```

### Database Migrations

```bash
# Create migration (after BE-2)
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Docker Commands

```bash
# Start services
docker compose up -d

# Stop services
docker compose down

# View logs
docker compose logs -f

# Connect to PostgreSQL
docker exec -it vm-postgres psql -U postgres -d visitor_management

# Connect to Redis
docker exec -it vm-redis redis-cli
```

## Environment Variables

See `.env.example` for all configuration options.

### Critical Security Variables

| Variable | Description | Generate With |
|----------|-------------|---------------|
| `JWT_SECRET_KEY` | JWT signing key | `openssl rand -hex 32` |
| `FIELD_ENCRYPTION_KEY` | AES key for PII | `openssl rand -base64 32` |
| `HMAC_SECRET_KEY` | HMAC for ID lookup | `openssl rand -hex 32` |

## API Endpoints

### Health Checks
- `GET /health` - Basic health
- `GET /health/ready` - Readiness (checks DB, Redis)
- `GET /health/live` - Liveness

### API v1 (coming in later tickets)
- `POST /api/v1/auth/login` - Login
- `GET /api/v1/visits` - List visits
- `POST /api/v1/visits` - Create visit
- ... and more

## License

Proprietary - All rights reserved.
