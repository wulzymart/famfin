import { useState, useEffect, useCallback } from "react";
import {
  Pencil,
  Trash2,
  ChevronLeft,
  ChevronRight,
  Loader2,
  AlertCircle,
} from "lucide-react";
import { formatNgn } from "../../utils/format";
import type { Transaction, TransactionFilters } from "../../types/transaction";
import {
  fetchTransactions,
  deleteTransaction,
} from "../../api/transactions";

interface TransactionListProps {
  filters: TransactionFilters;
  onEdit: (transaction: Transaction) => void;
  refreshTrigger?: number;
}

export default function TransactionList({
  filters,
  onEdit,
  refreshTrigger,
}: TransactionListProps) {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(1);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<number | null>(null);

  const limit = filters.limit || 25;

  const loadTransactions = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchTransactions({ ...filters, page, limit });
      setTransactions(data.transactions);
      setPages(data.pages);
      setTotal(data.total);
    } catch (err: unknown) {
      const message =
        err instanceof Error ? err.message : "Failed to load transactions";
      setError(message);
    } finally {
      setLoading(false);
    }
  }, [filters, page, limit]);

  useEffect(() => {
    loadTransactions();
  }, [loadTransactions, refreshTrigger]);

  const handleDelete = async (id: number) => {
    if (!window.confirm("Delete this transaction?")) return;
    setDeletingId(id);
    try {
      await deleteTransaction(id);
      loadTransactions();
    } catch (err: unknown) {
      const message =
        err instanceof Error ? err.message : "Failed to delete";
      setError(message);
    } finally {
      setDeletingId(null);
    }
  };

  if (loading && transactions.length === 0) {
    return (
      <div className="space-y-sm">
        {Array.from({ length: 5 }).map((_, i) => (
          <div
            key={i}
            className="bg-surface rounded-lg shadow-sm p-md animate-pulse"
          >
            <div className="h-4 bg-border rounded w-1/4 mb-sm" />
            <div className="h-5 bg-border rounded w-1/2 mb-sm" />
            <div className="h-3 bg-border rounded w-1/3" />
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

  if (transactions.length === 0) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-xl text-center">
        <p className="text-text-secondary">No transactions found</p>
        <p className="text-caption text-text-muted mt-xs">
          Add a transaction or adjust your filters
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-sm">
      {transactions.map((tx) => (
        <div
          key={tx.id}
          className="bg-surface rounded-lg shadow-sm p-md hover:shadow-md transition-shadow cursor-pointer group"
          onClick={() => onEdit(tx)}
          role="button"
          tabIndex={0}
          aria-label={`Edit transaction: ${tx.description || tx.type} - ${formatNgn(tx.amount)}`}
          onKeyDown={(e) => {
            if (e.key === "Enter") onEdit(tx);
          }}
        >
          <div className="flex items-center justify-between gap-md">
            <div className="flex items-center gap-md min-w-0 flex-1">
              <div
                className={`w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 ${
                  tx.type === "income"
                    ? "bg-success-light text-success"
                    : "bg-error-light text-error"
                }`}
              >
                <span className="text-lg">
                  {tx.type === "income" ? "↓" : "↑"}
                </span>
              </div>
              <div className="min-w-0 flex-1">
                <p className="text-body text-text-primary truncate">
                  {tx.description || "Untitled"}
                </p>
                <div className="flex items-center gap-sm mt-xs">
                  <span className="text-caption text-text-secondary">
                    {new Date(tx.date).toLocaleDateString("en-NG", {
                      day: "numeric",
                      month: "short",
                      year: "numeric",
                    })}
                  </span>
                  {tx.source !== "manual" && (
                    <span className="text-caption bg-primary-light text-primary px-sm py-xs rounded-sm capitalize">
                      {tx.source}
                    </span>
                  )}
                </div>
              </div>
            </div>
            <div className="flex items-center gap-sm flex-shrink-0">
              <span
                className={`text-heading-3 font-mono ${
                  tx.type === "income" ? "text-success" : "text-error"
                }`}
              >
                {tx.type === "income" ? "+" : "-"}
                {formatNgn(tx.amount)}
              </span>
              <div className="flex gap-xs opacity-0 group-hover:opacity-100 transition-opacity">
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    onEdit(tx);
                  }}
                  className="p-sm rounded-md hover:bg-surface-hover transition-colors"
                  aria-label="Edit transaction"
                >
                  <Pencil className="w-4 h-4 text-text-secondary" />
                </button>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    handleDelete(tx.id);
                  }}
                  className="p-sm rounded-md hover:bg-error-light transition-colors"
                  disabled={deletingId === tx.id}
                  aria-label="Delete transaction"
                >
                  {deletingId === tx.id ? (
                    <Loader2 className="w-4 h-4 text-error animate-spin" />
                  ) : (
                    <Trash2 className="w-4 h-4 text-error" />
                  )}
                </button>
              </div>
            </div>
          </div>
        </div>
      ))}

      {pages > 1 && (
        <div className="flex items-center justify-center gap-md pt-md">
          <button
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page === 1}
            className="p-sm rounded-md hover:bg-surface-hover disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            aria-label="Previous page"
          >
            <ChevronLeft className="w-5 h-5 text-text-secondary" />
          </button>
          <span className="text-body-small text-text-secondary">
            Page {page} of {pages} ({total} total)
          </span>
          <button
            onClick={() => setPage((p) => Math.min(pages, p + 1))}
            disabled={page === pages}
            className="p-sm rounded-md hover:bg-surface-hover disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            aria-label="Next page"
          >
            <ChevronRight className="w-5 h-5 text-text-secondary" />
          </button>
        </div>
      )}
    </div>
  );
}
