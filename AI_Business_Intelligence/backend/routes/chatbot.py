from fastapi import APIRouter, Depends
from backend.schemas.data_schema import ChatIn
from backend.services.auth_service import current_user
from backend.services.data_service import get_frame
from ai.chatbot import ask
router = APIRouter(tags=["chatbot"])

@router.post("/chat")
def chat(b: ChatIn, uid: int = Depends(current_user)):
    try: return ask(get_frame(uid, b.dataset_id), b.question)
    except ValueError as e: return {"status": "rejected", "answer": str(e)}
