# FastAPI Support System

A simple support ticket system. Users create tickets, agents reply to them and update their status.

## Tech Stack

- FastAPI
- PostgreSQL
- SQLAlchemy (async)
- Alembic (database migrations)
- JWT (login/signup)
- WebSocket (real-time updates)
- Celery + Redis (email and logging)
- SlowAPI (rate limiting)

## Setup

### 1. Virtual environment

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. .env file

Create a `.env` file in the project root:

```
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/support_db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 3. Database migration

```bash
alembic upgrade head
```

### 4. Run the server

```bash
uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs

## Celery (optional)

If you want email notifications and reply logging, start Redis first, then:

```bash
celery -A app.celery_app.celery worker --loglevel=info
```

## API Endpoints

### Auth

| Method | URL | Description |
|--------|-----|-------------|
| POST | /auth/signup | Register a new user or agent |
| POST | /auth/login | Login and get a token |

### Tickets

| Method | URL | Description |
|--------|-----|-------------|
| POST | /tickets | Create a new ticket (user) |
| GET | /tickets | List your tickets |
| GET | /tickets/{id} | Get ticket details |
| POST | /tickets/{id}/replies | Add a reply (agent only) |
| PATCH | /tickets/{id}/status | Update status (agent only) |

Ticket status options: `open`, `in_progress`, `closed`

### WebSocket

```
ws://localhost:8000/ws/tickets/{ticket_id}
```

When an agent replies or changes the status, all connected clients get the update in real time.

## Running Tests

```bash
pip install -r requirements-dev.txt
pytest -v
```

## Project Structure

```
app/
├── main.py           # FastAPI app
├── api/              # Routes (auth, tickets, websocket)
├── core/             # Config, security, rate limit
├── models/           # Database models
├── schemas/          # Request/response schemas
├── db/               # Database connection
├── celery_app/       # Background tasks
tests/                # Tests
alembic/              # Migrations
```

## Basic Flow

1. User signs up with `role: "user"`
2. Agent signs up with `role: "agent"`
3. User logs in and gets a token
4. User creates a ticket
5. Agent logs in, replies to the ticket or updates its status
6. User watches real-time updates via WebSocket
