import { useState } from "react";
import { TrendingUp, TrendingDown, Minus } from "lucide-react";
import { formatNgn, formatPercent } from "../../utils/format";
import type { SummaryData } from "../../types/dashboard";

interface SummaryCardsProps {
  data: SummaryData | null;
  loading: boolean;
  error: string | null;
}

interface CardProps {
  title: string;
  amount: number;
  trend: number;
  variant: "income" | "expense" | "savings";
  loading: boolean;
}

function Card({ title, amount, trend, variant, loading }: CardProps) {
  const variantStyles = {
    income: {
      bg: "bg-success-light",
      text: "text-success",
      icon: "text-success",
      border: "border-success/20",
    },
    expense: {
      bg: "bg-error-light",
      text: "text-error",
      icon: "text-error",
      border: "border-error/20",
    },
    savings: {
      bg: "bg-primary-light",
      text: "text-primary",
      icon: "text-primary",
      border: "border-primary/20",
    },
  };

  const styles = variantStyles[variant];

  if (loading) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md animate-pulse">
        <div className="h-3 bg-border rounded w-1/3 mb-sm" />
        <div className="h-6 bg-border rounded w-2/3 mb-sm" />
        <div className="h-3 bg-border rounded w-1/2" />
      </div>
    );
  }

  const TrendIcon =
    trend > 0 ? TrendingUp : trend < 0 ? TrendingDown : Minus;
  const trendColor =
    variant === "expense"
      ? trend > 0
        ? "text-error"
        : "text-success"
      : trend > 0
        ? "text-success"
        : "text-error";

  return (
    <div
      className={`${styles.bg} ${styles.border} border rounded-lg shadow-sm p-md transition-shadow hover:shadow-md`}
    >
      <p className="text-body-small text-text-secondary mb-xs">{title}</p>
      <p className={`text-heading-1 font-mono ${styles.text} mb-xs`}>
        {formatNgn(amount)}
      </p>
      <div className="flex items-center gap-xs">
        <TrendIcon className={`w-4 h-4 ${trendColor}`} />
        <span className={`text-caption ${trendColor}`}>
          {formatPercent(trend)} vs prev
        </span>
      </div>
    </div>
  );
}

export default function SummaryCards({
  data,
  loading,
  error,
}: SummaryCardsProps) {
  if (error) {
    return (
      <div className="bg-error-light border border-error/20 rounded-lg p-md">
        <p className="text-error text-body-small">
          Failed to load summary: {error}
        </p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 sm:grid-cols-3 gap-md">
      <Card
        title="Income"
        amount={data?.income ?? 0}
        trend={data?.incomeTrend ?? 0}
        variant="income"
        loading={loading}
      />
      <Card
        title="Expenses"
        amount={data?.expense ?? 0}
        trend={data?.expenseTrend ?? 0}
        variant="expense"
        loading={loading}
      />
      <Card
        title="Savings"
        amount={data?.savings ?? 0}
        trend={data?.savingsTrend ?? 0}
        variant="savings"
        loading={loading}
      />
    </div>
  );
}
