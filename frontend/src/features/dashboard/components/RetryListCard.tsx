import { ChevronLeft, ChevronRight } from "lucide-react";
import { Link } from "react-router-dom";

import type { RetryQuestionItem } from "../../../types/api";

interface RetryListCardProps {
  exam: string;
  items: RetryQuestionItem[];
  total: number;
  offset: number;
  limit: number;
  loading: boolean;
  onPageChange: (nextOffset: number) => void;
}

function cleanPreview(md: string): string {
  return md
    .replace(/\$\$?/g, "")
    .replace(/\\text\{([^}]*)\}/g, "$1")
    .replace(/\\[a-zA-Z]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

export function RetryListCard({
  exam,
  items,
  total,
  offset,
  limit,
  loading,
  onPageChange,
}: RetryListCardProps) {
  const hasPrev = offset > 0;
  const hasNext = offset + items.length < total;

  return (
    <section className="flex flex-col gap-4 rounded-[var(--radius-card)] border border-border bg-surface p-6">
      <div className="flex items-center justify-between gap-2">
        <h2 className="text-base font-semibold text-text">Retry list</h2>
        <span className="font-mono text-xs text-text-muted tabular-nums">
          {total} {total === 1 ? "question" : "questions"}
        </span>
      </div>

      {loading ? (
        <div className="flex flex-col gap-2.5">
          {Array.from({ length: 3 }).map((_, i) => (
            <div
              key={i}
              className="h-14 rounded-[var(--radius-control)] border border-border bg-bg motion-safe:animate-pulse"
            />
          ))}
        </div>
      ) : items.length === 0 ? (
        <p className="py-4 text-sm text-text-muted">
          No wrong attempts in this exam yet.
        </p>
      ) : (
        <>
          <div className="flex flex-col gap-2.5">
            {items.map((item) => (
              <Link
                key={item.id}
                to={`/questions/${item.id}`}
                state={{ fromSearch: `?exam=${exam}` }}
                className="flex items-center justify-between gap-3 rounded-[var(--radius-control)] border border-border bg-bg px-3.5 py-3 transition-colors hover:border-border-strong hover:bg-surface-raised/60 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
              >
                <div className="flex min-w-0 flex-col gap-0.5">
                  <span className="truncate text-sm font-medium text-text">
                    <span className="mr-1.5 font-mono text-xs text-text-muted tabular-nums">
                      Q{item.q_no}.
                    </span>
                    {cleanPreview(item.statement_md)}
                  </span>
                  <span className="font-mono text-xs text-text-muted tabular-nums">
                    {item.topic_name ?? "General"} · {item.type} ·{" "}
                    {item.wrong_attempts}/{item.total_attempts} wrong
                  </span>
                </div>
                <span className="shrink-0 rounded-[var(--radius-badge)] bg-hard-subtle px-2 py-0.5 font-mono text-xs font-semibold text-hard-text tabular-nums">
                  {item.success_rate.toFixed(0)}%
                </span>
              </Link>
            ))}
          </div>

          {total > limit ? (
            <div className="flex items-center justify-end gap-1.5 pt-1">
              <button
                type="button"
                aria-label="Previous retry questions"
                disabled={!hasPrev}
                onClick={() => onPageChange(Math.max(0, offset - limit))}
                className="inline-flex h-8 w-8 cursor-pointer items-center justify-center rounded-[var(--radius-control)] border border-border bg-bg text-text transition-colors hover:border-border-strong disabled:cursor-not-allowed disabled:opacity-40"
              >
                <ChevronLeft className="h-3.5 w-3.5" />
              </button>
              <button
                type="button"
                aria-label="Next retry questions"
                disabled={!hasNext}
                onClick={() => onPageChange(offset + limit)}
                className="inline-flex h-8 w-8 cursor-pointer items-center justify-center rounded-[var(--radius-control)] border border-border bg-bg text-text transition-colors hover:border-border-strong disabled:cursor-not-allowed disabled:opacity-40"
              >
                <ChevronRight className="h-3.5 w-3.5" />
              </button>
            </div>
          ) : null}
        </>
      )}
    </section>
  );
}
