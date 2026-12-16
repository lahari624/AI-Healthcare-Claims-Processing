import { api } from "./api-client";
import type { ClaimDetail, ClaimListResponse, ClaimStatus, DocumentType } from "@/types";

export interface UploadItem {
  file: File;
  documentType: DocumentType;
}

export async function analyzeClaim(items: UploadItem[]): Promise<ClaimDetail> {
  const formData = new FormData();
  items.forEach((item) => formData.append("files", item.file));
  const params = new URLSearchParams();
  items.forEach((item) => params.append("document_types", item.documentType));

  const { data } = await api.post<ClaimDetail>(`/claims/analyze?${params.toString()}`, formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function getClaim(claimId: string): Promise<ClaimDetail> {
  const { data } = await api.get<ClaimDetail>(`/claims/${claimId}`);
  return data;
}

export async function searchClaims(params: {
  q?: string;
  status?: ClaimStatus;
  page?: number;
  page_size?: number;
}): Promise<ClaimListResponse> {
  const { data } = await api.get<ClaimListResponse>("/claims", { params });
  return data;
}

export async function deleteClaim(claimId: string): Promise<void> {
  await api.delete(`/claims/${claimId}`);
}

export function exportPdfUrl(claimId: string): string {
  return `/api/v1/claims/${claimId}/export/pdf`;
}
export function exportJsonUrl(claimId: string): string {
  return `/api/v1/claims/${claimId}/export/json`;
}
export function exportCsvUrl(claimId: string): string {
  return `/api/v1/claims/${claimId}/export/csv`;
}
export function documentDownloadUrl(claimId: string, documentId: string): string {
  return `/api/v1/claims/${claimId}/documents/${documentId}/download`;
}
