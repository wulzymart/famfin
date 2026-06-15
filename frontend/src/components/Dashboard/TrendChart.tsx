import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { formatNgn } from "../../utils/format";
import type { TrendDataPoint } from "../../types/dashboard";

interface TrendChartProps {
  data: TrendDataPoint[] | null;
  loading: boolean;
  error: string | null;
}

function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-surface border border-border rounded-md shadow-md p-sm">
      <p className="text-caption text-text-secondary mb-xs">{label}</p>
      {payload.map((entry: any, i: number) => (
        <p key={i} className="text-body font-mono" style={{ color: entry.color }}>
          {entry.name}: {formatNgn(entry.value)}
        </p>
      ))}
    </div>
  );
}

export default function TrendChart({
  data,
  loading,
  error,
}: TrendChartProps) {
  if (loading) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <div className="h-4 bg-border rounded w-1/4 mb-md animate-pulse" />
        <div className="h-64 bg-border/50 rounded animate-pulse" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <h3 className="text-heading-3 text-text-primary mb-md">
          Income vs Expenses
        </h3>
        <div className="bg-error-light border border-error/20 rounded-md p-md">
          <p className="text-error text-body-small">
            Failed to load trends: {error}
          </p>
        </div>
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <h3 className="text-heading-3 text-text-primary mb-md">
          Income vs Expenses
        </h3>
        <div className="flex items-center justify-center h-64 text-text-muted text-body-small">
          No trend data for this period
        </div>
      </div>
    );
  }

  return (
    <div className="bg-surface rounded-lg shadow-sm p-md">
      <h3 className="text-heading-3 text-text-primary mb-md">
        Income vs Expenses
      </h3>
      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={data}
            margin={{ top: 5, right: 10, left: 10, bottom: 5 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
            <XAxis
              dataKey="month"
              tick={{ fontSize: 11, fill: "#94A3B8" }}
              tickLine={false}
              axisLine={{ stroke: "#E2E8F0" }}
            />
            <YAxis
              tick={{ fontSize: 11, fill: "#94A3B8" }}
              tickLine={false}
              axisLine={{ stroke: "#E2E8F0" }}
              tickFormatter={(v: number) => `₦${(v / 1000).toFixed(0)}K`}
            />
            <Tooltip content={<CustomTooltip />} />
            <Legend
              formatter={(value: string) => (
                <span className="text-caption text-text-secondary">
                  {value}
                </span>
              )}
            />
            <Bar
              dataKey="income"
              name="Income"
              fill="#16A34A"
              radius={[4, 4, 0, 0]}
            />
            <Bar
              dataKey="expense"
              name="Expense"
              fill="#DC2626"
              radius={[4, 4, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
