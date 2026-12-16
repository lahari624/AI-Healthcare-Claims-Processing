export type ClaimStatus = "processing" | "completed" | "failed";

export type DocumentType =
  | "hospital_bill"
  | "prescription"
  | "lab_report"
  | "discharge_summary"
  | "other";

export type DocumentStatus = "pending" | "ocr_in_progress" | "ocr_complete" | "ocr_failed";

export interface DocumentOut {
  id: string;
  claim_id: string;
  original_filename: string;
  file_size_bytes: number;
  mime_type: string;
  page_count: number;
  document_type: DocumentType;
  status: DocumentStatus;
  ocr_confidence: number | null;
  error_message: string | null;
  created_at: string;
}

export interface Medicine {
  name: string;
  dosage: string | null;
  frequency: string | null;
}

export interface LabTest {
  test_name: string;
  result: string | null;
  reference_range: string | null;
}

export interface ClaimDetail {
  id: string;
  reference_number: string;
  status: ClaimStatus;
  error_message: string | null;

  patient_name: string | null;
  patient_age: string | null;
  patient_gender: string | null;
  patient_id: string | null;

  hospital_name: string | null;
  doctor_name: string | null;
  insurance_provider: string | null;

  admission_date: string | null;
  discharge_date: string | null;
  diagnosis: string | null;
  treatment_summary: string | null;

  medicines: Medicine[];
  lab_tests: LabTest[];

  total_bill_amount: number | null;
  ai_summary: string | null;

  created_at: string;
  updated_at: string;
  documents: DocumentOut[];
}

export interface ClaimListItem {
  id: string;
  reference_number: string;
  status: ClaimStatus;
  patient_name: string | null;
  hospital_name: string | null;
  diagnosis: string | null;
  total_bill_amount: number | null;
  created_at: string;
  document_count: number;
}

export interface ClaimListResponse {
  items: ClaimListItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export const DOCUMENT_TYPE_LABELS: Record<DocumentType, string> = {
  hospital_bill: "Hospital Bill",
  prescription: "Prescription",
  lab_report: "Lab Report",
  discharge_summary: "Discharge Summary",
  other: "Other",
};
