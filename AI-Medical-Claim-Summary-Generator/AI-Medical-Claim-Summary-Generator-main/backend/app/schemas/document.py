from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.document import DocumentStatus, DocumentType


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    claim_id: str
    original_filename: str
    file_size_bytes: int
    mime_type: str
    page_count: int
    document_type: DocumentType
    status: DocumentStatus
    ocr_confidence: float | None
    error_message: str | None
    created_at: datetime
