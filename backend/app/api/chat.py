import json
import logging
from collections.abc import Iterator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.documents import Document

from app.schemas import ChatRequest
from app.services.retrieval import cited_pages, stream_answer
from app.services.vector_store import search

router = APIRouter()
logger = logging.getLogger(__name__)


def to_line(kind: str, value: object) -> str:
    return json.dumps({"type": kind, "value": value}) + "\n"


def event_stream(question: str, chunks: list[Document]) -> Iterator[str]:
    try:
        for token in stream_answer(question, chunks):
            yield to_line("token", token)
        yield to_line("sources", cited_pages(chunks))
    except Exception:
        logger.exception("Answer generation failed")
        yield to_line("error", "The model request failed. Check the backend logs.")


@router.post("/chat")
def chat(request: ChatRequest):
    try:
        chunks = search(request.question, request.document_id)
    except Exception:
        logger.exception("Retrieval failed")
        raise HTTPException(502, "Search failed. Check the backend logs.")

    if not chunks:
        raise HTTPException(404, "Document not found. Please upload it again.")

    return StreamingResponse(
        event_stream(request.question, chunks),
        media_type="application/x-ndjson",
    )
