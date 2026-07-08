# FastAPI Support System - Poora Project Samjhao (Roman Urdu)

Yeh file sirf is liye hai ke tum project ko achy se samajh sako.
Kon sa folder kis kaam ka hai aur har file andar kya karti hai — sab yahan simple zuban mein likha hai.

---

## Pehle Overall Picture

Yeh project ek **support ticket system** hai.

Simple flow yeh hai:

1. User signup/login karta hai
2. User ticket banata hai (masla likhta hai)
3. Agent login karke ticket dekhta hai
4. Agent reply karta hai aur status badalta hai (open / in_progress / closed)
5. User WebSocket se real-time update dekhta hai
6. Celery background mein email bhejta hai aur reply log karta hai

Socho ke yeh ek chhota sa helpdesk system hai — jaise kisi app mein "Contact Support" hota hai.

---

## Root Folder (Sab se Bahar Wali Files)

```
FastAPI_Support_System/
├── app/                  → Asal code yahan hai (sab kuch)
├── alembic/              → Database tables create/update karne ke liye
├── tests/                → Tests (code sahi chal raha hai ya nahi)
├── venv/                 → Python packages (isko touch mat karo)
├── .env                  → Secret settings (password, database url, etc.)
├── requirements.txt      → Project ke packages list
├── requirements-dev.txt    → Test ke packages
├── pytest.ini            → Test runner ki settings
├── alembic.ini           → Alembic ki settings
├── README.md             → English mein setup guide
└── PROJECT_GUIDE.md      → Yeh file (Roman Urdu guide)
```

### Har root file ka kaam

| File | Kya karti hai |
|------|---------------|
| `.env` | Database password, secret key, token time — yeh secret cheezein yahan hoti hain |
| `requirements.txt` | `pip install` ke liye packages ki list |
| `requirements-dev.txt` | Sirf testing ke packages (pytest, etc.) |
| `pytest.ini` | Tests kaise chalenge — yeh batata hai |
| `alembic.ini` | Alembic ko batata hai migrations kahan hain |
| `README.md` | Project setup English mein |
| `PROJECT_GUIDE.md` | Yeh samjhne wali file |

---

## `app/` Folder — Yahan Asal Kaam Hota Hai

Yeh poora backend yahan hai. FastAPI app yahin se start hoti hai.

```
app/
├── main.py           → App start hoti hai yahan se
├── core/             → Settings, security, login helpers
├── db/               → Database connection
├── models/           → Database tables ka design
├── schemas/          → API request/response ka shape
├── api/              → Routes (URLs) — signup, tickets, websocket
└── celery_app/       → Background tasks (email, logging)
```

---

## `app/main.py` — Entry Point

**Yeh file sab se important hai start karne ke liye.**

Is mein:
- FastAPI app banayi jati hai
- Saare routers connect hote hain (`/auth`, `/tickets`, websocket)
- Rate limiting lagti hai
- `/` par simple health check hai (`{"status": "ok"}`)

Jab tum likhte ho:
```bash
uvicorn app.main:app --reload
```
To yeh file run hoti hai.

**Socho:** `main.py` = building ka main gate jahan se sab andar jata hai.

---

## `app/core/` — Core Settings aur Security

Yeh folder shared cheezein rakhta hai jo poore project mein use hoti hain.

```
core/
├── config.py       → .env se settings load karta hai
├── security.py     → Password hash + JWT token banata hai
├── deps.py         → Login check — kaun user hai, agent hai ya nahi
└── rate_limit.py   → Zyada requests rokne ke liye (SlowAPI)
```

### `config.py`
`.env` file se values leta hai:
- `DATABASE_URL` — PostgreSQL connection
- `SECRET_KEY` — JWT token ke liye
- `REDIS_URL` — rate limit + celery ke liye
- `SMTP_*` — email settings

### `security.py`
Teen kaam:
1. `hash_password()` — password ko database mein safe save karne ke liye
2. `verify_password()` — login par password check
3. `create_access_token()` — login ke baad JWT token banata hai

### `deps.py`
FastAPI dependencies:
- `get_current_user` — token se user nikalta hai (logged in hai ya nahi)
- `get_agent` — check karta hai ke user agent hai ya nahi

**Example:** Agar koi ticket par reply kare to pehle `get_agent` check karega — sirf agent hi reply kar sakta hai.

### `rate_limit.py`
Bohot zyada requests rokta hai:
- Signup: 5 per minute
- Login: 10 per minute
- Ticket create: 20 per minute

---

## `app/db/` — Database Connection

```
db/
└── database.py
```

Sirf ek file hai. Is ka kaam:
- PostgreSQL se connect karna
- `get_db()` function — har API request ko database session deta hai

**Socho:** `database.py` = phone line jo database se connect rakhti hai.

---

## `app/models/` — Database Tables Ka Design

Yeh files batati hain ke database mein tables kaisi dikhengi.

```
models/
├── base.py       → Base class (sab models is se extend hote hain)
├── user.py       → users table
├── ticket.py     → tickets table
├── reply.py      → replies table
└── __init__.py   → Saare models ek jagah import
```

### `user.py` — Users Table
| Column | Matlab |
|--------|--------|
| id | Unique number |
| email | User ka email |
| hashed_password | Encrypted password |
| role | `user` ya `agent` |

### `ticket.py` — Tickets Table
| Column | Matlab |
|--------|--------|
| id | Ticket number |
| title | Masle ka title |
| description | Detail mein masla |
| status | open / in_progress / closed |
| user_id | Kis user ne banaya |
| created_at | Kab bana |
| updated_at | Kab update hua |

### `reply.py` — Replies Table
| Column | Matlab |
|--------|--------|
| id | Reply number |
| message | Agent ne kya likha |
| ticket_id | Kis ticket par |
| user_id | Kis agent ne likha |
| created_at | Kab likha |

**Farq samjho:**
- `models/` = database table ka actual structure
- `schemas/` = API ko data kaise bhejna/lena hai (validation ke sath)

---

## `app/schemas/` — API Data Ka Shape

Jab frontend/API se data aata hai ya jata hai, us ka format yahan define hota hai.

```
schemas/
├── auth.py     → Signup, login, token ke liye
└── ticket.py   → Ticket aur reply ke liye
```

### `auth.py`
- `UserSignup` — signup par kya bhejna hai (email, password, role)
- `UserOut` — signup ke baad kya wapas milega
- `Token` — login ke baad token

### `ticket.py`
- `TicketCreate` — naya ticket banate waqt
- `TicketShort` — ticket ki chhoti list
- `TicketOut` — poora ticket + replies
- `ReplyCreate` — agent reply likhte waqt
- `ReplyOut` — reply ka response
- `TicketStatusUpdate` — status badalte waqt

**Example:**
User ticket banata hai to `TicketCreate` use hota hai.
Database mein save `Ticket` model se hota hai.
Response wapas `TicketShort` se jata hai.

---

## `app/api/` — Routes (URLs / Endpoints)

Yeh folder actual API endpoints rakhta hai — jo URLs tum browser ya Postman mein hit karte ho.

```
api/
├── auth.py        → /auth/signup, /auth/login
├── tickets.py     → /tickets (create, list, reply, status)
└── websocket.py   → /ws/tickets/{id} (real-time)
```

### `auth.py`
| URL | Kaam |
|-----|------|
| POST `/auth/signup` | Naya account banao |
| POST `/auth/login` | Login karo, token lo |

### `tickets.py`
| URL | Kaam |
|-----|------|
| POST `/tickets` | Naya ticket banao (user) |
| GET `/tickets` | Apne tickets dekho |
| GET `/tickets/{id}` | Ek ticket ki detail |
| POST `/tickets/{id}/replies` | Reply karo (agent only) |
| PATCH `/tickets/{id}/status` | Status badlo (agent only) |

Is file mein `find_ticket()` helper bhi hai — ticket database se dhundhne ke liye.

### `websocket.py`
Real-time connection ke liye.

Jab agent reply kare ya status change kare, sab connected users ko turant update milta hai.

Is mein:
- `clients` dict — kaun kaun connected hai
- `broadcast()` — sab ko message bhejna
- `ticket_ws` — WebSocket endpoint

**WebSocket URL:**
```
ws://localhost:8000/ws/tickets/1
```
(1 ki jagah ticket id aayegi)

---

## `app/celery_app/` — Background Kaam

Yeh cheezein background mein chalti hain — user ko wait nahi karna padta.

```
celery_app/
├── celery.py    → Celery setup (Redis se connect)
└── tasks.py     → Background tasks
```

### `celery.py`
Celery app banata hai aur Redis se connect karta hai.

### `tasks.py`
Do tasks:

1. **`send_email`** — jab agent reply kare to user ko email jaye
2. **`log_reply`** — har reply `reply_logs.log` file mein save ho

**Chalane ke liye:**
```bash
celery -A app.celery_app.celery worker --loglevel=info
```

---

## `alembic/` — Database Migrations

Jab tum models change karte ho, database tables bhi update karne padte hain. Alembic yeh kaam karta hai.

```
alembic/
├── env.py                          → Alembic config + models connect
├── script.py.mako                  → Nayi migration ka template
└── versions/
    └── fe439819c898_initial_tables.py   → Pehli migration (users, tickets, replies tables)
```

### Commands
```bash
# Nayi migration banao (jab model change ho)
alembic revision --autogenerate -m "message"

# Database update karo
alembic upgrade head
```

**Socho:** Migration = database ka version control. Code change hua to DB bhi update.

---

## `tests/` — Testing

Code sahi chal raha hai ya nahi — yeh check karta hai.

```
tests/
├── conftest.py      → Test setup (fake database, test users, tokens)
├── test_auth.py     → Signup/login tests
└── test_tickets.py  → Ticket CRUD tests
```

### `conftest.py`
Tests ke liye setup:
- Memory mein SQLite database (asli DB use nahi hoti)
- Test user aur test agent banata hai
- Login token ready rakhta hai

### `test_auth.py`
- Signup kaam karta hai?
- Duplicate email rokta hai?
- Login sahi token deta hai?
- Galat password par error?

### `test_tickets.py`
- User ticket bana sakta hai?
- Sirf apne tickets dikhte hain?
- Agent reply kar sakta hai?
- User reply nahi kar sakta?
- Agent status update kar sakta hai?

**Chalane ke liye:**
```bash
pytest -v
```

---

## Request Ka Poora Flow (Example)

User ticket banata hai to andar kya hota hai:

```
1. User → POST /tickets (token ke sath)
         ↓
2. main.py → tickets router ko bhejta hai
         ↓
3. deps.py → get_current_user token check karta hai
         ↓
4. tickets.py → TicketCreate schema se data validate
         ↓
5. models/ticket.py → database mein save
         ↓
6. schemas/ticket.py → TicketShort response wapas
         ↓
7. User ko JSON response milta hai
```

Agent reply karta hai to:

```
1. Agent → POST /tickets/5/replies
         ↓
2. get_agent check → sirf agent allowed
         ↓
3. Reply database mein save
         ↓
4. websocket broadcast → connected users ko turant update
         ↓
5. Celery tasks → email + log file
```

---

## Kon Si File Kab Padhni Hai?

Agar tum...

| Samajhna chahte ho | Yeh file dekho |
|--------------------|----------------|
| App kaise start hoti hai | `app/main.py` |
| Settings kahan se aati hain | `app/core/config.py` + `.env` |
| Login/signup kaise kaam karta hai | `app/api/auth.py` + `app/core/security.py` |
| Tickets ka logic | `app/api/tickets.py` |
| Database tables | `app/models/` |
| API data format | `app/schemas/` |
| Real-time updates | `app/api/websocket.py` |
| Background email/logging | `app/celery_app/tasks.py` |
| Database tables banana | `alembic/versions/` |
| Tests | `tests/` |

---

## Folders Jo Touch Nahi Karne

| Folder/File | Kyun |
|-------------|------|
| `venv/` | Auto-generated packages — khud mat edit karo |
| `__pycache__/` | Python ki cache — ignore karo |
| `.pytest_cache/` | Test cache — ignore karo |

---

## Short Summary (Yaad Rakhne Ke Liye)

```
main.py       → App start
core/         → Settings + security + login helpers
db/           → Database connection
models/       → Database tables (User, Ticket, Reply)
schemas/      → API data ka format
api/          → URLs / endpoints
celery_app/   → Background email + logging
alembic/      → Database migrations
tests/        → Code testing
.env          → Secret config
```

**Ek line mein:**
> User ticket banata hai → database mein save → agent reply karta hai → WebSocket se user ko turant pata chalta hai → Celery email bhejta hai.

---

Agar kisi ek file ko detail mein samajhna ho to bolo — us file ka alag se example ke sath samjha dunga.
