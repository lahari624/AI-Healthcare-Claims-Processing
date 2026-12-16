from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.claim import ClaimStatus
from app.schemas.document import DocumentOut


class MedicineItem(BaseModel):
    name: str
    dosage: str | None = None
    frequency: str | None = None


class LabTestItem(BaseModel):
    test_name: str
    result: str | None = None
    reference_range: str | None = None


class ClaimOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    reference_number: str
    status: ClaimStatus
    error_message: str | None

    patient_name: str | None
    patient_age: str | None
    patient_gender: str | None
    patient_id: str | None

    hospital_name: str | None
    doctor_name: str | None
    insurance_provider: str | None

    admission_date: str | None
    discharge_date: str | None
    diagnosis: str | None
    treatment_summary: str | None

    medicines: list[dict] | None
    lab_tests: list[dict] | None

    total_bill_amount: float | None
    ai_summary: str | None

    created_at: datetime
    updated_at: datetime


class ClaimDetailOut(ClaimOut):
    documents: list[DocumentOut] = []


class ClaimListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    reference_number: str
    status: ClaimStatus
    patient_name: str | None
    hospital_name: str | None
    diagnosis: str | None
    total_bill_amount: float | None
    created_at: datetime
    document_count: int = 0


class ClaimListResponse(BaseModel):
    items: list[ClaimListItem]
    total: int
    page: int
    page_size: int
    total_pages: int
