import client from "../api/client";
import type {
  Transaction,
  TransactionCreate,
  TransactionUpdate,
  TransactionFilters,
  PaginatedTransactions,
  TransactionSummary,
} from "../types/transaction";
import type { Category } from "../types/category";

function toSnakeCaseParams(filters: TransactionFilters): Record<string, string | number> {
  const params: Record<string, string | number> = {};
  if (filters.date_from) params["date_from"] = filters.date_from;
  if (filters.date_to) params["date_to"] = filters.date_to;
  if (filters.category_id) params["category_id"] = filters.category_id;
  if (filters.type && filters.type !== "all") params["type"] = filters.type;
  if (filters.source) params["source"] = filters.source;
  if (filters.search) params["search"] = filters.search;
  if (filters.page) params["page"] = filters.page;
  if (filters.limit) params["limit"] = filters.limit;
  return params;
}

export async function fetchTransactions(
  filters: TransactionFilters = {}
): Promise<PaginatedTransactions> {
  const params = toSnakeCaseParams(filters);
  const { data } = await client.get<PaginatedTransactions>("/transactions", {
    params,
  });
  return data;
}

export async function fetchTransaction(id: number): Promise<Transaction> {
  const { data } = await client.get<Transaction>(`/transactions/${id}`);
  return data;
}

export async function createTransaction(
  payload: TransactionCreate
): Promise<Transaction> {
  const { data } = await client.post<Transaction>("/transactions", payload);
  return data;
}

export async function updateTransaction(
  id: number,
  payload: TransactionUpdate
): Promise<Transaction> {
  const { data } = await client.put<Transaction>(`/transactions/${id}`, payload);
  return data;
}

export async function deleteTransaction(id: number): Promise<void> {
  await client.delete(`/transactions/${id}`);
}

export async function fetchTransactionSummary(
  period: string = "monthly"
): Promise<TransactionSummary> {
  const { data } = await client.get<TransactionSummary>(
    "/transactions/summary",
    { params: { period } }
  );
  return data;
}

export async function suggestCategory(
  description: string
): Promise<{ category_id: number | null; category_name: string }> {
  const { data } = await client.post<{ category_id: number | null; category_name: string }>(
    "/transactions/suggest-category",
    { description }
  );
  return data;
}

export async function fetchCategories(): Promise<Category[]> {
  const { data } = await client.get<Category[]>("/categories");
  return data;
}
