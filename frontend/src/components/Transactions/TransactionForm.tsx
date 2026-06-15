import { useState, useEffect, useCallback, useRef } from "react";
import { X, Loader2, Sparkles } from "lucide-react";
import { formatNgn } from "../../utils/format";
import type {
  Transaction,
  TransactionCreate,
  TransactionUpdate,
} from "../../types/transaction";
import type { Category } from "../../types/category";
import {
  createTransaction,
  updateTransaction,
  fetchCategories,
  suggestCategory,
} from "../../api/transactions";

interface TransactionFormProps {
  transaction?: Transaction | null;
  onSuccess: () => void;
  onCancel: () => void;
}

const defaultForm: TransactionCreate = {
  type: "expense",
  amount: 0,
  description: "",
  date: new Date().toISOString().split("T")[0],
  source: "manual",
};

export default function TransactionForm({
  transaction,
  onSuccess,
  onCancel,
}: TransactionFormProps) {
  const [form, setForm] = useState<TransactionCreate>(defaultForm);
  const [categories, setCategories] = useState<Category[]>([]);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);
  const [categorizing, setCategorizing] = useState(false);
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const isEdit = !!transaction;

  useEffect(() => {
    fetchCategories().then(setCategories).catch(() => {});
  }, []);

  useEffect(() => {
    if (transaction) {
      setForm({
        category_id: transaction.category_id,
        type: transaction.type,
        amount: transaction.amount,
        description: transaction.description || "",
        date: transaction.date,
        source: transaction.source as TransactionCreate["source"],
        notes: transaction.notes,
      });
    }
  }, [transaction]);

  const autoCategorize = useCallback(
    async (description: string) => {
      if (!description || description.length < 3) return;
      setCategorizing(true);
      try {
        const suggestion = await suggestCategory(description);
        if (suggestion.category_id) {
          setForm((prev) => ({ ...prev, category_id: suggestion.category_id }));
        }
      } catch {
        // Silently fail — auto-categorization is best-effort
      } finally {
        setCategorizing(false);
      }
    },
    []
  );

  const handleDescriptionChange = (value: string) => {
    setForm((prev) => ({ ...prev, description: value }));
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => autoCategorize(value), 800);
  };

  const validate = (): boolean => {
    const newErrors: Record<string, string> = {};
    if (!form.amount || form.amount <= 0) {
      newErrors.amount = "Amount must be greater than 0";
    }
    if (!form.date) {
      newErrors.date = "Date is required";
    }
    if (!form.type) {
      newErrors.type = "Type is required";
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validate()) return;
    setSubmitting(true);
    try {
      if (isEdit && transaction) {
        await updateTransaction(transaction.id, form as TransactionUpdate);
      } else {
        await createTransaction(form);
      }
      onSuccess();
    } catch (err: unknown) {
      const message =
        err instanceof Error ? err.message : "Failed to save transaction";
      setErrors({ submit: message });
    } finally {
      setSubmitting(false);
    }
  };

  const filteredCategories = categories.filter(
    (c) => c.type === form.type && c.is_active
  );

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-md">
      <div
        className="bg-surface rounded-lg shadow-lg w-full max-w-md max-h-[90vh] overflow-y-auto"
        role="dialog"
        aria-labelledby="transaction-form-title"
      >
        <div className="flex items-center justify-between p-md border-b border-border">
          <h2 id="transaction-form-title" className="text-heading-2">
            {isEdit ? "Edit Transaction" : "Add Transaction"}
          </h2>
          <button
            onClick={onCancel}
            className="p-sm rounded-md hover:bg-surface-hover transition-colors"
            aria-label="Close form"
          >
            <X className="w-5 h-5 text-text-secondary" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-md space-y-md">
          {/* Type Toggle */}
          <div className="flex gap-sm" role="radiogroup" aria-label="Transaction type">
            <button
              type="button"
              role="radio"
              aria-checked={form.type === "expense"}
              onClick={() => setForm((prev) => ({ ...prev, type: "expense" }))}
              className={`flex-1 py-sm px-md rounded-md text-body font-medium transition-colors ${
                form.type === "expense"
                  ? "bg-error-light text-error border-2 border-error"
                  : "bg-surface border border-border text-text-secondary hover:bg-surface-hover"
              }`}
            >
              Expense
            </button>
            <button
              type="button"
              role="radio"
              aria-checked={form.type === "income"}
              onClick={() => setForm((prev) => ({ ...prev, type: "income" }))}
              className={`flex-1 py-sm px-md rounded-md text-body font-medium transition-colors ${
                form.type === "income"
                  ? "bg-success-light text-success border-2 border-success"
                  : "bg-surface border border-border text-text-secondary hover:bg-surface-hover"
              }`}
            >
              Income
            </button>
          </div>

          {/* Amount */}
          <div>
            <label htmlFor="tx-amount" className="block text-body-small text-text-secondary mb-xs">
              Amount (₦)
            </label>
            <div className="relative">
              <span className="absolute left-md top-1/2 -translate-y-1/2 text-text-muted font-mono">
                ₦
              </span>
              <input
                id="tx-amount"
                type="number"
                min="0"
                step="0.01"
                value={form.amount || ""}
                onChange={(e) =>
                  setForm((prev) => ({
                    ...prev,
                    amount: parseFloat(e.target.value) || 0,
                  }))
                }
                placeholder="0.00"
                className={`w-full pl-lg pr-md py-sm rounded-md border font-mono text-body focus:outline-none focus:ring-2 focus:ring-border-focus transition-colors ${
                  errors.amount ? "border-error" : "border-border"
                }`}
                required
              />
            </div>
            {errors.amount && (
              <p className="text-caption text-error mt-xs">{errors.amount}</p>
            )}
            {form.amount > 0 && (
              <p className="text-caption text-text-muted mt-xs font-mono">
                {formatNgn(form.amount)}
              </p>
            )}
          </div>

          {/* Date */}
          <div>
            <label htmlFor="tx-date" className="block text-body-small text-text-secondary mb-xs">
              Date
            </label>
            <input
              id="tx-date"
              type="date"
              value={form.date}
              onChange={(e) =>
                setForm((prev) => ({ ...prev, date: e.target.value }))
              }
              className={`w-full px-md py-sm rounded-md border text-body focus:outline-none focus:ring-2 focus:ring-border-focus transition-colors ${
                errors.date ? "border-error" : "border-border"
              }`}
              required
            />
            {errors.date && (
              <p className="text-caption text-error mt-xs">{errors.date}</p>
            )}
          </div>

          {/* Category */}
          <div>
            <label htmlFor="tx-category" className="block text-body-small text-text-secondary mb-xs">
              Category
            </label>
            <div className="relative">
              <select
                id="tx-category"
                value={form.category_id || ""}
                onChange={(e) =>
                  setForm((prev) => ({
                    ...prev,
                    category_id: e.target.value
                      ? parseInt(e.target.value)
                      : null,
                  }))
                }
                className="w-full px-md py-sm rounded-md border border-border text-body focus:outline-none focus:ring-2 focus:ring-border-focus transition-colors appearance-none bg-surface"
              >
                <option value="">Select category...</option>
                {filteredCategories.map((cat) => (
                  <option key={cat.id} value={cat.id}>
                    {cat.icon ? `${cat.icon} ` : ""}
                    {cat.name}
                  </option>
                ))}
              </select>
              {categorizing && (
                <Sparkles className="absolute right-md top-1/2 -translate-y-1/2 w-4 h-4 text-primary animate-pulse" />
              )}
            </div>
          </div>

          {/* Description */}
          <div>
            <label htmlFor="tx-description" className="block text-body-small text-text-secondary mb-xs">
              Description
            </label>
            <input
              id="tx-description"
              type="text"
              value={form.description || ""}
              onChange={(e) => handleDescriptionChange(e.target.value)}
              placeholder="e.g., Groceries at Shoprite"
              maxLength={500}
              className="w-full px-md py-sm rounded-md border border-border text-body focus:outline-none focus:ring-2 focus:ring-border-focus transition-colors"
            />
          </div>

          {/* Notes (edit mode or expanded) */}
          <div>
            <label htmlFor="tx-notes" className="block text-body-small text-text-secondary mb-xs">
              Notes (optional)
            </label>
            <textarea
              id="tx-notes"
              value={form.notes || ""}
              onChange={(e) =>
                setForm((prev) => ({ ...prev, notes: e.target.value }))
              }
              placeholder="Additional notes..."
              maxLength={1000}
              rows={2}
              className="w-full px-md py-sm rounded-md border border-border text-body focus:outline-none focus:ring-2 focus:ring-border-focus transition-colors resize-none"
            />
          </div>

          {errors.submit && (
            <div className="bg-error-light border border-error/20 rounded-md p-sm">
              <p className="text-caption text-error">{errors.submit}</p>
            </div>
          )}

          {/* Actions */}
          <div className="flex gap-sm pt-sm">
            <button
              type="button"
              onClick={onCancel}
              className="flex-1 py-sm px-md rounded-md border border-border text-text-secondary hover:bg-surface-hover transition-colors text-body font-medium"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="flex-1 py-sm px-md rounded-md bg-primary text-white hover:bg-primary-hover disabled:opacity-50 disabled:cursor-not-allowed transition-colors text-body font-medium flex items-center justify-center gap-sm"
            >
              {submitting ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : null}
              {isEdit ? "Update" : "Add"} Transaction
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
