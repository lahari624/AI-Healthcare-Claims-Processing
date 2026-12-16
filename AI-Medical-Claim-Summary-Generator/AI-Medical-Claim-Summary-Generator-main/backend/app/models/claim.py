from __future__ import annotations

import enum
import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Enum, Float, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ClaimStatus(str, enum.Enum):
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Claim(Base):
    __tablename__ = "claims"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    reference_number: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)

    status: Mapped[ClaimStatus] = mapped_column(
        Enum(ClaimStatus, name="claim_status"), default=ClaimStatus.PROCESSING, nullable=False, index=True
    )
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # --- Patient information ---
    patient_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    patient_age: Mapped[str | None] = mapped_column(String(32), nullable=True)
    patient_gender: Mapped[str | None] = mapped_column(String(32), nullable=True)
    patient_id: Mapped[str | None] = mapped_column(String(128), nullable=True)

    # --- Hospital / provider details ---
    hospital_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    doctor_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    insurance_provider: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # --- Clinical details ---
    admission_date: Mapped[str | None] = mapped_column(String(32), nullable=True)
    discharge_date: Mapped[str | None] = mapped_column(String(32), nullable=True)
    diagnosis: Mapped[str | None] = mapped_column(Text, nullable=True)
    treatment_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    # --- Structured lists (stored as JSON) ---
    medicines: Mapped[list | None] = mapped_column(JSON, nullable=True, default=list)
    lab_tests: Mapped[list | None] = mapped_column(JSON, nullable=True, default=list)

    # --- Financial ---
    total_bill_amount: Mapped[float | None] = mapped_column(Float, nullable=True)

    # --- AI output ---
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    documents: Mapped[list["Document"]] = relationship(
        "Document", back_populates="claim", cascade="all, delete-orphan", order_by="Document.created_at"
    )

    def __repr__(self) -> str:
        return f"<Claim {self.reference_number}>"
