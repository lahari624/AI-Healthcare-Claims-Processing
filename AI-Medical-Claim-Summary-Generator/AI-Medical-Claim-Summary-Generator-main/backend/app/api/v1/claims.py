from __future__ import annotations

import math

from fastapi import APIRouter, BackgroundTasks, File, Query, Response, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

from app.core.database import get_db
from app.core.exceptions import NotFoundError, ValidationAppError
from app.models.claim import ClaimStatus
from app.models.document import Document
from app.schemas.claim import ClaimDetailOut, ClaimListItem, ClaimListResponse, ClaimOut
from app.schemas.document import DocumentOut
from app.services import claim_service, export_service

router = APIRouter(prefix="/claims", tags=["Claims"])

DbSession = AsyncSession


@router.post("/analyze", response_model=ClaimDetailOut, status_code=status.HTTP_201_CREATED)
async def analyze_claim(
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    files: list[UploadFile] = File(...),
    document_types: list[str] | None = Query(default=None),
):
    """
    Upload one or more medical documents (PDF/image). Creates a claim
    record immediately (status=processing) and schedules OCR + AI
    analysis to run in the background. Poll GET /claims/{id} for progress.
    """
    if not files:
        raise ValidationAppError("At least one file must be uploaded")

    claim = await claim_service.create_claim_with_documents(db, files, document_types)
    background_tasks.add_task(claim_service.process_claim_pipeline, claim.id)
    return await claim_service.get_claim(db, claim.id, with_documents=True)


@router.get("", response_model=ClaimListResponse)
async def list_claims(
    db: AsyncSession = Depends(get_db),
    q: str | None = Query(default=None, description="Search patient, hospital, diagnosis, doctor, reference #"),
    status_filter: ClaimStatus | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    claims, total = await claim_service.search_claims(db, query=q, status=status_filter, page=page, page_size=page_size)
    items = [
        ClaimListItem(
            id=c.id,
            reference_number=c.reference_number,
            status=c.status,
            patient_name=c.patient_name,
            hospital_name=c.hospital_name,
            diagnosis=c.diagnosis,
            total_bill_amount=c.total_bill_amount,
            created_at=c.created_at,
            document_count=len(c.documents),
        )
        for c in claims
    ]
    total_pages = math.ceil(total / page_size) if total else 0
    return ClaimListResponse(items=items, total=total, page=page, page_size=page_size, total_pages=total_pages)


@router.get("/{claim_id}", response_model=ClaimDetailOut)
async def get_claim_detail(claim_id: str, db: AsyncSession = Depends(get_db)):
    return await claim_service.get_claim(db, claim_id, with_documents=True)


@router.delete("/{claim_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_claim(claim_id: str, db: AsyncSession = Depends(get_db)):
    await claim_service.delete_claim(db, claim_id)


@router.get("/{claim_id}/export/pdf")
async def export_pdf(claim_id: str, db: AsyncSession = Depends(get_db)):
    claim = await claim_service.get_claim(db, claim_id, with_documents=True)
    pdf_bytes = export_service.export_claim_pdf(claim)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{claim.reference_number}.pdf"'},
    )


@router.get("/{claim_id}/export/json")
async def export_json(claim_id: str, db: AsyncSession = Depends(get_db)):
    claim = await claim_service.get_claim(db, claim_id, with_documents=True)
    data = export_service.export_claim_json(claim)
    return Response(
        content=data,
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="{claim.reference_number}.json"'},
    )


@router.get("/{claim_id}/export/csv")
async def export_csv(claim_id: str, db: AsyncSession = Depends(get_db)):
    claim = await claim_service.get_claim(db, claim_id, with_documents=True)
    data = export_service.export_claim_csv(claim)
    return Response(
        content=data,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{claim.reference_number}.csv"'},
    )


@router.get("/{claim_id}/documents/{document_id}/download")
async def download_document(claim_id: str, document_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()
    if not document or document.claim_id != claim_id:
        raise NotFoundError("Document not found")
    return FileResponse(document.file_path, filename=document.original_filename, media_type=document.mime_type)
