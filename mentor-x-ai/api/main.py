import logging

from fastapi import FastAPI
from api.routes import router
from retrieval.retriever import MentorRetriever
from utils.models import warmup_models

logger = logging.getLogger("mentor-x-ai")

app = FastAPI(
    title="Mentor-X AI",
    description="RAG-powered academic document Q&A",
    version="1.0.0",
)


@app.on_event("startup")
async def startup_event() -> None:
    logger.info("Mentor-X AI startup initiated")

    warmup_models()
    app.state.retriever = MentorRetriever()

    logger.info("Mentor-X AI startup complete")


@app.on_event("shutdown")
async def shutdown_event() -> None:
    logger.info("Mentor-X AI shutdown complete")


app.include_router(router)