export interface Category {
  id: number;
  user_id: number | null;
  name: string;
  type: "income" | "expense";
  icon: string | null;
  color: string | null;
  budget_limit: number | null;
  is_active: boolean;
  created_at: string;
}
