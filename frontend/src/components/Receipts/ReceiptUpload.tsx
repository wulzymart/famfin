import { useState, useRef, useCallback } from "react";
import {
  Upload,
  X,
  FileImage,
  Loader2,
  CheckCircle2,
  AlertCircle,
} from "lucide-react";
import { uploadReceipt } from "../../api/receipts";

interface ReceiptUploadProps {
  onUploaded: () => void;
  onCancel: () => void;
}

type UploadState = "idle" | "preview" | "uploading" | "success" | "error";

export default function ReceiptUpload({
  onUploaded,
  onCancel,
}: ReceiptUploadProps) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [state, setState] = useState<UploadState>("idle");
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFile = useCallback((selected: File) => {
    const validTypes = ["image/jpeg", "image/png", "image/webp", "image/heic"];
    if (!validTypes.includes(selected.type)) {
      setError("Only JPEG, PNG, WEBP, and HEIC images are supported");
      return;
    }
    if (selected.size > 20 * 1024 * 1024) {
      setError("File must be under 20 MB");
      return;
    }
    setFile(null);
    setError(null);
    setProgress(0);
    setState("idle");

    setFile(selected);
    setPreview(URL.createObjectURL(selected));
    setState("preview");
  }, []);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragOver(false);
      const dropped = e.dataTransfer.files[0];
      if (dropped) handleFile(dropped);
    },
    [handleFile]
  );

  const handleUpload = async () => {
    if (!file) return;
    setState("uploading");
    setProgress(0);
    setError(null);
    try {
      const result = await uploadReceipt(file, (percent) =>
        setProgress(percent)
      );
      setState("success");
      // Auto-close after brief success display
      setTimeout(() => {
        onUploaded();
      }, 1200);
    } catch (err: unknown) {
      const message =
        err instanceof Error ? err.message : "Upload failed";
      setError(message);
      setState("error");
    }
  };

  const reset = () => {
    if (preview) URL.revokeObjectURL(preview);
    setFile(null);
    setPreview(null);
    setState("idle");
    setProgress(0);
    setError(null);
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-md">
      <div
        className="bg-surface rounded-lg shadow-lg w-full max-w-md overflow-hidden"
        role="dialog"
        aria-labelledby="upload-title"
      >
        <div className="flex items-center justify-between p-md border-b border-border">
          <h2 id="upload-title" className="text-heading-2">
            Upload Receipt
          </h2>
          <button
            onClick={onCancel}
            className="p-sm rounded-md hover:bg-surface-hover transition-colors"
            aria-label="Close upload"
          >
            <X className="w-5 h-5 text-text-secondary" />
          </button>
        </div>

        <div className="p-md space-y-md">
          {state === "success" ? (
            <div className="text-center py-xl">
              <CheckCircle2 className="w-16 h-16 text-success mx-auto mb-md" />
              <p className="text-heading-3 text-success mb-xs">
                Upload Successful!
              </p>
              <p className="text-body-small text-text-secondary">
                OCR processing will begin shortly...
              </p>
            </div>
          ) : state === "preview" && preview ? (
            <>
              {/* Preview */}
              <div className="relative rounded-lg overflow-hidden bg-surface-hover">
                <img
                  src={preview}
                  alt="Receipt preview"
                  className="w-full h-48 object-contain"
                />
                <button
                  onClick={reset}
                  className="absolute top-sm right-sm p-xs rounded-full bg-black/50 text-white hover:bg-black/70 transition-colors"
                  aria-label="Remove selected image"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
              <div className="flex items-center gap-sm text-body-small text-text-muted">
                <FileImage className="w-4 h-4" />
                <span className="truncate">{file?.name}</span>
                <span className="flex-shrink-0">
                  {file ? `(${(file.size / 1024).toFixed(0)} KB)` : ""}
                </span>
              </div>
              <button
                onClick={handleUpload}
                className="w-full py-sm px-md rounded-md bg-primary text-white hover:bg-primary-hover transition-colors text-body font-medium flex items-center justify-center gap-sm"
              >
                <Upload className="w-4 h-4" />
                Upload & Process
              </button>
            </>
          ) : (
            <>
              {/* Drop zone */}
              <div
                onDragOver={(e) => {
                  e.preventDefault();
                  setDragOver(true);
                }}
                onDragLeave={() => setDragOver(false)}
                onDrop={handleDrop}
                onClick={() => inputRef.current?.click()}
                className={`border-2 border-dashed rounded-lg p-xl text-center cursor-pointer transition-colors ${
                  dragOver
                    ? "border-primary bg-primary-light/30"
                    : "border-border hover:border-primary hover:bg-primary-light/20"
                }`}
                role="button"
                tabIndex={0}
                aria-label="Click or drag to upload receipt image"
                onKeyDown={(e) => {
                  if (e.key === "Enter") inputRef.current?.click();
                }}
              >
                <Upload className="w-10 h-10 text-text-muted mx-auto mb-sm" />
                <p className="text-body text-text-secondary mb-xs">
                  Drop receipt image here
                </p>
                <p className="text-caption text-text-muted">
                  or click to browse
                </p>
                <p className="text-caption text-text-muted mt-sm">
                  JPEG, PNG, WEBP, HEIC — max 20 MB
                </p>
              </div>
              <input
                ref={inputRef}
                type="file"
                accept="image/jpeg,image/png,image/webp,image/heic"
                onChange={(e) => {
                  const selected = e.target.files?.[0];
                  if (selected) handleFile(selected);
                }}
                className="hidden"
                aria-hidden="true"
              />
            </>
          )}

          {/* Upload progress */}
          {state === "uploading" && (
            <div className="space-y-sm">
              <div className="flex items-center gap-sm">
                <Loader2 className="w-4 h-4 text-primary animate-spin" />
                <span className="text-body-small text-text-secondary">
                  Uploading... {progress}%
                </span>
              </div>
              <div className="w-full bg-border rounded-full h-2 overflow-hidden">
                <div
                  className="bg-primary h-2 rounded-full transition-all duration-300"
                  style={{ width: `${progress}%` }}
                  role="progressbar"
                  aria-valuenow={progress}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-label={`Upload progress: ${progress}%`}
                />
              </div>
              <p className="text-caption text-text-muted">
                Auto-triggers OCR after upload
              </p>
            </div>
          )}

          {/* Error */}
          {(state === "error" || error) && (
            <div className="bg-error-light border border-error/20 rounded-md p-sm flex items-center gap-sm">
              <AlertCircle className="w-4 h-4 text-error flex-shrink-0" />
              <p className="text-caption text-error">{error}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
