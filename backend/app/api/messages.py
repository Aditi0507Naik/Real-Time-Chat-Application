from fastapi import APIRouter, Depends
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.schemas import MessageOut
from app.db.mongo import get_messages_collection
from typing import List

router = APIRouter(prefix="/messages", tags=["messages"])

@router.get("/{other_user_id}", response_model=List[MessageOut])
async def get_chat_history(
    other_user_id: str,
    current_user: User = Depends(get_current_user)
):
    col = get_messages_collection()
    me = str(current_user.id)
    cursor = col.find({
        "$or": [
            {"sender_id": me, "receiver_id": other_user_id},
            {"sender_id": other_user_id, "receiver_id": me}
        ]
    }).sort("timestamp", 1)
    
    messages = []
    async for doc in cursor:
        doc["id"] = str(doc["_id"])
        messages.append(MessageOut(**doc))
    return messages