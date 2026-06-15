import { Lightbulb, ChevronRight } from "lucide-react";
import { formatNgn } from "../../utils/format";
import type { SavingsSuggestion } from "../../types/dashboard";

interface SavingsWidgetProps {
  data: SavingsSuggestion[] | null;
  loading: boolean;
  error: string | null;
}

export default function SavingsWidget({
  data,
  loading,
  error,
}: SavingsWidgetProps) {
  if (loading) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <div className="h-4 bg-border rounded w-1/3 mb-md animate-pulse" />
        <div className="space-y-sm">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-16 bg-border/50 rounded animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <h3 className="text-heading-3 text-text-primary mb-md flex items-center gap-sm">
          <Lightbulb className="w-5 h-5 text-warning" />
          Savings Tips
        </h3>
        <div className="bg-error-light border border-error/20 rounded-md p-md">
          <p className="text-error text-body-small">
            Failed to load suggestions: {error}
          </p>
        </div>
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="bg-surface rounded-lg shadow-sm p-md">
        <h3 className="text-heading-3 text-text-primary mb-md flex items-center gap-sm">
          <Lightbulb className="w-5 h-5 text-warning" />
          Savings Tips
        </h3>
        <div className="flex items-center justify-center h-32 text-text-muted text-body-small">
          No suggestions available right now
        </div>
      </div>
    );
  }

  return (
    <div className="bg-surface rounded-lg shadow-sm p-md">
      <h3 className="text-heading-3 text-text-primary mb-md flex items-center gap-sm">
        <Lightbulb className="w-5 h-5 text-warning" />
        Savings Tips
      </h3>
      <div className="space-y-sm">
        {data.map((suggestion) => (
          <div
            key={suggestion.id}
            className="flex items-start gap-sm p-sm rounded-md border border-border hover:bg-surface-hover transition-colors cursor-pointer group"
          >
            <div
              className="w-2 h-2 rounded-full mt-2 shrink-0"
              style={{ backgroundColor: suggestion.color }}
            />
            <div className="flex-1 min-w-0">
              <p className="text-body-small text-text-primary leading-relaxed">
                {suggestion.message}
              </p>
              <div className="flex items-center gap-sm mt-xs">
                <span
                  className="text-caption px-sm py-0.5 rounded-sm"
                  style={{
                    backgroundColor: `${suggestion.color}20`,
                    color: suggestion.color,
                  }}
                >
                  {suggestion.category}
                </span>
                <span className="text-caption font-mono text-success">
                  Save {formatNgn(suggestion.potentialSavings)}
                </span>
              </div>
            </div>
            <ChevronRight className="w-4 h-4 text-text-muted group-hover:text-text-secondary transition-colors shrink-0 mt-1" />
          </div>
        ))}
      </div>
    </div>
  );
}
