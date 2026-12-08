from fastapi import APIRouter

from app.schemas import ChatRequest, ChatResponse
from app.services import memory, rag
from app.services.booking import handle_booking

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    history = memory.get_history(request.session_id)
    response = handle_booking(request.session_id, request.message, history) or rag.answer(
        request.message, history
    )
    memory.add_turn(request.session_id, request.message, response.answer)
    return response
