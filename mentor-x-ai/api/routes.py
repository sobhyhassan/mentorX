import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, constr

router = APIRouter()
logger = logging.getLogger("mentor-x-ai.routes")


# ── Models ────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    question: constr(strip_whitespace=True, min_length=1, max_length=1200)


def get_retriever(request: Request):
    retriever = getattr(request.app.state, "retriever", None)
    if retriever is None:
        logger.warning("Retrieval service requested before startup completion")
        raise HTTPException(
            status_code=503,
            detail="Service is not ready. Please try again later.",
        )
    return retriever


# ── Endpoints ─────────────────────────────────────────────────
@router.get("/health")
def health(request: Request):
    return {
        "status": "ok",
        "service": "Mentor-X AI",
        "ready": getattr(request.app.state, "retriever", None) is not None,
    }


@router.post("/chat")
def chat(request: ChatRequest, retriever=Depends(get_retriever)):
    try:
        result = retriever.ask(request.question)
    except Exception:
        logger.exception("Chat request failed")
        raise HTTPException(
            status_code=500,
            detail="Failed to process the chat request.",
        )

    return {
        "question": request.question,
        "answer": result["answer"],
        "sources": result["sources"],
    }