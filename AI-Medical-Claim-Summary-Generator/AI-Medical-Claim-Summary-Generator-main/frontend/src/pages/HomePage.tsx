import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import { Sparkles } from "lucide-react";
import { DocumentUploadZone } from "@/components/DocumentUploadZone";
import { analyzeClaim, type UploadItem } from "@/lib/api-claims";
import { apiErrorMessage } from "@/lib/api-client";

export function HomePage() {
  const navigate = useNavigate();
  const [items, setItems] = useState<UploadItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  const mutation = useMutation({
    mutationFn: () => analyzeClaim(items),
    onSuccess: (claim) => navigate(`/claims/${claim.id}`),
    onError: (err) => setError(apiErrorMessage(err)),
  });

  function handleSubmit() {
    setError(null);
    if (items.length === 0) {
      setError("Please add at least one document before analyzing.");
      return;
    }
    mutation.mutate();
  }

  return (
    <div className="max-w-3xl mx-auto px-6 py-12">
      <div className="text-center mb-10">
        <div className="inline-flex items-center gap-1.5 rounded-full bg-jade-tint text-jade-dark text-xs font-medium px-3 py-1 mb-4">
          <Sparkles className="h-3.5 w-3.5" />
          Powered by AI + OCR
        </div>
        <h1 className="font-display text-4xl font-semibold text-ink tracking-tight mb-3">
          Turn medical paperwork into a claim summary in seconds
        </h1>
        <p className="text-ink-soft text-lg max-w-xl mx-auto">
          Upload hospital bills, prescriptions, lab reports, and discharge summaries.
          We'll extract the details and write a professional claim summary for you — free, no account needed.
        </p>
      </div>

      <DocumentUploadZone items={items} onChange={setItems} disabled={mutation.isPending} />

      {error && (
        <div className="mt-4 rounded-sm bg-rose-tint text-rose text-sm px-4 py-3">{error}</div>
      )}

      <div className="mt-6 flex justify-center">
        <button onClick={handleSubmit} disabled={mutation.isPending} className="btn-primary px-8 py-3 text-base">
          {mutation.isPending ? "Uploading…" : "Analyze Documents"}
        </button>
      </div>

      <div className="mt-16 grid grid-cols-1 sm:grid-cols-3 gap-6 text-center">
        <div>
          <div className="h-10 w-10 rounded-full bg-jade-tint text-jade-dark flex items-center justify-center mx-auto mb-3 font-display font-semibold">1</div>
          <p className="text-sm font-medium text-ink">Upload documents</p>
          <p className="text-xs text-ink-faint mt-1">Any mix of bills, prescriptions, or reports</p>
        </div>
        <div>
          <div className="h-10 w-10 rounded-full bg-jade-tint text-jade-dark flex items-center justify-center mx-auto mb-3 font-display font-semibold">2</div>
          <p className="text-sm font-medium text-ink">AI reads & extracts</p>
          <p className="text-xs text-ink-faint mt-1">OCR + AI pull out patient, diagnosis, medicines, and costs</p>
        </div>
        <div>
          <div className="h-10 w-10 rounded-full bg-jade-tint text-jade-dark flex items-center justify-center mx-auto mb-3 font-display font-semibold">3</div>
          <p className="text-sm font-medium text-ink">Get your summary</p>
          <p className="text-xs text-ink-faint mt-1">Download as PDF, JSON, or CSV</p>
        </div>
      </div>
    </div>
  );
}
