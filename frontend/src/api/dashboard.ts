import client from "../api/client";
import type {
  Period,
  SummaryData,
  SpendingDataPoint,
  CategoryBreakdownItem,
  TrendDataPoint,
  SavingsSuggestion,
  BudgetStatus,
} from "../types/dashboard";

export async function fetchSummary(period: Period): Promise<SummaryData> {
  const { data } = await client.get<SummaryData>("/dashboard/summary", {
    params: { period },
  });
  return data;
}

export async function fetchSpending(
  period: Period
): Promise<SpendingDataPoint[]> {
  const { data } = await client.get<SpendingDataPoint[]>(
    "/dashboard/spending",
    { params: { period } }
  );
  return data;
}

export async function fetchCategories(
  period: Period
): Promise<CategoryBreakdownItem[]> {
  const { data } = await client.get<CategoryBreakdownItem[]>(
    "/dashboard/categories",
    { params: { period } }
  );
  return data;
}

export async function fetchTrends(period: Period): Promise<TrendDataPoint[]> {
  const { data } = await client.get<TrendDataPoint[]>(
    "/dashboard/trends",
    { params: { period } }
  );
  return data;
}

export async function fetchSavingsSuggestions(): Promise<SavingsSuggestion[]> {
  const { data } = await client.get<SavingsSuggestion[]>(
    "/dashboard/savings-suggestions"
  );
  return data;
}

export async function fetchBudgetStatus(): Promise<BudgetStatus[]> {
  const { data } = await client.get<BudgetStatus[]>("/budgets/status");
  return data;
}
