from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

client: AsyncIOMotorClient = None

async def connect_mongo():
    global client
    client = AsyncIOMotorClient(settings.MONGO_URL)

async def close_mongo():
    client.close()

def get_messages_collection():
    return client[settings.MONGO_DB]["messages"]  