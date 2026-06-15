import { useState } from "react";
import { Calendar } from "lucide-react";
import type { Period } from "../../types/dashboard";

interface PeriodSelectorProps {
  value: Period;
  onChange: (period: Period) => void;
}

const PERIODS: { label: string; value: Period }[] = [
  { label: "Daily", value: "daily" },
  { label: "Weekly", value: "weekly" },
  { label: "Monthly", value: "monthly" },
  { label: "Yearly", value: "yearly" },
];

export default function PeriodSelector({
  value,
  onChange,
}: PeriodSelectorProps) {
  const [showCustom, setShowCustom] = useState(false);
  const [customFrom, setCustomFrom] = useState("");
  const [customTo, setCustomTo] = useState("");

  return (
    <div className="flex flex-col sm:flex-row items-start sm:items-center gap-sm">
      <div className="flex bg-surface border border-border rounded-md overflow-hidden">
        {PERIODS.map((period) => (
          <button
            key={period.value}
            onClick={() => {
              onChange(period.value);
              setShowCustom(false);
            }}
            className={`px-md py-sm text-body-small font-medium transition-colors ${
              value === period.value && !showCustom
                ? "bg-primary text-white"
                : "text-text-secondary hover:bg-surface-hover"
            }`}
            aria-pressed={value === period.value && !showCustom}
          >
            {period.label}
          </button>
        ))}
      </div>

      <button
        onClick={() => setShowCustom(!showCustom)}
        className={`flex items-center gap-xs px-md py-sm text-body-small rounded-md border transition-colors ${
          showCustom
            ? "bg-primary text-white border-primary"
            : "bg-surface text-text-secondary border-border hover:bg-surface-hover"
        }`}
        aria-label="Custom date range"
      >
        <Calendar className="w-4 h-4" />
        Custom
      </button>

      {showCustom && (
        <div className="flex items-center gap-sm bg-surface border border-border rounded-md p-sm">
          <input
            type="date"
            value={customFrom}
            onChange={(e) => setCustomFrom(e.target.value)}
            className="text-body-small border border-border rounded-sm px-sm py-1 text-text-primary bg-background"
            aria-label="From date"
          />
          <span className="text-text-muted text-caption">to</span>
          <input
            type="date"
            value={customTo}
            onChange={(e) => setCustomTo(e.target.value)}
            className="text-body-small border border-border rounded-sm px-sm py-1 text-text-primary bg-background"
            aria-label="To date"
          />
          <button
            onClick={() => {
              if (customFrom && customTo) {
                onChange("daily");
              }
            }}
            disabled={!customFrom || !customTo}
            className="px-sm py-1 text-caption bg-primary text-white rounded-sm disabled:opacity-50 disabled:cursor-not-allowed hover:bg-primary-hover transition-colors"
          >
            Apply
          </button>
        </div>
      )}
    </div>
  );
}
