export interface Transaction {
  id: number;
  user_id: number;
  category_id: number | null;
  type: "income" | "expense";
  amount: number;
  description: string | null;
  date: string;
  source: "manual" | "receipt" | "telegram" | "import";
  receipt_id: number | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface TransactionCreate {
  category_id?: number | null;
  type: "income" | "expense";
  amount: number;
  description?: string | null;
  date: string;
  source?: "manual" | "receipt" | "telegram" | "import";
  notes?: string | null;
}

export interface TransactionUpdate {
  category_id?: number | null;
  type?: "income" | "expense";
  amount?: number;
  description?: string | null;
  date?: string;
  source?: "manual" | "receipt" | "telegram" | "import";
  notes?: string | null;
}

export interface TransactionFilters {
  date_from?: string;
  date_to?: string;
  category_id?: number;
  type?: "income" | "expense" | "all";
  source?: string;
  search?: string;
  page?: number;
  limit?: number;
}

export interface PaginatedTransactions {
  transactions: Transaction[];
  total: number;
  page: number;
  pages: number;
}

export interface TransactionSummary {
  total_income: number;
  total_expense: number;
  net: number;
  transaction_count: number;
}
