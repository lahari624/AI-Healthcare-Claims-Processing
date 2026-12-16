from __future__ import annotations

from unittest.mock import patch

import pytest

from app.services.ocr_service import OCRResult


FAKE_OCR_TEXT = "Patient: John Doe\nHospital: City Care Hospital\nDiagnosis: Acute Bronchitis\nAmount: 4500"

FAKE_AI_RESULT = {
    "patient_name": "John Doe",
    "patient_age": "34",
    "patient_gender": "Male",
    "patient_id": "PT-9981",
    "hospital_name": "City Care Hospital",
    "doctor_name": "Dr. Smith",
    "insurance_provider": "Acme Health",
    "admission_date": "2026-06-01",
    "discharge_date": "2026-06-03",
    "diagnosis": "Acute Bronchitis",
    "treatment_summary": "Patient was administered antibiotics and nebulization.",
    "medicines": [{"name": "Azithromycin", "dosage": "500mg", "frequency": "Once daily"}],
    "lab_tests": [{"test_name": "CBC", "result": "Normal", "reference_range": "N/A"}],
    "total_bill_amount": 4500.0,
    "ai_summary": "John Doe was treated for acute bronchitis at City Care Hospital with a total billed amount of 4500.",
}


@pytest.mark.asyncio
class TestClaimAnalysisFlow:
    async def test_health_check(self, client):
        resp = await client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    async def test_analyze_rejects_empty_upload(self, client):
        resp = await client.post("/api/v1/claims/analyze", files=[])
        assert resp.status_code in (400, 422)

    async def test_full_pipeline_success(self, client, sample_pdf_bytes):
        with patch("app.services.claim_service.ocr_service.run_ocr") as mock_ocr, \
             patch("app.services.claim_service.ai_service.analyze_claim") as mock_ai:
            mock_ocr.return_value = OCRResult(text=FAKE_OCR_TEXT, confidence=0.92, page_count=1)
            mock_ai.return_value = FAKE_AI_RESULT

            resp = await client.post(
                "/api/v1/claims/analyze",
                files=[("files", ("bill.pdf", sample_pdf_bytes, "application/pdf"))],
            )
            assert resp.status_code == 201
            data = resp.json()
            claim_id = data["id"]
            assert data["reference_number"].startswith("CLM-")

            # Background task should have completed synchronously under ASGITransport
            detail_resp = await client.get(f"/api/v1/claims/{claim_id}")
            assert detail_resp.status_code == 200
            detail = detail_resp.json()
            assert detail["status"] == "completed"
            assert detail["patient_name"] == "John Doe"
            assert detail["hospital_name"] == "City Care Hospital"
            assert detail["total_bill_amount"] == 4500.0
            assert len(detail["medicines"]) == 1
            assert detail["medicines"][0]["name"] == "Azithromycin"
            assert len(detail["documents"]) == 1
            assert detail["documents"][0]["status"] == "ocr_complete"

    async def test_pipeline_marks_claim_failed_when_ocr_fails_for_all_docs(self, client, sample_pdf_bytes):
        with patch("app.services.claim_service.ocr_service.run_ocr") as mock_ocr:
            mock_ocr.side_effect = Exception("simulated OCR failure")

            resp = await client.post(
                "/api/v1/claims/analyze",
                files=[("files", ("bad.pdf", sample_pdf_bytes, "application/pdf"))],
            )
            claim_id = resp.json()["id"]

            detail_resp = await client.get(f"/api/v1/claims/{claim_id}")
            detail = detail_resp.json()
            assert detail["status"] == "failed"
            assert detail["error_message"] is not None

    async def test_get_nonexistent_claim_returns_404(self, client):
        resp = await client.get("/api/v1/claims/does-not-exist")
        assert resp.status_code == 404

    async def test_search_and_list(self, client, sample_pdf_bytes):
        with patch("app.services.claim_service.ocr_service.run_ocr") as mock_ocr, \
             patch("app.services.claim_service.ai_service.analyze_claim") as mock_ai:
            mock_ocr.return_value = OCRResult(text=FAKE_OCR_TEXT, confidence=0.9, page_count=1)
            mock_ai.return_value = FAKE_AI_RESULT

            await client.post(
                "/api/v1/claims/analyze",
                files=[("files", ("bill2.pdf", sample_pdf_bytes, "application/pdf"))],
            )

        list_resp = await client.get("/api/v1/claims", params={"q": "John"})
        assert list_resp.status_code == 200
        body = list_resp.json()
        assert body["total"] >= 1
        assert any(item["patient_name"] == "John Doe" for item in body["items"])

        no_match_resp = await client.get("/api/v1/claims", params={"q": "NoSuchPatientXYZ"})
        assert no_match_resp.json()["total"] == 0

    async def test_export_endpoints(self, client, sample_pdf_bytes):
        with patch("app.services.claim_service.ocr_service.run_ocr") as mock_ocr, \
             patch("app.services.claim_service.ai_service.analyze_claim") as mock_ai:
            mock_ocr.return_value = OCRResult(text=FAKE_OCR_TEXT, confidence=0.9, page_count=1)
            mock_ai.return_value = FAKE_AI_RESULT

            resp = await client.post(
                "/api/v1/claims/analyze",
                files=[("files", ("bill3.pdf", sample_pdf_bytes, "application/pdf"))],
            )
            claim_id = resp.json()["id"]

        pdf_resp = await client.get(f"/api/v1/claims/{claim_id}/export/pdf")
        assert pdf_resp.status_code == 200
        assert pdf_resp.content.startswith(b"%PDF")

        json_resp = await client.get(f"/api/v1/claims/{claim_id}/export/json")
        assert json_resp.status_code == 200
        assert json_resp.json()["patient_name"] == "John Doe"

        csv_resp = await client.get(f"/api/v1/claims/{claim_id}/export/csv")
        assert csv_resp.status_code == 200
        assert b"Patient Name" in csv_resp.content

    async def test_delete_claim(self, client, sample_pdf_bytes):
        with patch("app.services.claim_service.ocr_service.run_ocr") as mock_ocr, \
             patch("app.services.claim_service.ai_service.analyze_claim") as mock_ai:
            mock_ocr.return_value = OCRResult(text=FAKE_OCR_TEXT, confidence=0.9, page_count=1)
            mock_ai.return_value = FAKE_AI_RESULT

            resp = await client.post(
                "/api/v1/claims/analyze",
                files=[("files", ("bill4.pdf", sample_pdf_bytes, "application/pdf"))],
            )
            claim_id = resp.json()["id"]

        del_resp = await client.delete(f"/api/v1/claims/{claim_id}")
        assert del_resp.status_code == 204

        get_resp = await client.get(f"/api/v1/claims/{claim_id}")
        assert get_resp.status_code == 404

    async def test_rejects_unsupported_file_type(self, client):
        resp = await client.post(
            "/api/v1/claims/analyze",
            files=[("files", ("malware.exe", b"not a real file", "application/octet-stream"))],
        )
        # File type validation happens synchronously during upload, so an
        # unsupported extension is rejected immediately with a clear error
        # rather than silently creating a claim that fails later.
        assert resp.status_code == 415
        assert "not supported" in resp.json()["detail"].lower()
