import { formatNgn } from "../../utils/format";
import type { BudgetStatus } from "../../types/dashboard";

interface BudgetProgressProps {
  data: BudgetStatus[] | null;
  loading: boolean;
  error: string | null;
}

function getProgressColor(pct: number): string {
  if (pct > 100) return "bg-error";
  if (pct >= 80) return "bg-warning";
  return "bg-success";
}

function getProgressTextColor(pct: number): string {
  if (pct > 100) return "text-error";
  if (pct >= 80) return "text-warning";
  return "text-success";
}

function BudgetBar({ budget }: { budget: BudgetStatus }) {
  const pct = budget.budgetAmount > 0
    ? Math.min((budget.spentAmount / budget.budgetAmount) * 100, 100)
    : 0;
  const isOver = budget.spentAmount > budget.budgetAmount;

  return (
    <div className="space-y-xs">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-sm min-w-0">
          <div
            className="w-2.5 h-2.5 rounded-full shrink-0"
            style={{ backgroundColor: budget.color }}
          />
          <span className="text-body-small text-text-primary truncate">
            {budget.name}
          </span>
        </div>
        <span
          className={`text-caption font-mono ${getProgressTextColor(
            isOver ? 101 : pct
          )}`}
        >
          {formatNgn(budget.spentAmount)} / {formatNgn(budget.budgetAmount)}
        </span>
      </div>
      <div className="h-2 bg-border rounded-full overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-300 ${getProgressColor(isOver ? 101 : pct)}`}
          style={{ width: `${pct}%` }}
          role="progressbar"
          aria-valuenow={pct}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-label={`${budget.name} budget progress`}
        />
      </div>
      {isOver && (
        <p className="text-caption text-error">
          Over budget by {formatNgn(budget.spentAmount - budget.budgetAmount)}
        </p>
      )}
    </div>
  );
}

export default function BudgetProgress({
  data,
  loading,
  error,
}: BudgetProgressProps) {
  if (loading) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <div className="h-4 bg-border rounded w-1/3 mb-md animate-pulse" />
        <div className="space-y-md">
          {[1, 2, 3].map((i) => (
            <div key={i} className="space-y-xs">
              <div className="h-3 bg-border rounded w-2/3 animate-pulse" />
              <div className="h-2 bg-border rounded-full animate-pulse" />
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <h3 className="text-heading-3 text-text-primary mb-md">
          Budget Progress
        </h3>
        <div className="bg-error-light border border-error/20 rounded-md p-md">
          <p className="text-error text-body-small">
            Failed to load budgets: {error}
          </p>
        </div>
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <h3 className="text-heading-3 text-text-primary mb-md">
          Budget Progress
        </h3>
        <div className="flex items-center justify-center h-32 text-text-muted text-body-small">
          No active budgets
        </div>
      </div>
    );
  }

  return (
    <div className="bg-surface rounded-lg shadow-sm p-md">
      <h3 className="text-heading-3 text-text-primary mb-md">
        Budget Progress
      </h3>
      <div className="space-y-md">
        {data.map((budget) => (
          <BudgetBar key={budget.id} budget={budget} />
        ))}
      </div>
    </div>
  );
}
