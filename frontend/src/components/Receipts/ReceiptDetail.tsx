import { useState, useEffect } from "react";
import {
  ArrowLeft,
  Trash2,
  Edit3,
  Loader2,
  AlertCircle,
  Link as LinkIcon,
  RefreshCw,
} from "lucide-react";
import { formatNgn } from "../../utils/format";
import type { ReceiptDetail, ReceiptItem } from "../../types/receipt";
import { fetchReceipt, deleteReceipt, reprocessReceipt } from "../../api/receipts";

interface ReceiptDetailProps {
  receiptId: number;
  onBack: () => void;
  onEdit: () => void;
  onLinkTransaction: (receiptId: number) => void;
  onRefresh: () => void;
}

const STATUS_STYLES: Record<string, string> = {
  pending: "bg-warning-light text-warning",
  processing: "bg-primary-light text-primary",
  completed: "bg-success-light text-success",
  failed: "bg-error-light text-error",
};

export default function ReceiptDetail({
  receiptId,
  onBack,
  onEdit,
  onLinkTransaction,
  onRefresh,
}: ReceiptDetailProps) {
  const [receipt, setReceipt] = useState<ReceiptDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [reprocessing, setReprocessing] = useState(false);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchReceipt(receiptId);
      setReceipt(data);
    } catch (err: unknown) {
      const message =
        err instanceof Error ? err.message : "Failed to load receipt";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [receiptId]);

  const handleDelete = async () => {
    if (!window.confirm("Delete this receipt permanently?")) return;
    setDeleting(true);
    try {
      await deleteReceipt(receiptId);
      onBack();
      onRefresh();
    } catch (err: unknown) {
      const message =
        err instanceof Error ? err.message : "Failed to delete";
      setError(message);
    } finally {
      setDeleting(false);
    }
  };

  const handleReprocess = async () => {
    setReprocessing(true);
    try {
      const data = await reprocessReceipt(receiptId);
      setReceipt((prev) => (prev ? { ...prev, ...data } : data as ReceiptDetail));
      onRefresh();
    } catch (err: unknown) {
      const message =
        err instanceof Error ? err.message : "Failed to reprocess";
      setError(message);
    } finally {
      setReprocessing(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-md">
        <div className="h-8 bg-border rounded w-1/4 animate-pulse" />
        <div className="h-64 bg-border rounded-lg animate-pulse" />
        <div className="space-y-sm">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="h-12 bg-border rounded animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-error-light border border-error/20 rounded-lg p-md flex items-center gap-sm">
        <AlertCircle className="w-5 h-5 text-error flex-shrink-0" />
        <p className="text-error text-body-small flex-1">{error}</p>
        <button onClick={load} className="text-error underline text-body-small">
          Retry
        </button>
      </div>
    );
  }

  if (!receipt) return null;

  const items: ReceiptItem[] = receipt.items || [];

  return (
    <div className="space-y-md">
      {/* Header */}
      <div className="flex items-center justify-between gap-md">
        <button
          onClick={onBack}
          className="flex items-center gap-xs text-text-secondary hover:text-text-primary transition-colors"
          aria-label="Back to receipts"
        >
          <ArrowLeft className="w-5 h-5" />
          <span className="text-body-small hidden sm:inline">Back</span>
        </button>
        <div className="flex items-center gap-sm">
          <span
            className={`px-sm py-xs rounded-sm text-caption font-medium ${
              STATUS_STYLES[receipt.status] || ""
            }`}
          >
            {receipt.status}
          </span>
          {receipt.ocr_confidence != null && (
            <span className="text-caption text-text-muted">
              OCR: {(receipt.ocr_confidence * 100).toFixed(0)}%
            </span>
          )}
        </div>
      </div>

      {/* Store info */}
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <h2 className="text-heading-2 mb-xs">
          {receipt.store_name || "Unknown Store"}
        </h2>
        {receipt.store_address && (
          <p className="text-body-small text-text-secondary mb-sm">
            {receipt.store_address}
          </p>
        )}
        <div className="flex flex-wrap gap-md text-body-small">
          {receipt.receipt_date && (
            <span className="text-text-secondary">
              Date:{" "}
              {new Date(receipt.receipt_date).toLocaleDateString("en-NG", {
                day: "numeric",
                month: "long",
                year: "numeric",
              })}
            </span>
          )}
          {receipt.total != null && (
            <span className="font-mono text-text-primary font-medium">
              Total: {formatNgn(receipt.total)}
            </span>
          )}
        </div>
      </div>

      {/* Receipt image */}
      <div className="bg-surface rounded-lg shadow-sm overflow-hidden">
        <img
          src={`/api/receipts/${receipt.id}/image`}
          alt={`Receipt from ${receipt.store_name || "store"}`}
          className="w-full h-auto max-h-96 object-contain bg-surface-hover"
        />
      </div>

      {/* Extracted items */}
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <h3 className="text-heading-3 mb-md">
          Items ({items.length})
        </h3>
        {items.length === 0 ? (
          <p className="text-body-small text-text-muted text-center py-md">
            No items extracted
          </p>
        ) : (
          <div className="space-y-sm">
            {items.map((item) => (
              <div
                key={item.id}
                className="flex items-center justify-between py-sm border-b border-border last:border-0"
              >
                <div className="min-w-0 flex-1">
                  <p className="text-body text-text-primary truncate">
                    {item.name}
                  </p>
                  {item.quantity > 1 && (
                    <p className="text-caption text-text-muted">
                      {item.quantity} ×{" "}
                      {item.unit_price != null
                        ? formatNgn(item.unit_price)
                        : "—"}
                    </p>
                  )}
                </div>
                <span className="text-body font-mono text-text-primary flex-shrink-0 ml-md">
                  {item.total_price != null
                    ? formatNgn(item.total_price)
                    : "—"}
                </span>
              </div>
            ))}
          </div>
        )}

        {/* Totals */}
        {(receipt.subtotal != null || receipt.tax != null) && (
          <div className="border-t border-border mt-md pt-md space-y-xs">
            {receipt.subtotal != null && (
              <div className="flex justify-between text-body-small">
                <span className="text-text-secondary">Subtotal</span>
                <span className="font-mono text-text-primary">
                  {formatNgn(receipt.subtotal)}
                </span>
              </div>
            )}
            {receipt.tax != null && (
              <div className="flex justify-between text-body-small">
                <span className="text-text-secondary">Tax</span>
                <span className="font-mono text-text-primary">
                  {formatNgn(receipt.tax)}
                </span>
              </div>
            )}
            {receipt.total != null && (
              <div className="flex justify-between text-body font-medium pt-sm border-t border-border">
                <span className="text-text-primary">Total</span>
                <span className="font-mono text-text-primary">
                  {formatNgn(receipt.total)}
                </span>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="flex flex-wrap gap-sm">
        <button
          onClick={onEdit}
          className="flex items-center gap-sm px-md py-sm rounded-md border border-border text-text-secondary hover:bg-surface-hover transition-colors text-body font-medium"
        >
          <Edit3 className="w-4 h-4" />
          Edit OCR
        </button>
        <button
          onClick={() => onLinkTransaction(receipt.id)}
          className="flex items-center gap-sm px-md py-sm rounded-md border border-primary text-primary hover:bg-primary-light transition-colors text-body font-medium"
        >
          <LinkIcon className="w-4 h-4" />
          Link Transaction
        </button>
        <button
          onClick={handleReprocess}
          disabled={reprocessing}
          className="flex items-center gap-sm px-md py-sm rounded-md border border-border text-text-secondary hover:bg-surface-hover disabled:opacity-50 transition-colors text-body font-medium"
        >
          {reprocessing ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <RefreshCw className="w-4 h-4" />
          )}
          Reprocess
        </button>
        <button
          onClick={handleDelete}
          disabled={deleting}
          className="flex items-center gap-sm px-md py-sm rounded-md border border-error text-error hover:bg-error-light disabled:opacity-50 transition-colors text-body font-medium ml-auto"
        >
          {deleting ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <Trash2 className="w-4 h-4" />
          />
          Delete
        </button>
      </div>
    </div>
  );
}
