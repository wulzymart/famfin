import { useState } from "react";
import {
  Search,
  Filter,
  ChevronDown,
  ChevronUp,
  X,
} from "lucide-react";
import type { TransactionFilters } from "../../types/transaction";
import type { Category } from "../../types/category";

interface TransactionFilterProps {
  filters: TransactionFilters;
  onChange: (filters: TransactionFilters) => void;
  categories: Category[];
}

export default function TransactionFilter({
  filters,
  onChange,
  categories,
}: TransactionFilterProps) {
  const [expanded, setExpanded] = useState(false);

  const update = (partial: Partial<TransactionFilters>) =>
    onChange({ ...filters, ...partial, page: 1 });

  const hasActiveFilters =
    filters.category_id ||
    filters.type !== "all" ||
    filters.source ||
    filters.date_from ||
    filters.date_to;

  const clearFilters = () =>
    onChange({
      ...filters,
      category_id: undefined,
      type: "all",
      source: undefined,
      date_from: undefined,
      date_to: undefined,
      search: undefined,
      page: 1,
    });

  return (
    <div className="bg-surface rounded-lg shadow-sm">
      {/* Mobile toggle + search row */}
      <div className="p-md flex items-center gap-sm">
        <div className="relative flex-1">
          <Search className="absolute left-sm top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
          <input
            type="search"
            value={filters.search || ""}
            onChange={(e) => update({ search: e.target.value || undefined })}
            placeholder="Search transactions..."
            className="w-full pl-lg pr-sm py-sm rounded-md border border-border text-body focus:outline-none focus:ring-2 focus:ring-border-focus transition-colors"
            aria-label="Search transactions"
          />
        </div>
        <button
          onClick={() => setExpanded(!expanded)}
          className={`flex items-center gap-xs px-sm py-sm rounded-md border transition-colors md:hidden ${
            hasActiveFilters
              ? "border-primary text-primary bg-primary-light"
              : "border-border text-text-secondary hover:bg-surface-hover"
          }`}
          aria-expanded={expanded}
          aria-label="Toggle filters"
        >
          <Filter className="w-4 h-4" />
          {expanded ? (
            <ChevronUp className="w-4 h-4" />
          ) : (
            <ChevronDown className="w-4 h-4" />
          )}
        </button>
      </div>

      {/* Filter bar — always visible on desktop, collapsible on mobile */}
      <div
        className={`px-md pb-md space-y-sm ${
          expanded ? "block" : "hidden md:block md:space-y-0 md:flex md:items-center md:gap-sm"
        }`}
      >
        {/* Type toggle */}
        <div
          className={`flex gap-xs ${expanded ? "" : "flex-shrink-0"}`}
          role="radiogroup"
          aria-label="Filter by type"
        >
          {(["all", "expense", "income"] as const).map((t) => (
            <button
              key={t}
              role="radio"
              aria-checked={filters.type === t}
              onClick={() => update({ type: t })}
              className={`px-sm py-xs rounded-md text-body-small font-medium transition-colors capitalize ${
                filters.type === t
                  ? "bg-primary-light text-primary"
                  : "text-text-secondary hover:bg-surface-hover"
              }`}
            >
              {t}
            </button>
          ))}
        </div>

        {/* Date range */}
        <div className={`flex gap-sm ${expanded ? "" : "flex-shrink-0"}`}>
          <div>
            <label
              htmlFor="filter-date-from"
              className="sr-only"
            >
              From date
            </label>
            <input
              id="filter-date-from"
              type="date"
              value={filters.date_from || ""}
              onChange={(e) =>
                update({ date_from: e.target.value || undefined })
              }
              className="px-sm py-xs rounded-md border border-border text-body-small focus:outline-none focus:ring-2 focus:ring-border-focus bg-surface"
              aria-label="Filter from date"
            />
          </div>
          <span className="text-text-muted self-center">—</span>
          <div>
            <label htmlFor="filter-date-to" className="sr-only">
              To date
            </label>
            <input
              id="filter-date-to"
              type="date"
              value={filters.date_to || ""}
              onChange={(e) =>
                update({ date_to: e.target.value || undefined })
              }
              className="px-sm py-xs rounded-md border border-border text-body-small focus:outline-none focus:ring-2 focus:ring-border-focus bg-surface"
              aria-label="Filter to date"
            />
          </div>
        </div>

        {/* Category dropdown */}
        <div className={expanded ? "" : "flex-shrink-0"}>
          <select
            value={filters.category_id || ""}
            onChange={(e) =>
              update({
                category_id: e.target.value
                  ? parseInt(e.target.value)
                  : undefined,
              })
            }
            className="px-sm py-xs rounded-md border border-border text-body-small focus:outline-none focus:ring-2 focus:ring-border-focus bg-surface appearance-none"
            aria-label="Filter by category"
          >
            <option value="">All Categories</option>
            {categories.map((cat) => (
              <option key={cat.id} value={cat.id}>
                {cat.icon ? `${cat.icon} ` : ""}
                {cat.name}
              </option>
            ))}
          </select>
        </div>

        {/* Source filter */}
        <div className={expanded ? "" : "flex-shrink-0"}>
          <select
            value={filters.source || ""}
            onChange={(e) =>
              update({ source: e.target.value || undefined })
            }
            className="px-sm py-xs rounded-md border border-border text-body-small focus:outline-none focus:ring-2 focus:ring-border-focus bg-surface appearance-none"
            aria-label="Filter by source"
          >
            <option value="">All Sources</option>
            <option value="manual">Manual</option>
            <option value="receipt">Receipt</option>
            <option value="telegram">Telegram</option>
            <option value="import">Import</option>
          </select>
        </div>

        {hasActiveFilters && (
          <button
            onClick={clearFilters}
            className={`flex items-center gap-xs text-body-small text-error hover:text-error/80 transition-colors ${
              expanded ? "" : "flex-shrink-0"
            }`}
          >
            <X className="w-3 h-3" />
            Clear
          </button>
        )}
      </div>
    </div>
  );
}
