import logging

from fastapi import APIRouter, HTTPException, UploadFile

from app.config import settings
from app.schemas import UploadResponse
from app.services.ingestion import ingest_pdf

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/upload", response_model=UploadResponse)
def upload(file: UploadFile):
    filename = file.filename or ""
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported.")

    data = file.file.read()
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"File is larger than {settings.max_upload_mb} MB.")

    try:
        document_id, chunks = ingest_pdf(data, filename)
    except ValueError as error:
        raise HTTPException(422, str(error))
    except Exception:
        logger.exception("Ingestion failed")
        raise HTTPException(502, "Could not process the file. Check the backend logs.")

    return UploadResponse(document_id=document_id, filename=filename, chunks=chunks)
