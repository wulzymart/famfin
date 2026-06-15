import React, { useState, FormEvent, useEffect } from "react";
import client from "../api/client";

interface Budget {
  id: number;
  name: string;
  amount: number;
  category: string | null;
  period: string;
  start_date: string;
  end_date: string;
  alert_threshold: number;
}

interface BudgetFormProps {
  budget: Budget | null;
  onClose: () => void;
}

const PERIODS = ["weekly", "monthly", "quarterly", "yearly"];
const CATEGORIES = [
  "Food & Groceries",
  "Transportation",
  "Utilities",
  "Entertainment",
  "Healthcare",
  "Education",
  "Clothing",
  "Housing",
  "Savings",
  "Other",
];

export default function BudgetForm({ budget, onClose }: BudgetFormProps): React.ReactElement {
  const [name, setName] = useState("");
  const [amount, setAmount] = useState("");
  const [category, setCategory] = useState("");
  const [period, setPeriod] = useState("monthly");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [alertThreshold, setAlertThreshold] = useState("80");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (budget) {
      setName(budget.name);
      setAmount(String(budget.amount));
      setCategory(budget.category || "");
      setPeriod(budget.period);
      setStartDate(budget.start_date?.slice(0, 10) || "");
      setEndDate(budget.end_date?.slice(0, 10) || "");
      setAlertThreshold(String(budget.alert_threshold));
    }
  }, [budget]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);

    const payload = {
      name: name.trim(),
      amount: parseFloat(amount),
      category: category || null,
      period,
      start_date: startDate,
      end_date: endDate,
      alert_threshold: parseFloat(alertThreshold) || 80,
    };

    try {
      if (budget) {
        await client.put(`/budgets/${budget.id}`, payload);
      } else {
        await client.post("/budgets", payload);
      }
      onClose();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to save budget");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="bg-white dark:bg-slate-800 rounded-lg shadow-sm border border-slate-200 dark:border-slate-700 p-4">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-slate-900 dark:text-white">
          {budget ? "Edit Budget" : "New Budget"}
        </h3>
        <button
          onClick={onClose}
          className="p-1 text-slate-400 hover:text-slate-600 dark:hover:text-slate-300"
          aria-label="Close form"
        >
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      {error && (
        <div className="mb-3 p-2 rounded-md bg-red-50 dark:bg-red-900/30 text-red-700 dark:text-red-400 text-xs" role="alert">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-3">
        <div>
          <label htmlFor="budget-name" className="block text-xs font-medium text-slate-700 dark:text-slate-300 mb-1">
            Budget Name
          </label>
          <input
            id="budget-name"
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
            className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="e.g., Monthly Groceries"
          />
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div>
            <label htmlFor="budget-amount" className="block text-xs font-medium text-slate-700 dark:text-slate-300 mb-1">
              Amount (₦)
            </label>
            <input
              id="budget-amount"
              type="number"
              value={amount}
              onChange={(e) => setAmount(e.target.value)}
              required
              min="0"
              step="0.01"
              className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="50000"
            />
          </div>
          <div>
            <label htmlFor="budget-period" className="block text-xs font-medium text-slate-700 dark:text-slate-300 mb-1">
              Period
            </label>
            <select
              id="budget-period"
              value={period}
              onChange={(e) => setPeriod(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {PERIODS.map((p) => (
                <option key={p} value={p}>
                  {p.charAt(0).toUpperCase() + p.slice(1)}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div>
          <label htmlFor="budget-category" className="block text-xs font-medium text-slate-700 dark:text-slate-300 mb-1">
            Category (optional)
          </label>
          <select
            id="budget-category"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">All Categories</option>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div>
            <label htmlFor="budget-start" className="block text-xs font-medium text-slate-700 dark:text-slate-300 mb-1">
              Start Date
            </label>
            <input
              id="budget-start"
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div>
            <label htmlFor="budget-end" className="block text-xs font-medium text-slate-700 dark:text-slate-300 mb-1">
              End Date
            </label>
            <input
              id="budget-end"
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        <div>
          <label htmlFor="budget-threshold" className="block text-xs font-medium text-slate-700 dark:text-slate-300 mb-1">
            Alert Threshold (%)
          </label>
          <input
            id="budget-threshold"
            type="number"
            value={alertThreshold}
            onChange={(e) => setAlertThreshold(e.target.value)}
            min="0"
            max="100"
            className="w-full px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="80"
          />
        </div>

        <div className="flex gap-2 pt-2">
          <button
            type="submit"
            disabled={loading}
            className="flex-1 py-2 px-4 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white text-sm font-medium rounded-md transition-colors"
          >
            {loading ? "Saving..." : budget ? "Update Budget" : "Create Budget"}
          </button>
          <button
            type="button"
            onClick={onClose}
            className="py-2 px-4 border border-slate-300 dark:border-slate-600 text-slate-700 dark:text-slate-300 text-sm font-medium rounded-md hover:bg-slate-50 dark:hover:bg-slate-700 transition-colors"
          >
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}
