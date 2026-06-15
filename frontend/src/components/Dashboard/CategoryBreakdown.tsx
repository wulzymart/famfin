import { useState } from "react";
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { formatNgn } from "../../utils/format";
import type { CategoryBreakdownItem } from "../../types/dashboard";

interface CategoryBreakdownProps {
  data: CategoryBreakdownItem[] | null;
  loading: boolean;
  error: string | null;
  onCategoryClick?: (category: string) => void;
}

function CustomTooltip({ active, payload }: any) {
  if (!active || !payload?.length) return null;
  const item: CategoryBreakdownItem = payload[0].payload;
  const total = payload[0].payload._total as number;
  const pct = total > 0 ? ((item.value / total) * 100).toFixed(1) : "0";
  return (
    <div className="bg-surface border border-border rounded-md shadow-md p-sm">
      <p className="text-body-small font-medium text-text-primary">
        {item.name}
      </p>
      <p className="text-caption text-text-secondary">
        {formatNgn(item.value)} ({pct}%)
      </p>
    </div>
  );
}

export default function CategoryBreakdown({
  data,
  loading,
  error,
  onCategoryClick,
}: CategoryBreakdownProps) {
  const [activeIndex, setActiveIndex] = useState<number | null>(null);

  if (loading) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <div className="h-4 bg-border rounded w-1/3 mb-md animate-pulse" />
        <div className="h-64 bg-border/50 rounded-full animate-pulse mx-auto w-64" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <h3 className="text-heading-3 text-text-primary mb-md">
          Category Breakdown
        </h3>
        <div className="bg-error-light border border-error/20 rounded-md p-md">
          <p className="text-error text-body-small">
            Failed to load categories: {error}
          </p>
        </div>
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <h3 className="text-heading-3 text-text-primary mb-md">
          Category Breakdown
        </h3>
        <div className="flex items-center justify-center h-64 text-text-muted text-body-small">
          No category data for this period
        </div>
      </div>
    );
  }

  const total = data.reduce((sum, d) => sum + d.value, 0);
  const dataWithTotal = data.map((d) => ({ ...d, _total: total }));

  return (
    <div className="bg-surface rounded-lg shadow-sm p-md">
      <h3 className="text-heading-3 text-text-primary mb-md">
        Category Breakdown
      </h3>
      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={dataWithTotal}
              cx="50%"
              cy="50%"
              innerRadius={50}
              outerRadius={90}
              paddingAngle={2}
              dataKey="value"
              activeIndex={activeIndex ?? undefined}
              onClick={(_, index) => {
                setActiveIndex(index);
                onCategoryClick?.(data[index].name);
              }}
              className="cursor-pointer outline-none"
              onMouseEnter={(_, index) => setActiveIndex(index)}
              onMouseLeave={() => setActiveIndex(null)}
            >
              {dataWithTotal.map((entry, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={entry.color}
                  stroke="#FFFFFF"
                  strokeWidth={2}
                />
              ))}
            </Pie>
            <Tooltip content={<CustomTooltip />} />
            <Legend
              formatter={(value: string) => (
                <span className="text-caption text-text-secondary">
                  {value}
                </span>
              )}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
