import { CheckCircle2, XCircle } from "lucide-react";
import { Link } from "react-router-dom";

import type { RecentAttemptItem } from "../../../types/api";

interface RecentAttemptsCardProps {
  exam: string;
  items: RecentAttemptItem[];
  loading: boolean;
}

function cleanPreview(md: string): string {
  return md
    .replace(/\$\$?/g, "")
    .replace(/\\text\{([^}]*)\}/g, "$1")
    .replace(/\\[a-zA-Z]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function formatDuration(sec: number | null): string {
  if (sec === null || sec <= 0) {
    return "—";
  }
  const mins = Math.floor(sec / 60);
  const rem = sec % 60;
  return mins > 0 ? `${mins}m ${rem}s` : `${rem}s`;
}

function formatRelative(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return "";
  }
  const diffMin = Math.floor((Date.now() - date.getTime()) / 60000);
  if (diffMin < 1) {
    return "Just now";
  }
  if (diffMin < 60) {
    return `${diffMin}m ago`;
  }
  const diffHr = Math.floor(diffMin / 60);
  if (diffHr < 24) {
    return `${diffHr}h ago`;
  }
  const diffDay = Math.floor(diffHr / 24);
  return diffDay === 1 ? "Yesterday" : `${diffDay}d ago`;
}

export function RecentAttemptsCard({
  exam,
  items,
  loading,
}: RecentAttemptsCardProps) {
  return (
    <section className="flex h-full flex-col justify-between gap-4 rounded-[var(--radius-card)] border border-border bg-surface p-6">
      <div className="flex flex-col gap-3">
        <div className="flex items-center justify-between gap-2">
          <h2 className="text-base font-semibold text-text">Recent attempts</h2>
          <span className="font-mono text-xs text-text-muted tabular-nums">
            Last {items.length}
          </span>
        </div>

        {loading ? (
          <div className="flex flex-col gap-2.5">
            {Array.from({ length: 4 }).map((_, i) => (
              <div
                key={i}
                className="h-12 rounded-[var(--radius-control)] bg-surface-raised motion-safe:animate-pulse"
              />
            ))}
          </div>
        ) : items.length === 0 ? (
          <p className="py-6 text-sm text-text-muted">
            No attempts recorded for this exam yet.
          </p>
        ) : (
          <div className="divide-y divide-border">
            {items.map((item) => (
              <Link
                key={item.id}
                to={`/questions/${item.question_id}`}
                className="flex items-center justify-between gap-3 py-2.5 transition-colors hover:text-primary-text first:pt-0"
              >
                <div className="flex min-w-0 items-center gap-3">
                  {item.is_correct ? (
                    <CheckCircle2
                      className="h-4 w-4 shrink-0 text-easy"
                      aria-label="Correct"
                    />
                  ) : (
                    <XCircle
                      className="h-4 w-4 shrink-0 text-hard"
                      aria-label="Incorrect"
                    />
                  )}
                  <div className="flex min-w-0 flex-col">
                    <span className="truncate text-sm font-medium text-text">
                      {cleanPreview(item.statement_md)}
                    </span>
                    <span className="text-xs text-text-muted">
                      {item.topic_name ?? "General"}
                    </span>
                  </div>
                </div>

                <div className="flex shrink-0 items-center gap-3 font-mono text-xs text-text-muted tabular-nums">
                  <span>{formatDuration(item.time_taken_sec)}</span>
                  <span className="hidden sm:inline">
                    {formatRelative(item.created_at)}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>

      <div className="flex justify-end border-t border-border pt-3">
        <Link
          to={`/questions?exam=${exam}&status=solved`}
          className="text-xs font-medium text-primary-text hover:underline"
        >
          All attempts
        </Link>
      </div>
    </section>
  );
}

