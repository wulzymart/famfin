import { useState, useEffect, useRef } from "react";
import {
  Upload,
  Loader2,
  AlertCircle,
  Image as ImageIcon,
} from "lucide-react";
import { formatNgn } from "../../utils/format";
import type { Receipt } from "../../types/receipt";
import { fetchReceipts } from "../../api/receipts";

interface ReceiptGalleryProps {
  onSelect: (receipt: Receipt) => void;
  onUploadClick: () => void;
  refreshTrigger?: number;
}

const STATUS_STYLES: Record<string, string> = {
  pending: "bg-warning-light text-warning",
  processing: "bg-primary-light text-primary",
  completed: "bg-success-light text-success",
  failed: "bg-error-light text-error",
};

export default function ReceiptGallery({
  onSelect,
  onUploadClick,
  refreshTrigger,
}: ReceiptGalleryProps) {
  const [receipts, setReceipts] = useState<Receipt[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const observerRef = useRef<HTMLDivElement>(null);

  const loadReceipts = async (pageNum: number, append: boolean = false) => {
    if (append) setLoadingMore(true);
    else setLoading(true);
    setError(null);
    try {
      const data = await fetchReceipts({ page: pageNum, limit: 20 });
      if (append) {
        setReceipts((prev) => [...prev, ...data.receipts]);
      } else {
        setReceipts(data.receipts);
      }
      setHasMore(pageNum < data.pages);
    } catch (err: unknown) {
      const message =
        err instanceof Error ? err.message : "Failed to load receipts";
      setError(message);
    } finally {
      setLoading(false);
      setLoadingMore(false);
    }
  };

  useEffect(() => {
    setPage(1);
    setHasMore(true);
    loadReceipts(1);
  }, [refreshTrigger]);

  // Intersection Observer for infinite scroll
  useEffect(() => {
    const el = observerRef.current;
    if (!el || !hasMore) return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting && !loadingMore) {
          const nextPage = page + 1;
          setPage(nextPage);
          loadReceipts(nextPage, true);
        }
      },
      { threshold: 0.1 }
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, [hasMore, loadingMore, page]);

  if (loading) {
    return (
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-md">
        {Array.from({ length: 8 }).map((_, i) => (
          <div
            key={i}
            className="bg-surface rounded-lg shadow-sm aspect-square animate-pulse"
          >
            <div className="h-3/4 bg-border rounded-t-lg" />
            <div className="p-sm space-y-xs">
              <div className="h-3 bg-border rounded w-2/3" />
              <div className="h-2 bg-border rounded w-1/2" />
            </div>
          </div>
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-error-light border border-error/20 rounded-lg p-md flex items-center gap-sm">
        <AlertCircle className="w-5 h-5 text-error flex-shrink-0" />
        <p className="text-error text-body-small">{error}</p>
      </div>
    );
  }

  if (receipts.length === 0) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-xl text-center">
        <ImageIcon className="w-12 h-12 text-text-muted mx-auto mb-sm" />
        <p className="text-text-secondary mb-sm">No receipts yet</p>
        <button
          onClick={onUploadClick}
          className="inline-flex items-center gap-sm px-md py-sm rounded-md bg-primary text-white hover:bg-primary-hover transition-colors text-body font-medium"
        >
          <Upload className="w-4 h-4" />
          Upload Receipt
        </button>
      </div>
    );
  }

  return (
    <div>
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-md">
        {/* Upload card */}
        <button
          onClick={onUploadClick}
          className="bg-surface border-2 border-dashed border-border rounded-lg aspect-square flex flex-col items-center justify-center gap-sm hover:border-primary hover:bg-primary-light/30 transition-colors group"
          aria-label="Upload new receipt"
        >
          <Upload className="w-8 h-8 text-text-muted group-hover:text-primary transition-colors" />
          <span className="text-body-small text-text-muted group-hover:text-primary transition-colors">
            Upload
          </span>
        </button>

        {receipts.map((receipt) => (
          <button
            key={receipt.id}
            onClick={() => onSelect(receipt)}
            className="bg-surface rounded-lg shadow-sm hover:shadow-md transition-shadow overflow-hidden text-left group"
            aria-label={`View receipt: ${receipt.store_name || "Unknown store"}`}
          >
            <div className="aspect-square bg-surface-hover flex items-center justify-center relative">
              {receipt.image_path ? (
                <img
                  src={`/api/receipts/${receipt.id}/image`}
                  alt={receipt.store_name || "Receipt"}
                  className="w-full h-full object-cover"
                  loading="lazy"
                />
              ) : (
                <ImageIcon className="w-10 h-10 text-text-muted" />
              )}
              <span
                className={`absolute top-xs right-xs px-xs py-xs rounded-sm text-caption font-medium ${
                  STATUS_STYLES[receipt.status] || ""
                }`}
              >
                {receipt.status}
              </span>
            </div>
            <div className="p-sm">
              <p className="text-body-small text-text-primary truncate font-medium">
                {receipt.store_name || "Unknown Store"}
              </p>
              <div className="flex items-center justify-between mt-xs">
                <span className="text-caption text-text-secondary">
                  {receipt.receipt_date
                    ? new Date(receipt.receipt_date).toLocaleDateString(
                        "en-NG",
                        { day: "numeric", month: "short" }
                      )
                    : "—"}
                </span>
                {receipt.total != null && (
                  <span className="text-caption font-mono text-text-primary">
                    {formatNgn(receipt.total)}
                  </span>
                )}
              </div>
            </div>
          </button>
        ))}
      </div>

      {/* Infinite scroll sentinel */}
      <div ref={observerRef} className="h-4 flex justify-center pt-md">
        {loadingMore && (
          <Loader2 className="w-5 h-5 text-text-muted animate-spin" />
        )}
      </div>
    </div>
  );
}
