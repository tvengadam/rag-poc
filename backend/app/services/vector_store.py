from functools import lru_cache

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.config import settings


@lru_cache
def get_store() -> Chroma:
    embeddings = GoogleGenerativeAIEmbeddings(
        model=settings.embedding_model,
        google_api_key=settings.google_api_key,
    )
    return Chroma(
        collection_name="documents",
        embedding_function=embeddings,
        persist_directory=settings.chroma_dir,
    )


def add_chunks(chunks: list[Document]) -> None:
    get_store().add_documents(chunks)


def search(question: str, document_id: str) -> list[Document]:
    return get_store().similarity_search(
        question,
        k=settings.top_k,
        filter={"document_id": document_id},
    )
