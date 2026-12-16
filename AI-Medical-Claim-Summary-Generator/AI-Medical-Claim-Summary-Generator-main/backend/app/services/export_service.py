from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.claim import Claim


def _claim_to_dict(claim: Claim) -> dict:
    return {
        "reference_number": claim.reference_number,
        "status": claim.status.value,
        "patient_name": claim.patient_name,
        "patient_age": claim.patient_age,
        "patient_gender": claim.patient_gender,
        "patient_id": claim.patient_id,
        "hospital_name": claim.hospital_name,
        "doctor_name": claim.doctor_name,
        "insurance_provider": claim.insurance_provider,
        "admission_date": claim.admission_date,
        "discharge_date": claim.discharge_date,
        "diagnosis": claim.diagnosis,
        "treatment_summary": claim.treatment_summary,
        "medicines": claim.medicines or [],
        "lab_tests": claim.lab_tests or [],
        "total_bill_amount": claim.total_bill_amount,
        "ai_summary": claim.ai_summary,
        "created_at": claim.created_at.isoformat() if claim.created_at else None,
    }


def export_claim_json(claim: Claim) -> bytes:
    return json.dumps(_claim_to_dict(claim), indent=2).encode("utf-8")


def export_claim_csv(claim: Claim) -> bytes:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Field", "Value"])
    data = _claim_to_dict(claim)
    for key, value in data.items():
        if key in ("medicines", "lab_tests"):
            if key == "medicines":
                value = "; ".join(
                    f"{m.get('name','')} ({m.get('dosage') or '—'}, {m.get('frequency') or '—'})" for m in value
                )
            else:
                value = "; ".join(
                    f"{t.get('test_name','')}: {t.get('result') or '—'}" for t in value
                )
        writer.writerow([key.replace("_", " ").title(), value if value is not None else ""])
    return buffer.getvalue().encode("utf-8")


def export_claim_pdf(claim: Claim) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title", parent=styles["Title"], fontSize=18, spaceAfter=4)
    heading_style = ParagraphStyle("Heading", parent=styles["Heading2"], spaceBefore=14, spaceAfter=6)
    body_style = styles["BodyText"]

    elements = [
        Paragraph("ClaimScan AI — Medical Claim Report", title_style),
        Paragraph(f"Reference: {claim.reference_number}", styles["Heading3"]),
        Paragraph(f"Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}", body_style),
        Spacer(1, 0.4 * cm),
    ]

    def kv_table(rows):
        t = Table(rows, colWidths=[5 * cm, 10.5 * cm])
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F1F5F9")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        return t

    elements.append(Paragraph("Patient Information", heading_style))
    elements.append(kv_table([
        ["Patient Name", claim.patient_name or "—"],
        ["Age", claim.patient_age or "—"],
        ["Gender", claim.patient_gender or "—"],
        ["Patient ID", claim.patient_id or "—"],
    ]))

    elements.append(Paragraph("Hospital & Provider Details", heading_style))
    elements.append(kv_table([
        ["Hospital", claim.hospital_name or "—"],
        ["Doctor", claim.doctor_name or "—"],
        ["Insurance Provider", claim.insurance_provider or "—"],
        ["Admission Date", claim.admission_date or "—"],
        ["Discharge Date", claim.discharge_date or "—"],
    ]))

    elements.append(Paragraph("Diagnosis & Treatment", heading_style))
    elements.append(Paragraph(f"<b>Diagnosis:</b> {claim.diagnosis or '—'}", body_style))
    elements.append(Paragraph(f"<b>Treatment:</b> {claim.treatment_summary or '—'}", body_style))

    if claim.medicines:
        elements.append(Paragraph("Medicines", heading_style))
        rows = [["Name", "Dosage", "Frequency"]] + [
            [m.get("name", ""), m.get("dosage") or "—", m.get("frequency") or "—"] for m in claim.medicines
        ]
        med_table = Table(rows, colWidths=[6 * cm, 4.5 * cm, 5 * cm])
        med_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ]))
        elements.append(med_table)

    if claim.lab_tests:
        elements.append(Paragraph("Lab Tests", heading_style))
        rows = [["Test", "Result", "Reference Range"]] + [
            [t.get("test_name", ""), t.get("result") or "—", t.get("reference_range") or "—"] for t in claim.lab_tests
        ]
        lab_table = Table(rows, colWidths=[6 * cm, 4.5 * cm, 5 * cm])
        lab_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ]))
        elements.append(lab_table)

    elements.append(Paragraph("Billing", heading_style))
    amount_str = f"{claim.total_bill_amount:,.2f}" if claim.total_bill_amount is not None else "—"
    elements.append(Paragraph(f"<b>Total Billed Amount:</b> {amount_str}", body_style))

    if claim.ai_summary:
        elements.append(Paragraph("AI-Generated Claim Summary", heading_style))
        elements.append(Paragraph(claim.ai_summary, body_style))

    if claim.documents:
        elements.append(Paragraph("Source Documents", heading_style))
        rows = [["Filename", "Type", "OCR Confidence"]] + [
            [
                d.original_filename,
                d.document_type.value.replace("_", " ").title(),
                f"{d.ocr_confidence * 100:.0f}%" if d.ocr_confidence is not None else "—",
            ]
            for d in claim.documents
        ]
        doc_table = Table(rows, colWidths=[7 * cm, 4.5 * cm, 4 * cm])
        doc_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ]))
        elements.append(doc_table)

    doc.build(elements)
    return buffer.getvalue()
