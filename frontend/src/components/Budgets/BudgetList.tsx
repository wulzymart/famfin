import React, { useState, useEffect, useCallback } from "react";
import client from "../api/client";
import { formatNgn, formatPercent } from "../utils/format";
import BudgetForm from "./BudgetForm";

interface Budget {
  id: number;
  name: string;
  amount: number;
  category: string | null;
  period: string;
  start_date: string;
  end_date: string;
  alert_threshold: number;
  spent: number;
}

function getProgressColor(pct: number): string {
  if (pct > 100) return "bg-red-500";
  if (pct >= 80) return "bg-amber-500";
  return "bg-green-500";
}

function getProgressTextColor(pct: number): string {
  if (pct > 100) return "text-red-600 dark:text-red-400";
  if (pct >= 80) return "text-amber-600 dark:text-amber-400";
  return "text-green-600 dark:text-green-400";
}

export default function BudgetList(): React.ReactElement {
  const [budgets, setBudgets] = useState<Budget[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editingBudget, setEditingBudget] = useState<Budget | null>(null);
  const [showForm, setShowForm] = useState(false);

  const fetchBudgets = useCallback(async () => {
    try {
      setLoading(true);
      const res = await client.get("/budgets");
      setBudgets(res.data);
      setError(null);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load budgets");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchBudgets();
  }, [fetchBudgets]);

  async function deleteBudget(id: number) {
    if (!window.confirm("Delete this budget?")) return;
    try {
      await client.delete(`/budgets/${id}`);
      setBudgets((prev) => prev.filter((b) => b.id !== id));
    } catch {
      // silent fail
    }
  }

  function handleEdit(budget: Budget) {
    setEditingBudget(budget);
    setShowForm(true);
  }

  function handleCreate() {
    setEditingBudget(null);
    setShowForm(true);
  }

  function handleFormClose() {
    setShowForm(false);
    setEditingBudget(null);
    fetchBudgets();
  }

  if (loading) {
    return (
      <div className="p-4 space-y-3">
        {[1, 2, 3].map((i) => (
          <div key={i} className="h-24 bg-slate-200 dark:bg-slate-700 rounded-lg animate-pulse" />
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-4 text-red-600 dark:text-red-400" role="alert">
        {error}
      </div>
    );
  }

  return (
    <div className="p-4 max-w-3xl mx-auto">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-semibold text-slate-900 dark:text-white">Budgets</h2>
        <button
          onClick={handleCreate}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-md text-sm font-medium transition-colors"
        >
          + New Budget
        </button>
      </div>

      {showForm && (
        <div className="mb-6">
          <BudgetForm budget={editingBudget} onClose={handleFormClose} />
        </div>
      )}

      {budgets.length === 0 ? (
        <p className="text-slate-500 dark:text-slate-400 text-sm text-center py-8">
          No budgets yet. Create one to start tracking your spending.
        </p>
      ) : (
        <div className="space-y-4">
          {budgets.map((budget) => {
            const pct = budget.amount > 0 ? (budget.spent / budget.amount) * 100 : 0;
            const remaining = budget.amount - budget.spent;

            return (
              <div
                key={budget.id}
                className="bg-white dark:bg-slate-800 rounded-lg shadow-sm border border-slate-200 dark:border-slate-700 p-4"
              >
                <div className="flex items-start justify-between mb-2">
                  <div>
                    <h3 className="text-sm font-semibold text-slate-900 dark:text-white">
                      {budget.name}
                    </h3>
                    <p className="text-xs text-slate-500 dark:text-slate-400">
                      {budget.category || "All categories"} · {budget.period}
                    </p>
                  </div>
                  <div className="flex gap-1">
                    <button
                      onClick={() => handleEdit(budget)}
                      className="p-1.5 text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 transition-colors"
                      aria-label={`Edit ${budget.name}`}
                    >
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                      </svg>
                    </button>
                    <button
                      onClick={() => deleteBudget(budget.id)}
                      className="p-1.5 text-slate-400 hover:text-red-500 transition-colors"
                      aria-label={`Delete ${budget.name}`}
                    >
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                      </svg>
                    </button>
                  </div>
                </div>

                <div className="mb-1 flex items-baseline justify-between">
                  <span className="text-sm font-mono text-slate-900 dark:text-white">
                    {formatNgn(budget.spent)}
                  </span>
                  <span className="text-xs text-slate-500 dark:text-slate-400 font-mono">
                    of {formatNgn(budget.amount)}
                  </span>
                </div>

                <div className="w-full h-2 bg-slate-200 dark:bg-slate-700 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all ${getProgressColor(pct)}`}
                    style={{ width: `${Math.min(pct, 100)}%` }}
                  />
                </div>

                <div className="mt-1 flex items-baseline justify-between">
                  <span className={`text-xs font-medium ${getProgressTextColor(pct)}`}>
                    {formatPercent(pct)}
                  </span>
                  <span className="text-xs text-slate-500 dark:text-slate-400">
                    {remaining >= 0
                      ? `${formatNgn(remaining)} remaining`
                      : `${formatNgn(Math.abs(remaining))} over`}
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
