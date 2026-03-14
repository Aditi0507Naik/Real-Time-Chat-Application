import socketio
from datetime import datetime
from app.db.mongo import get_messages_collection
from app.core.security import decode_token

sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")

online_users: dict = {}

@sio.event
async def connect(sid, environ, auth):
    token = (auth or {}).get("token")
    try:
        user_id = decode_token(token)
        online_users[user_id] = sid
        await sio.save_session(sid, {"user_id": user_id})
        print(f"✅ {user_id} connected")
    except Exception as e:
        print(f"❌ Connect failed: {e}")
        await sio.disconnect(sid)

@sio.event
async def disconnect(sid):
    session = await sio.get_session(sid)
    user_id = session.get("user_id")
    if user_id and online_users.get(user_id) == sid:
        del online_users[user_id]
    print(f"❌ {user_id} disconnected")

@sio.event
async def send_message(sid, data):
    session = await sio.get_session(sid)
    sender_id = session.get("user_id")

    now = datetime.utcnow()

    msg = {
        "sender_id": sender_id,
        "receiver_id": data["receiver_id"],
        "content": data["content"],
        "timestamp": now,
        "is_read": False
    }

    col = get_messages_collection()
    result = await col.insert_one(msg)  # ← async motor call

    # JSON serializable version
    msg_out = {
        "id": str(result.inserted_id),
        "sender_id": sender_id,
        "receiver_id": data["receiver_id"],
        "content": data["content"],
        "timestamp": now.isoformat(),
        "is_read": False
    }

    receiver_sid = online_users.get(data["receiver_id"])
    if receiver_sid:
        await sio.emit("new_message", msg_out, to=receiver_sid)
        print(f"📩 Message delivered to {data['receiver_id']}")
    else:
        print(f"⚠️ Receiver offline: {data['receiver_id']}")

    await sio.emit("message_sent", msg_out, to=sid)

@sio.event
async def typing(sid, data):
    session = await sio.get_session(sid)
    sender_id = session.get("user_id")
    receiver_sid = online_users.get(data["receiver_id"])
    if receiver_sid:
        await sio.emit("user_typing", {"sender_id": sender_id}, to=receiver_sid)

@sio.event
async def stop_typing(sid, data):
    session = await sio.get_session(sid)
    sender_id = session.get("user_id")
    receiver_sid = online_users.get(data["receiver_id"])
    if receiver_sid:
        await sio.emit("user_stop_typing", {"sender_id": sender_id}, to=receiver_sid)

@sio.event
async def mark_read(sid, data):
    session = await sio.get_session(sid)
    reader_id = session.get("user_id")
    col = get_messages_collection()

    await col.update_many(
        {"sender_id": data["sender_id"], "receiver_id": reader_id, "is_read": False},
        {"$set": {"is_read": True}}
    )

    sender_sid = online_users.get(data["sender_id"])
    if sender_sid:
        await sio.emit("messages_read", {"by": reader_id}, to=sender_sid)