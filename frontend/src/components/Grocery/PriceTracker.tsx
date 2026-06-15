import React, { useState } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import client from "../api/client";
import { formatNgn } from "../utils/format";

interface PricePoint {
  date: string;
  price: number;
  store_name: string;
}

interface StoreSeries {
  store: string;
  data: { date: string; price: number }[];
}

const COLORS = ["#2563EB", "#16A34A", "#F59E0B", "#DC2626", "#8B5CF6", "#EC4899"];

export default function PriceTracker(): React.ReactElement {
  const [itemName, setItemName] = useState("");
  const [priceHistory, setPriceHistory] = useState<PricePoint[]>([]);
  const [chartData, setChartData] = useState<Record<string, Record<string, number>>>({});
  const [stores, setStores] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [searched, setSearched] = useState(false);

  async function searchPriceHistory() {
    if (!itemName.trim()) return;
    setLoading(true);
    setError(null);
    setSearched(true);
    try {
      const res = await client.get("/grocery/price-history", {
        params: { item_name: itemName.trim() },
      });
      const data: PricePoint[] = res.data;
      setPriceHistory(data);

      const storeSet = new Set<string>();
      const dateMap: Record<string, Record<string, number>> = {};

      data.forEach((point) => {
        storeSet.add(point.store_name);
        const dateKey = point.date.slice(0, 10);
        if (!dateMap[dateKey]) {
          dateMap[dateKey] = { date: dateKey };
        }
        dateMap[dateKey][point.store_name] = point.price;
      });

      setStores(Array.from(storeSet));
      setChartData(dateMap);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load price history");
    } finally {
      setLoading(false);
    }
  }

  const chartValues = Object.values(chartData).sort((a, b) =>
    String(a.date).localeCompare(String(b.date))
  );

  return (
    <div className="p-4 max-w-4xl mx-auto">
      <h2 className="text-xl font-semibold text-slate-900 dark:text-white mb-4">
        Price Tracker
      </h2>

      <div className="flex gap-2 mb-6">
        <input
          type="text"
          value={itemName}
          onChange={(e) => setItemName(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && searchPriceHistory()}
          placeholder="Search item (e.g., Rice 50kg)..."
          className="flex-1 px-3 py-2 border border-slate-300 dark:border-slate-600 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
        />
        <button
          onClick={searchPriceHistory}
          disabled={loading}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white rounded-md text-sm font-medium transition-colors"
        >
          {loading ? "Searching..." : "Search"}
        </button>
      </div>

      {error && (
        <div className="mb-4 p-3 rounded-md bg-red-50 dark:bg-red-900/30 text-red-700 dark:text-red-400 text-sm" role="alert">
          {error}
        </div>
      )}

      {loading && (
        <div className="animate-pulse h-64 bg-slate-200 dark:bg-slate-700 rounded-lg" />
      )}

      {!loading && searched && priceHistory.length === 0 && (
        <p className="text-slate-500 dark:text-slate-400 text-sm text-center py-8">
          No price history found for &quot;{itemName}&quot;. Try a different search term.
        </p>
      )}

      {!loading && chartValues.length > 0 && (
        <div className="bg-white dark:bg-slate-800 rounded-lg shadow-sm border border-slate-200 dark:border-slate-700 p-4">
          <h3 className="text-sm font-medium text-slate-700 dark:text-slate-300 mb-4">
            Price History: {itemName}
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartValues}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis
                  dataKey="date"
                  tick={{ fontSize: 11, fill: "#64748B" }}
                  tickFormatter={(v: string) => v.slice(5)}
                />
                <YAxis
                  tick={{ fontSize: 11, fill: "#64748B" }}
                  tickFormatter={(v: number) => `₦${v}`}
                />
                <Tooltip
                  formatter={(value: number) => formatNgn(value)}
                  contentStyle={{
                    backgroundColor: "var(--tooltip-bg, #fff)",
                    border: "1px solid #E2E8F0",
                    borderRadius: "8px",
                    fontSize: "12px",
                  }}
                />
                <Legend wrapperStyle={{ fontSize: "12px" }} />
                {stores.map((store, i) => (
                  <Line
                    key={store}
                    type="monotone"
                    dataKey={store}
                    stroke={COLORS[i % COLORS.length]}
                    strokeWidth={2}
                    dot={{ r: 3 }}
                    connectNulls
                  />
                ))}
              </LineChart>
            </ResponsiveContainer>
          </div>

          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-700">
                  <th className="text-left py-2 px-3 text-slate-500 dark:text-slate-400 font-medium">Date</th>
                  <th className="text-left py-2 px-3 text-slate-500 dark:text-slate-400 font-medium">Store</th>
                  <th className="text-right py-2 px-3 text-slate-500 dark:text-slate-400 font-medium">Price</th>
                </tr>
              </thead>
              <tbody>
                {priceHistory.slice(0, 20).map((point, i) => (
                  <tr key={i} className="border-b border-slate-100 dark:border-slate-700/50">
                    <td className="py-2 px-3 text-slate-700 dark:text-slate-300">
                      {point.date.slice(0, 10)}
                    </td>
                    <td className="py-2 px-3 text-slate-700 dark:text-slate-300">{point.store_name}</td>
                    <td className="py-2 px-3 text-right font-mono text-slate-900 dark:text-white">
                      {formatNgn(point.price)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
