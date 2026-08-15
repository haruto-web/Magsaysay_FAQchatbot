"""Document routes"""
import os

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from auth_utils import get_current_user
from database import get_db
from models import Document, User
from schemas import DocumentItem, DocumentListResponse

router = APIRouter(prefix="/api/documents", tags=["documents"])


def _file_size(path: str) -> int:
    try:
        return os.path.getsize(path) if path and os.path.isfile(path) else 0
    except OSError:
        return 0


@router.get("/list", response_model=DocumentListResponse)
def list_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    docs = (
        db.query(Document)
        .filter(Document.is_active.is_(True))
        .order_by(Document.uploaded_at.desc())
        .all()
    )

    items = [
        DocumentItem(
            id=doc.id,
            title=doc.title,
            filename=doc.filename,
            uploaded_at=doc.uploaded_at,
            file_size=_file_size(doc.file_path),
        )
        for doc in docs
    ]
    return DocumentListResponse(success=True, documents=items)


@router.get("/{doc_id}/download")
def download_document(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = (
        db.query(Document)
        .filter(Document.id == doc_id, Document.is_active.is_(True))
        .first()
    )
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    if not doc.file_path or not os.path.isfile(doc.file_path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found on server")

    return FileResponse(
        path=doc.file_path,
        filename=doc.filename,
        media_type="application/pdf",
    )
