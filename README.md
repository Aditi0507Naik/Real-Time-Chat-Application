# Real-Time Chat Application

A real-time chat app built with FastAPI, Socket.IO, PostgreSQL, and MongoDB. Users register with mobile number, log in, and exchange instant messages with typing indicators and read receipts.

---

## Tech Stack

- **Backend:** FastAPI + Python 3.10
- **Real-Time:** Socket.IO (WebSockets)
- **User Data:** PostgreSQL (SQLAlchemy async)
- **Messages:** MongoDB (Motor async)
- **Auth:** JWT (python-jose) + bcrypt
- **Containerization:** Docker + Docker Compose

---

## Architecture

```
Client
  |--- HTTP REST  ---> FastAPI (auth, users, messages)
  |--- WebSocket  ---> Socket.IO
                            |
                  PostgreSQL + MongoDB
```

PostgreSQL stores user profiles. MongoDB stores chat messages (flexible schema, high write throughput).

---

## Project Structure

```
chat-app/
├── backend/
│   ├── app/
│   │   ├── api/          # auth.py, users.py, messages.py
│   │   ├── core/         # config.py, security.py, dependencies.py
│   │   ├── db/           # postgres.py, mongo.py
│   │   ├── models/       # user.py, schemas.py
│   │   └── socket/       # events.py (Socket.IO handlers)
│   ├── tests/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## Local Development Setup

Databases run in Docker, backend runs on your machine.

### Step 1 — Clone & start databases

```bash
git clone https://github.com/your-username/chat-app.git
cd chat-app
docker-compose up postgres mongo -d
```

### Step 2 — Setup backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 3 — Configure `.env`

```properties
DATABASE_URL=postgresql+asyncpg://chatuser:chatpass@localhost:5432/chatdb
MONGO_URL=mongodb://localhost:27017
MONGO_DB=chatdb
SECRET_KEY=your-secret-key        # python3 -c "import secrets; print(secrets.token_hex(32))"
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080
```

### Step 4 — Run

```bash
uvicorn main:socket_app --reload --port 8000
```

API docs: `http://localhost:8000/docs`

---

## Production Setup (Full Docker)

Everything runs in Docker — no Python needed on host.

### Step 1 — Configure `.env`

> Use `postgres` and `mongo` as hostnames (Docker service names, not `localhost`)

```properties
DATABASE_URL=postgresql+asyncpg://chatuser:chatpass@postgres:5432/chatdb
MONGO_URL=mongodb://mongo:27017
MONGO_DB=chatdb
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080
```

### Step 2 — Build and run

```bash
docker-compose up --build -d
```

### Step 3 — Stop

```bash
docker-compose down          # stop containers
docker-compose down -v       # stop + delete all data
```

---

## API Reference

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/auth/register` | No | Register with mobile + password |
| POST | `/auth/login` | No | Login, get JWT token |
| GET | `/users/me` | Yes | Current user profile |
| GET | `/users/` | Yes | List all other users |
| GET | `/messages/{user_id}` | Yes | Chat history with a user |

Pass token as: `Authorization: Bearer <token>`

---

## Socket.IO Events

Connect with JWT token:
```javascript
const socket = io("http://localhost:8000", {
  auth: { token: "your_jwt_token" }
});
```

| Direction | Event | Payload |
|---|---|---|
| Client → Server | `send_message` | `{ receiver_id, content }` |
| Client → Server | `typing` | `{ receiver_id }` |
| Client → Server | `stop_typing` | `{ receiver_id }` |
| Client → Server | `mark_read` | `{ sender_id }` |
| Server → Client | `new_message` | `{ id, sender_id, content, timestamp, is_read }` |
| Server → Client | `user_typing` | `{ sender_id }` |
| Server → Client | `messages_read` | `{ by }` |

---

## Running Tests

```bash
cd backend
source venv/bin/activate
pytest tests/ -v
```