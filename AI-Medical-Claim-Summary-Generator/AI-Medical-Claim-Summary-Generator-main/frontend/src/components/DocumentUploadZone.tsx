import { useCallback, useRef, useState } from "react";
import { FileText, Trash2, UploadCloud } from "lucide-react";
import clsx from "clsx";
import { DOCUMENT_TYPE_LABELS, type DocumentType } from "@/types";
import type { UploadItem } from "@/lib/api-claims";

const TYPE_OPTIONS: DocumentType[] = ["hospital_bill", "prescription", "lab_report", "discharge_summary", "other"];

function guessType(filename: string): DocumentType {
  const lower = filename.toLowerCase();
  if (lower.includes("bill") || lower.includes("invoice")) return "hospital_bill";
  if (lower.includes("prescription") || lower.includes("rx")) return "prescription";
  if (lower.includes("lab") || lower.includes("report")) return "lab_report";
  if (lower.includes("discharge")) return "discharge_summary";
  return "other";
}

function formatSize(bytes: number): string {
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function DocumentUploadZone({
  items,
  onChange,
  disabled,
}: {
  items: UploadItem[];
  onChange: (items: UploadItem[]) => void;
  disabled?: boolean;
}) {
  const [isDragging, setIsDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const addFiles = useCallback(
    (files: File[]) => {
      const newItems = files.map((file) => ({ file, documentType: guessType(file.name) }));
      onChange([...items, ...newItems]);
    },
    [items, onChange]
  );

  function handleDrop(e: React.DragEvent) {
    e.preventDefault();
    setIsDragging(false);
    if (disabled) return;
    addFiles(Array.from(e.dataTransfer.files));
  }

  function removeAt(index: number) {
    onChange(items.filter((_, i) => i !== index));
  }

  function setTypeAt(index: number, type: DocumentType) {
    onChange(items.map((item, i) => (i === index ? { ...item, documentType: type } : item)));
  }

  return (
    <div className="space-y-3">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          if (!disabled) setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        onClick={() => !disabled && inputRef.current?.click()}
        className={clsx(
          "rounded-lg border-2 border-dashed p-10 text-center cursor-pointer transition-colors",
          disabled ? "opacity-50 cursor-not-allowed border-line" : "border-line hover:border-jade hover:bg-jade-tint/40",
          isDragging && "border-jade bg-jade-tint/40"
        )}
      >
        <UploadCloud className="h-9 w-9 mx-auto text-ink-faint mb-3" />
        <p className="text-sm text-ink-soft">
          <span className="text-jade-dark font-semibold">Click to upload</span> or drag and drop your documents
        </p>
        <p className="text-xs text-ink-faint mt-1.5">
          Hospital bills, prescriptions, lab reports, discharge summaries — PDF, PNG, JPG (up to 25MB each)
        </p>
        <input
          ref={inputRef}
          type="file"
          multiple
          className="hidden"
          accept=".pdf,.png,.jpg,.jpeg,.tiff,.bmp,.webp"
          disabled={disabled}
          onChange={(e) => {
            const files = Array.from(e.target.files || []);
            if (files.length) addFiles(files);
            e.target.value = "";
          }}
        />
      </div>

      {items.length > 0 && (
        <div className="card divide-y divide-line">
          {items.map((item, idx) => (
            <div key={idx} className="flex items-center gap-3 p-3">
              <FileText className="h-5 w-5 text-ink-faint shrink-0" />
              <div className="min-w-0 flex-1">
                <p className="text-sm font-medium text-ink truncate">{item.file.name}</p>
                <p className="text-xs text-ink-faint">{formatSize(item.file.size)}</p>
              </div>
              <select
                className="input-field w-auto text-xs py-1.5"
                value={item.documentType}
                disabled={disabled}
                onChange={(e) => setTypeAt(idx, e.target.value as DocumentType)}
              >
                {TYPE_OPTIONS.map((t) => (
                  <option key={t} value={t}>{DOCUMENT_TYPE_LABELS[t]}</option>
                ))}
              </select>
              <button
                onClick={() => removeAt(idx)}
                disabled={disabled}
                className="text-ink-faint hover:text-rose p-1.5 shrink-0"
                aria-label={`Remove ${item.file.name}`}
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
