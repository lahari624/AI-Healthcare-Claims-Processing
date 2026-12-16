import { Link, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { format } from "date-fns";
import { AlertTriangle, ArrowLeft, Download, FileText, Loader2 } from "lucide-react";
import { getClaim, exportCsvUrl, exportJsonUrl, exportPdfUrl, documentDownloadUrl } from "@/lib/api-claims";
import { StatusBadge } from "@/components/StatusBadge";
import { DOCUMENT_TYPE_LABELS } from "@/types";

function formatCurrency(amount: number | null): string {
  if (amount === null) return "—";
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(amount);
}

function InfoRow({ label, value }: { label: string; value: string | null }) {
  return (
    <div className="flex justify-between py-2.5 border-b border-line last:border-0 text-sm">
      <span className="text-ink-soft">{label}</span>
      <span className="text-ink font-medium text-right">{value || "—"}</span>
    </div>
  );
}

export function ClaimDetailPage() {
  const { claimId } = useParams<{ claimId: string }>();

  const { data: claim, isLoading } = useQuery({
    queryKey: ["claim", claimId],
    queryFn: () => getClaim(claimId!),
    enabled: !!claimId,
    refetchInterval: (query) => (query.state.data?.status === "processing" ? 2500 : false),
  });

  if (isLoading || !claim) {
    return <div className="max-w-4xl mx-auto px-6 py-16 text-center text-ink-faint">Loading claim…</div>;
  }

  return (
    <div className="max-w-4xl mx-auto px-6 py-10">
      <Link to="/claims" className="inline-flex items-center gap-1.5 text-sm text-ink-soft hover:text-jade-dark mb-4">
        <ArrowLeft className="h-4 w-4" /> Back to all claims
      </Link>

      <header className="flex flex-wrap items-start justify-between gap-4 mb-8">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="font-display text-2xl font-semibold text-ink tracking-tight ledger-number">
              {claim.reference_number}
            </h1>
            <StatusBadge status={claim.status} />
          </div>
          <p className="text-sm text-ink-soft mt-1">
            Submitted {format(new Date(claim.created_at), "MMM d, yyyy 'at' h:mm a")}
          </p>
        </div>
        {claim.status === "completed" && (
          <div className="flex items-center gap-2">
            <a href={exportPdfUrl(claim.id)} className="btn-secondary"><Download className="h-4 w-4" /> PDF</a>
            <a href={exportJsonUrl(claim.id)} className="btn-secondary"><Download className="h-4 w-4" /> JSON</a>
            <a href={exportCsvUrl(claim.id)} className="btn-secondary"><Download className="h-4 w-4" /> CSV</a>
          </div>
        )}
      </header>

      {claim.status === "processing" && (
        <div className="card p-8 text-center mb-6">
          <Loader2 className="h-8 w-8 mx-auto text-jade animate-spin mb-3" />
          <p className="font-medium text-ink">Analyzing your documents…</p>
          <p className="text-sm text-ink-faint mt-1">
            Running OCR and AI extraction. This page will update automatically — usually takes 15–60 seconds.
          </p>
        </div>
      )}

      {claim.status === "failed" && (
        <div className="card p-6 mb-6 border-rose/30 bg-rose-tint/40">
          <div className="flex items-start gap-3">
            <AlertTriangle className="h-5 w-5 text-rose shrink-0 mt-0.5" />
            <div>
              <p className="font-medium text-ink">We couldn't process this claim</p>
              <p className="text-sm text-ink-soft mt-1">
                {claim.error_message || "An unknown error occurred during analysis."}
              </p>
            </div>
          </div>
        </div>
      )}

      {claim.status === "completed" && (
        <div className="space-y-6">
          {claim.ai_summary && (
            <div className="card p-6">
              <h2 className="font-display text-lg font-semibold text-ink mb-2">AI Claim Summary</h2>
              <p className="text-sm text-ink leading-relaxed">{claim.ai_summary}</p>
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="card p-6">
              <h2 className="font-display text-lg font-semibold text-ink mb-3">Patient Information</h2>
              <InfoRow label="Name" value={claim.patient_name} />
              <InfoRow label="Age" value={claim.patient_age} />
              <InfoRow label="Gender" value={claim.patient_gender} />
              <InfoRow label="Patient ID" value={claim.patient_id} />
            </div>

            <div className="card p-6">
              <h2 className="font-display text-lg font-semibold text-ink mb-3">Hospital & Provider</h2>
              <InfoRow label="Hospital" value={claim.hospital_name} />
              <InfoRow label="Doctor" value={claim.doctor_name} />
              <InfoRow label="Insurance Provider" value={claim.insurance_provider} />
              <InfoRow label="Admission Date" value={claim.admission_date} />
              <InfoRow label="Discharge Date" value={claim.discharge_date} />
            </div>
          </div>

          <div className="card p-6">
            <h2 className="font-display text-lg font-semibold text-ink mb-3">Diagnosis & Treatment</h2>
            <div className="mb-3">
              <p className="label-text">Diagnosis</p>
              <p className="text-sm text-ink">{claim.diagnosis || "—"}</p>
            </div>
            <div className="flex justify-between items-baseline mb-3">
              <p className="label-text mb-0">Total Billed Amount</p>
              <p className="font-display text-2xl font-semibold text-jade-dark ledger-number">
                {formatCurrency(claim.total_bill_amount)}
              </p>
            </div>
            <div>
              <p className="label-text">Treatment Summary</p>
              <p className="text-sm text-ink">{claim.treatment_summary || "—"}</p>
            </div>
          </div>

          {claim.medicines.length > 0 && (
            <div className="card overflow-hidden">
              <h2 className="font-display text-lg font-semibold text-ink p-6 pb-3">Medicines</h2>
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-ink-faint text-xs uppercase tracking-wide border-y border-line bg-paper">
                    <th className="px-6 py-2.5 font-medium">Name</th>
                    <th className="px-6 py-2.5 font-medium">Dosage</th>
                    <th className="px-6 py-2.5 font-medium">Frequency</th>
                  </tr>
                </thead>
                <tbody>
                  {claim.medicines.map((m, i) => (
                    <tr key={i} className="border-b border-line last:border-0">
                      <td className="px-6 py-2.5 text-ink font-medium">{m.name}</td>
                      <td className="px-6 py-2.5 text-ink-soft">{m.dosage || "—"}</td>
                      <td className="px-6 py-2.5 text-ink-soft">{m.frequency || "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {claim.lab_tests.length > 0 && (
            <div className="card overflow-hidden">
              <h2 className="font-display text-lg font-semibold text-ink p-6 pb-3">Lab Tests</h2>
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-ink-faint text-xs uppercase tracking-wide border-y border-line bg-paper">
                    <th className="px-6 py-2.5 font-medium">Test</th>
                    <th className="px-6 py-2.5 font-medium">Result</th>
                    <th className="px-6 py-2.5 font-medium">Reference Range</th>
                  </tr>
                </thead>
                <tbody>
                  {claim.lab_tests.map((t, i) => (
                    <tr key={i} className="border-b border-line last:border-0">
                      <td className="px-6 py-2.5 text-ink font-medium">{t.test_name}</td>
                      <td className="px-6 py-2.5 text-ink-soft">{t.result || "—"}</td>
                      <td className="px-6 py-2.5 text-ink-soft">{t.reference_range || "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      <div className="card mt-6">
        <h2 className="font-display text-lg font-semibold text-ink p-6 pb-3">Source Documents</h2>
        <div className="divide-y divide-line">
          {claim.documents.map((doc) => (
            <div key={doc.id} className="flex items-center justify-between px-6 py-3">
              <div className="flex items-center gap-3 min-w-0">
                <FileText className="h-4.5 w-4.5 text-ink-faint shrink-0" />
                <div className="min-w-0">
                  <a
                    href={documentDownloadUrl(claim.id, doc.id)}
                    className="text-sm font-medium text-ink hover:text-jade-dark truncate block"
                  >
                    {doc.original_filename}
                  </a>
                  <p className="text-xs text-ink-faint">
                    {DOCUMENT_TYPE_LABELS[doc.document_type]}
                    {doc.ocr_confidence !== null && ` · OCR confidence ${(doc.ocr_confidence * 100).toFixed(0)}%`}
                  </p>
                </div>
              </div>
              <span className="text-xs text-ink-faint capitalize shrink-0">{doc.status.replace(/_/g, " ")}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
