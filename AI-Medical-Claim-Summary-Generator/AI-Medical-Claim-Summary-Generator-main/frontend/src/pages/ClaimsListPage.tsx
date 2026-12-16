import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Search, Upload } from "lucide-react";
import { format } from "date-fns";
import { searchClaims } from "@/lib/api-claims";
import { StatusBadge } from "@/components/StatusBadge";
import type { ClaimStatus } from "@/types";

const STATUS_OPTIONS: { value: ClaimStatus | ""; label: string }[] = [
  { value: "", label: "All statuses" },
  { value: "processing", label: "Processing" },
  { value: "completed", label: "Completed" },
  { value: "failed", label: "Failed" },
];

function formatCurrency(amount: number | null): string {
  if (amount === null) return "—";
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(amount);
}

export function ClaimsListPage() {
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState<ClaimStatus | "">("");
  const [page, setPage] = useState(1);

  const { data, isLoading } = useQuery({
    queryKey: ["claims", query, status, page],
    queryFn: () => searchClaims({ q: query || undefined, status: status || undefined, page, page_size: 20 }),
  });

  return (
    <div className="max-w-5xl mx-auto px-6 py-10">
      <header className="flex items-start justify-between mb-6">
        <div>
          <h1 className="font-display text-2xl font-semibold text-ink tracking-tight">My Claims</h1>
          <p className="text-sm text-ink-soft mt-1">Every claim analyzed on this device.</p>
        </div>
        <button onClick={() => navigate("/")} className="btn-primary">
          <Upload className="h-4 w-4" /> New Analysis
        </button>
      </header>

      <div className="flex items-center gap-3 mb-5">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-ink-faint" />
          <input
            className="input-field pl-9"
            placeholder="Search patient, hospital, diagnosis…"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setPage(1);
            }}
          />
        </div>
        <select
          className="input-field max-w-[180px]"
          value={status}
          onChange={(e) => {
            setStatus(e.target.value as ClaimStatus | "");
            setPage(1);
          }}
        >
          {STATUS_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>{opt.label}</option>
          ))}
        </select>
      </div>

      <div className="card overflow-hidden">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-ink-faint text-xs uppercase tracking-wide border-b border-line bg-paper">
              <th className="px-4 py-3 font-medium">Reference</th>
              <th className="px-4 py-3 font-medium">Patient</th>
              <th className="px-4 py-3 font-medium">Hospital</th>
              <th className="px-4 py-3 font-medium">Diagnosis</th>
              <th className="px-4 py-3 font-medium">Status</th>
              <th className="px-4 py-3 font-medium text-right">Amount</th>
              <th className="px-4 py-3 font-medium">Date</th>
            </tr>
          </thead>
          <tbody>
            {isLoading && (
              <tr><td colSpan={7} className="px-4 py-10 text-center text-ink-faint">Loading claims…</td></tr>
            )}
            {!isLoading && data?.items.length === 0 && (
              <tr>
                <td colSpan={7} className="px-4 py-10 text-center text-ink-faint">
                  No claims yet. <button onClick={() => navigate("/")} className="text-jade-dark font-medium hover:underline">Analyze your first document</button>.
                </td>
              </tr>
            )}
            {data?.items.map((claim) => (
              <tr
                key={claim.id}
                onClick={() => navigate(`/claims/${claim.id}`)}
                className="border-b border-line last:border-0 hover:bg-paper cursor-pointer transition-colors"
              >
                <td className="px-4 py-3 ledger-number text-ink">{claim.reference_number}</td>
                <td className="px-4 py-3 text-ink">{claim.patient_name || "—"}</td>
                <td className="px-4 py-3 text-ink-soft">{claim.hospital_name || "—"}</td>
                <td className="px-4 py-3 text-ink-soft truncate max-w-[180px]">{claim.diagnosis || "—"}</td>
                <td className="px-4 py-3"><StatusBadge status={claim.status} /></td>
                <td className="px-4 py-3 text-right ledger-number">{formatCurrency(claim.total_bill_amount)}</td>
                <td className="px-4 py-3 text-ink-faint text-xs">{format(new Date(claim.created_at), "MMM d, yyyy")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {data && data.total_pages > 1 && (
        <div className="flex items-center justify-between mt-4 text-sm text-ink-soft">
          <span>Page {data.page} of {data.total_pages} &middot; {data.total} claims</span>
          <div className="flex gap-2">
            <button className="btn-secondary" disabled={page <= 1} onClick={() => setPage((p) => Math.max(1, p - 1))}>Previous</button>
            <button className="btn-secondary" disabled={page >= data.total_pages} onClick={() => setPage((p) => p + 1)}>Next</button>
          </div>
        </div>
      )}
    </div>
  );
}
