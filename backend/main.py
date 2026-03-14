import socketio
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.db.postgres import engine, Base
from app.db.mongo import connect_mongo, close_mongo
from app.api import auth, users, messages
from app.socket.events import sio

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await connect_mongo()
    yield
    # Shutdown
    await close_mongo()

app = FastAPI(title="Real-Time Chat API", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(messages.router)

# Mount Socket.IO
socket_app = socketio.ASGIApp(sio, app)