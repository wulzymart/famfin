import { useState, useEffect, useCallback } from "react";
import {
  fetchSummary,
  fetchSpending,
  fetchCategories,
  fetchTrends,
  fetchSavingsSuggestions,
  fetchBudgetStatus,
} from "../../api/dashboard";
import type {
  Period,
  SummaryData,
  SpendingDataPoint,
  CategoryBreakdownItem,
  TrendDataPoint,
  SavingsSuggestion,
  BudgetStatus,
} from "../../types/dashboard";
import PeriodSelector from "./PeriodSelector";
import SummaryCards from "./SummaryCards";
import SpendingChart from "./SpendingChart";
import CategoryBreakdown from "./CategoryBreakdown";
import TrendChart from "./TrendChart";
import SavingsWidget from "./SavingsWidget";
import BudgetProgress from "./BudgetProgress";

interface DashboardState {
  summary: SummaryData | null;
  spending: SpendingDataPoint[] | null;
  categories: CategoryBreakdownItem[] | null;
  trends: TrendDataPoint[] | null;
  suggestions: SavingsSuggestion[] | null;
  budgets: BudgetStatus[] | null;
  loading: boolean;
  error: string | null;
}

export default function Dashboard() {
  const [period, setPeriod] = useState<Period>("monthly");
  const [state, setState] = useState<DashboardState>({
    summary: null,
    spending: null,
    categories: null,
    trends: null,
    suggestions: null,
    budgets: null,
    loading: true,
    error: null,
  });

  const loadData = useCallback(async () => {
    setState((prev) => ({ ...prev, loading: true, error: null }));
    try {
      const [summary, spending, categories, trends, suggestions, budgets] =
        await Promise.all([
          fetchSummary(period),
          fetchSpending(period),
          fetchCategories(period),
          fetchTrends(period),
          fetchSavingsSuggestions(),
          fetchBudgetStatus(),
        ]);
      setState({
        summary,
        spending,
        categories,
        trends,
        suggestions,
        budgets,
        loading: false,
        error: null,
      });
    } catch (err: any) {
      setState((prev) => ({
        ...prev,
        loading: false,
        error: err?.message ?? "Failed to load dashboard data",
      }));
    }
  }, [period]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleCategoryClick = useCallback((category: string) => {
    console.log("Filter by category:", category);
  }, []);

  return (
    <div className="min-h-screen bg-background">
      <div className="max-w-[1200px] mx-auto px-md py-lg space-y-lg">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-md">
          <div>
            <h1 className="text-heading-1 text-text-primary">Dashboard</h1>
            <p className="text-body-small text-text-secondary mt-xs">
              Your family financial overview
            </p>
          </div>
          <PeriodSelector value={period} onChange={setPeriod} />
        </div>

        {state.error && !state.loading && (
          <div className="bg-error-light border border-error/20 rounded-lg p-md">
            <p className="text-error text-body-small">{state.error}</p>
            <button
              onClick={loadData}
              className="mt-sm text-caption text-primary hover:text-primary-hover underline"
            >
              Retry
            </button>
          </div>
        )}

        <SummaryCards
          data={state.summary}
          loading={state.loading}
          error={state.error}
        />

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-lg">
          <SpendingChart
            data={state.spending}
            loading={state.loading}
            error={state.error}
          />
          <CategoryBreakdown
            data={state.categories}
            loading={state.loading}
            error={state.error}
            onCategoryClick={handleCategoryClick}
          />
        </div>

        <TrendChart
          data={state.trends}
          loading={state.loading}
          error={state.error}
        />

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-lg">
          <SavingsWidget
            data={state.suggestions}
            loading={state.loading}
            error={null}
          />
          <BudgetProgress
            data={state.budgets}
            loading={state.loading}
            error={null}
          />
        </div>
      </div>
    </div>
  );
}
