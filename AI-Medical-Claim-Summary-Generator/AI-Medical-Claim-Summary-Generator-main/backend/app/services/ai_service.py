"""
AI service — one Gemini 2.5 Flash call per claim that combines the OCR'd
text of every uploaded document (labeled by document type) and returns a
single structured JSON object: patient info, hospital/doctor details,
diagnosis/treatment, medicines, lab tests, billed amount, and a
professional claim summary paragraph.

Using one combined call (rather than per-field or per-document calls) is
both more accurate — the model can cross-reference the bill against the
discharge summary, for example — and more reliable to run end-to-end.
"""
from __future__ import annotations

import json
import logging
import re

# from google import genai
# from google.genai import types as genai_types
from groq import Groq
from app.core.config import settings
from app.core.exceptions import AIExtractionError

logger = logging.getLogger(__name__)

# _client: genai.Client | None = None


# def _get_client() -> genai.Client:
#     global _client
#     if _client is None:
#         if not settings.GEMINI_API_KEY:
#             raise AIExtractionError(
#                 "GEMINI_API_KEY is not configured. Set it in your .env file to enable AI analysis."
#             )
#         _client = genai.Client(api_key=settings.GEMINI_API_KEY)
#     return _client



_client = None


def _get_client():
    global _client

    if _client is None:

        if not settings.GROQ_API_KEY:
            raise AIExtractionError(
                "GROQ_API_KEY is missing."
            )

        _client = Groq(
            api_key=settings.GROQ_API_KEY
        )

    return _client


def _extract_json(raw_text: str) -> dict:
    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```(json)?", "", cleaned).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        raise AIExtractionError(f"Could not parse AI response as JSON: {exc}") from exc


EXTRACTION_PROMPT_TEMPLATE = """You are a medical insurance claims analyst. Below is the OCR-extracted
text of one or more documents submitted for a single medical insurance claim
(hospital bills, prescriptions, lab reports, and/or discharge summaries).

Read all the documents together and return ONLY a single JSON object (no
markdown fences, no explanation) with exactly this structure:

{{
  "patient_name": string or null,
  "patient_age": string or null,
  "patient_gender": string or null,
  "patient_id": string or null,
  "hospital_name": string or null,
  "doctor_name": string or null,
  "insurance_provider": string or null,
  "admission_date": "YYYY-MM-DD" or null,
  "discharge_date": "YYYY-MM-DD" or null,
  "diagnosis": string or null,
  "treatment_summary": string or null,
  "medicines": [{{"name": string, "dosage": string or null, "frequency": string or null}}],
  "lab_tests": [{{"test_name": string, "result": string or null, "reference_range": string or null}}],
  "total_bill_amount": number or null,
  "claim_summary": string
}}

Rules:
- Only include information you can find reasonably clear evidence for in the text below. Use null for anything not found (empty arrays for medicines/lab_tests if none found).
- "claim_summary" must be a concise, professional 4-6 sentence paragraph summarizing the patient, diagnosis, treatment received, and billed amount, written for an insurance claims reviewer. Do not invent facts not present in the source text.
- Normalize dates to YYYY-MM-DD where possible.
- total_bill_amount must be a plain number (no currency symbols or commas).

DOCUMENTS:
---
{documents_text}
---
"""


def analyze_claim(documents: list[dict]) -> dict:
    """
    documents: list of {"document_type": str, "filename": str, "ocr_text": str}
    Returns the parsed structured extraction dict (already validated to have
    the expected top-level keys, with safe defaults for anything missing).
    """
    # if not settings.GEMINI_API_KEY:
    if not settings.GROQ_API_KEY:
        raise AIExtractionError(
            "GEMINI_API_KEY is not configured. Set it in your .env file to enable AI analysis."
        )

    documents_text = "\n\n".join(
        f"=== Document: {d['filename']} (type: {d['document_type']}) ===\n{d['ocr_text'][:8000]}"
        for d in documents
    )
    prompt = EXTRACTION_PROMPT_TEMPLATE.format(documents_text=documents_text[:30000])

    client = _get_client()
    try:
        # response = client.models.generate_content(
        #     model=settings.GEMINI_MODEL,
        #     contents=prompt,
        #     config=genai_types.GenerateContentConfig(
        #         temperature=settings.GEMINI_TEMPERATURE,
        #         max_output_tokens=settings.GEMINI_MAX_OUTPUT_TOKENS,
        #         response_mime_type="application/json",
        #     ),
        # )
        # if not response.candidates:
        #     raise AIExtractionError("Gemini returned no candidates (likely blocked by safety filters)")
        # if not response.text:
        #     raise AIExtractionError("Gemini returned an empty response")
        # raw = response.text
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            temperature=settings.GROQ_TEMPERATURE,
            max_tokens=settings.GROQ_MAX_OUTPUT_TOKENS,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        raw = response.choices[0].message.content
    except AIExtractionError:
        raise
    except Exception as exc:  # noqa: BLE001
        logger.exception("Gemini API call failed")
        raise AIExtractionError(f"AI request failed: {exc}") from exc

    parsed = _extract_json(raw)
    return _normalize_extraction(parsed)


def _normalize_extraction(parsed: dict) -> dict:
    def _str_or_none(v):
        return str(v).strip() if v not in (None, "") else None

    def _num_or_none(v):
        if v in (None, ""):
            return None
        try:
            return float(str(v).replace(",", "").replace("$", "").strip())
        except (ValueError, TypeError):
            return None

    medicines = parsed.get("medicines") or []
    if not isinstance(medicines, list):
        medicines = []
    clean_medicines = []
    for m in medicines:
        if isinstance(m, dict) and m.get("name"):
            clean_medicines.append({
                "name": str(m["name"])[:255],
                "dosage": _str_or_none(m.get("dosage")),
                "frequency": _str_or_none(m.get("frequency")),
            })

    lab_tests = parsed.get("lab_tests") or []
    if not isinstance(lab_tests, list):
        lab_tests = []
    clean_labs = []
    for t in lab_tests:
        if isinstance(t, dict) and t.get("test_name"):
            clean_labs.append({
                "test_name": str(t["test_name"])[:255],
                "result": _str_or_none(t.get("result")),
                "reference_range": _str_or_none(t.get("reference_range")),
            })

    return {
        "patient_name": _str_or_none(parsed.get("patient_name")),
        "patient_age": _str_or_none(parsed.get("patient_age")),
        "patient_gender": _str_or_none(parsed.get("patient_gender")),
        "patient_id": _str_or_none(parsed.get("patient_id")),
        "hospital_name": _str_or_none(parsed.get("hospital_name")),
        "doctor_name": _str_or_none(parsed.get("doctor_name")),
        "insurance_provider": _str_or_none(parsed.get("insurance_provider")),
        "admission_date": _str_or_none(parsed.get("admission_date")),
        "discharge_date": _str_or_none(parsed.get("discharge_date")),
        "diagnosis": _str_or_none(parsed.get("diagnosis")),
        "treatment_summary": _str_or_none(parsed.get("treatment_summary")),
        "medicines": clean_medicines,
        "lab_tests": clean_labs,
        "total_bill_amount": _num_or_none(parsed.get("total_bill_amount")),
        "ai_summary": _str_or_none(parsed.get("claim_summary")) or "AI summary could not be generated.",
    }
