import { useState } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { formatNgn } from "../../utils/format";
import type { SpendingDataPoint } from "../../types/dashboard";

interface SpendingChartProps {
  data: SpendingDataPoint[] | null;
  loading: boolean;
  error: string | null;
}

function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-surface border border-border rounded-md shadow-md p-sm">
      <p className="text-caption text-text-secondary mb-xs">{label}</p>
      <p className="text-body font-mono text-error">
        {formatNgn(payload[0].value)}
      </p>
    </div>
  );
}

export default function SpendingChart({
  data,
  loading,
  error,
}: SpendingChartProps) {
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
          Spending Trend
        </h3>
        <div className="bg-error-light border border-error/20 rounded-md p-md">
          <p className="text-error text-body-small">
            Failed to load chart: {error}
          </p>
        </div>
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <h3 className="text-heading-3 text-text-primary mb-md">
          Spending Trend
        </h3>
        <div className="flex items-center justify-center h-64 text-text-muted text-body-small">
          No spending data for this period
        </div>
      </div>
    );
  }

  return (
    <div className="bg-surface rounded-lg shadow-sm p-md">
      <h3 className="text-heading-3 text-text-primary mb-md">
        Spending Trend
      </h3>
      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart
            data={data}
            margin={{ top: 5, right: 10, left: 10, bottom: 5 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
            <XAxis
              dataKey="date"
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
            <Line
              type="monotone"
              dataKey="amount"
              stroke="#DC2626"
              strokeWidth={2}
              dot={{ r: 3, fill: "#DC2626" }}
              activeDot={{ r: 5, fill: "#DC2626" }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
