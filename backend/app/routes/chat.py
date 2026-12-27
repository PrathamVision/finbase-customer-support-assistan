import logging
from collections import OrderedDict
from fastapi import APIRouter, HTTPException
from ..schemas.chat_schema import ChatRequest, ChatResponse
from ..services import llm_service, retriever

router = APIRouter(prefix="/api")
memory: OrderedDict[str, list] = OrderedDict()  # in-memory, resets on restart

@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    history = memory.get(req.conversation_id, [])
    try:
        query = llm_service.rewrite(req.question, history)
        text, sources, grounded = llm_service.answer(query, retriever.retrieve(query))
    except Exception:
        logging.exception("chat failed")
        raise HTTPException(503, "The assistant is unavailable right now. Please try again shortly.")
    memory[req.conversation_id] = (history + [(query, text)])[-5:]
    memory.move_to_end(req.conversation_id)
    if len(memory) > 500:
        memory.popitem(last=False)
    return {"answer": text, "sources": sources, "grounded": grounded}

@router.delete("/chat/{conversation_id}")
def reset(conversation_id: str):
    memory.pop(conversation_id, None)
    return {"cleared": True}
