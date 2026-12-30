from collections.abc import Iterator
from functools import lru_cache

from langchain_core.documents import Document
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import settings
from app.services.prompts import qa_prompt


@lru_cache
def get_llm() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=settings.chat_model,
        google_api_key=settings.google_api_key,
    )


def format_context(chunks: list[Document]) -> str:
    return "\n\n".join(f"[Page {c.metadata['page']}]\n{c.page_content}" for c in chunks)


def cited_pages(chunks: list[Document]) -> list[int]:
    return sorted({c.metadata["page"] for c in chunks})


def stream_answer(question: str, chunks: list[Document]) -> Iterator[str]:
    chain = qa_prompt | get_llm()
    inputs = {"context": format_context(chunks), "question": question}

    for part in chain.stream(inputs):
        if part.text:
            yield str(part.text)
