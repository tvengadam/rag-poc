from io import BytesIO
from uuid import uuid4

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from app.config import settings
from app.services.vector_store import add_chunks


def load_pages(data: bytes, filename: str) -> list[Document]:
    reader = PdfReader(BytesIO(data))
    pages = []

    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append(Document(page_content=text, metadata={"source": filename, "page": number}))

    return pages


def split_pages(pages: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    return splitter.split_documents(pages)


def ingest_pdf(data: bytes, filename: str) -> tuple[str, int]:
    pages = load_pages(data, filename)
    if not pages:
        raise ValueError("No text found. Scanned PDFs are not supported.")

    document_id = uuid4().hex
    chunks = split_pages(pages)
    for chunk in chunks:
        chunk.metadata["document_id"] = document_id

    add_chunks(chunks)
    return document_id, len(chunks)
