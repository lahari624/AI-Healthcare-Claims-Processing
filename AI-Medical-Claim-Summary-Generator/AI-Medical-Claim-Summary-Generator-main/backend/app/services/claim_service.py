from __future__ import annotations

import logging
import math
from datetime import datetime, date

from fastapi import UploadFile
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import AsyncSessionLocal
from app.core.exceptions import NotFoundError
from app.models.claim import Claim, ClaimStatus
from app.models.document import Document, DocumentStatus, DocumentType
from app.services import ai_service, ocr_service
from app.services.file_storage import delete_file, save_upload

logger = logging.getLogger(__name__)


def _guess_document_type(filename: str) -> DocumentType:
    lower = filename.lower()
    if "bill" in lower or "invoice" in lower:
        return DocumentType.HOSPITAL_BILL
    if "prescription" in lower or "rx" in lower:
        return DocumentType.PRESCRIPTION
    if "lab" in lower or "report" in lower:
        return DocumentType.LAB_REPORT
    if "discharge" in lower:
        return DocumentType.DISCHARGE_SUMMARY
    return DocumentType.OTHER


async def _next_reference_number(db: AsyncSession) -> str:
    year = date.today().year
    result = await db.execute(
        select(func.count()).select_from(Claim).where(Claim.reference_number.like(f"CLM-{year}-%"))
    )
    count = result.scalar_one()
    return f"CLM-{year}-{count + 1:05d}"


async def create_claim_with_documents(
    db: AsyncSession, files: list[UploadFile], document_types: list[str] | None = None
) -> Claim:
    reference_number = await _next_reference_number(db)
    claim = Claim(reference_number=reference_number, status=ClaimStatus.PROCESSING)
    db.add(claim)
    await db.flush()

    for idx, upload in enumerate(files):
        stored_filename, file_path, size = await save_upload(claim.id, upload)
        doc_type_str = document_types[idx] if document_types and idx < len(document_types) else None
        try:
            doc_type = DocumentType(doc_type_str) if doc_type_str else _guess_document_type(upload.filename or "")
        except ValueError:
            doc_type = _guess_document_type(upload.filename or "")

        document = Document(
            claim_id=claim.id,
            original_filename=upload.filename or stored_filename,
            stored_filename=stored_filename,
            file_path=file_path,
            file_size_bytes=size,
            mime_type=upload.content_type or "application/octet-stream",
            document_type=doc_type,
            status=DocumentStatus.PENDING,
        )
        db.add(document)

    await db.commit()
    await db.refresh(claim)
    return claim


async def process_claim_pipeline(claim_id: str) -> None:
    """
    Runs OCR on every document, then a single AI extraction call over all
    combined text, and persists the results. Designed to run as a
    background task — uses its own DB session since the request-scoped
    session will already be closed by the time this executes.
    """
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Claim).where(Claim.id == claim_id).options(selectinload(Claim.documents))
        )
        claim = result.scalar_one_or_none()
        if not claim:
            logger.error("process_claim_pipeline: claim %s not found", claim_id)
            return

        try:
            for document in claim.documents:
                document.status = DocumentStatus.OCR_IN_PROGRESS
                await db.commit()
                try:
                    ocr_result = ocr_service.run_ocr(document.file_path)
                    document.ocr_text = ocr_result.text
                    document.ocr_confidence = ocr_result.confidence
                    document.page_count = ocr_result.page_count
                    document.status = DocumentStatus.OCR_COMPLETE
                    document.error_message = None
                except Exception as exc:  # noqa: BLE001
                    logger.exception("OCR failed for document %s", document.id)
                    document.status = DocumentStatus.OCR_FAILED
                    document.error_message = str(exc)
                await db.commit()

            ocr_docs = [d for d in claim.documents if d.status == DocumentStatus.OCR_COMPLETE and d.ocr_text]
            if not ocr_docs:
                claim.status = ClaimStatus.FAILED
                claim.error_message = "OCR failed for all uploaded documents; no text could be extracted."
                await db.commit()
                return

            analysis_input = [
                {"document_type": d.document_type.value, "filename": d.original_filename, "ocr_text": d.ocr_text}
                for d in ocr_docs
            ]
            extracted = ai_service.analyze_claim(analysis_input)

            for field, value in extracted.items():
                setattr(claim, field, value)
            claim.status = ClaimStatus.COMPLETED
            claim.error_message = None
            await db.commit()

        except Exception as exc:  # noqa: BLE001
            logger.exception("Claim processing pipeline failed for claim %s", claim_id)
            claim.status = ClaimStatus.FAILED
            claim.error_message = str(exc)
            await db.commit()


async def get_claim(db: AsyncSession, claim_id: str, with_documents: bool = True) -> Claim:
    stmt = select(Claim).where(Claim.id == claim_id)
    if with_documents:
        stmt = stmt.options(selectinload(Claim.documents))
    result = await db.execute(stmt)
    claim = result.scalar_one_or_none()
    if not claim:
        raise NotFoundError(f"Claim {claim_id} not found")
    return claim


async def delete_claim(db: AsyncSession, claim_id: str) -> None:
    claim = await get_claim(db, claim_id, with_documents=True)
    for doc in claim.documents:
        delete_file(doc.file_path)
    await db.delete(claim)
    await db.commit()


async def search_claims(
    db: AsyncSession,
    *,
    query: str | None = None,
    status: ClaimStatus | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[Claim], int]:
    stmt = select(Claim)
    if query:
        like = f"%{query}%"
        stmt = stmt.where(
            or_(
                Claim.reference_number.ilike(like),
                Claim.patient_name.ilike(like),
                Claim.hospital_name.ilike(like),
                Claim.diagnosis.ilike(like),
                Claim.doctor_name.ilike(like),
            )
        )
    if status:
        stmt = stmt.where(Claim.status == status)

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar_one()

    stmt = stmt.order_by(Claim.created_at.desc()).options(selectinload(Claim.documents))
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    claims = list(result.scalars().unique().all())
    return claims, total
