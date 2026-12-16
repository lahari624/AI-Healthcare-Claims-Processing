import clsx from "clsx";
import { CheckCircle2, Loader2, XCircle } from "lucide-react";
import type { ClaimStatus } from "@/types";

const CONFIG: Record<ClaimStatus, { style: string; label: string; icon: React.ElementType; spin?: boolean }> = {
  processing: { style: "bg-amber-tint text-amber", label: "Processing", icon: Loader2, spin: true },
  completed: { style: "bg-jade-tint text-jade-dark", label: "Completed", icon: CheckCircle2 },
  failed: { style: "bg-rose-tint text-rose", label: "Failed", icon: XCircle },
};

export function StatusBadge({ status }: { status: ClaimStatus }) {
  const { style, label, icon: Icon, spin } = CONFIG[status];
  return (
    <span className={clsx("inline-flex items-center gap-1.5 rounded-sm px-2.5 py-1 text-xs font-medium", style)}>
      <Icon className={clsx("h-3.5 w-3.5", spin && "animate-spin")} />
      {label}
    </span>
  );
}
