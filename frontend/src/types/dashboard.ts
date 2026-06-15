export type Period = "daily" | "weekly" | "monthly" | "yearly";

export interface SummaryData {
  income: number;
  expense: number;
  savings: number;
  incomeTrend: number;
  expenseTrend: number;
  savingsTrend: number;
}

export interface SpendingDataPoint {
  date: string;
  amount: number;
}

export interface CategoryBreakdownItem {
  name: string;
  value: number;
  color: string;
  icon?: string;
}

export interface TrendDataPoint {
  month: string;
  income: number;
  expense: number;
}

export interface SavingsSuggestion {
  id: string;
  message: string;
  category: string;
  potentialSavings: number;
  color: string;
}

export interface BudgetStatus {
  id: string;
  name: string;
  category: string;
  budgetAmount: number;
  spentAmount: number;
  color: string;
}

export interface DashboardData {
  summary: SummaryData;
  spending: SpendingDataPoint[];
  categories: CategoryBreakdownItem[];
  trends: TrendDataPoint[];
  suggestions: SavingsSuggestion[];
  budgets: BudgetStatus[];
}
