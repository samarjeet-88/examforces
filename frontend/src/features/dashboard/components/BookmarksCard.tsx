import { Link } from "react-router-dom";

import type { BookmarkListItem } from "../../../types/api";

interface BookmarksCardProps {
  exam: string;
  items: BookmarkListItem[];
  total: number;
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

export function BookmarksCard({
  exam,
  items,
  total,
  loading,
}: BookmarksCardProps) {
  return (
    <section className="flex h-full flex-col justify-between gap-4 rounded-[var(--radius-card)] border border-border bg-surface p-6">
      <div className="flex flex-col gap-3">
        <div className="flex items-center justify-between gap-2">
          <h2 className="text-base font-semibold text-text">Bookmarks</h2>
          <span className="font-mono text-xs text-text-muted tabular-nums">
            {total} saved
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
            Bookmark questions while practicing to find them here.
          </p>
        ) : (
          <div className="divide-y divide-border">
            {items.map((item) => (
              <Link
                key={item.id}
                to={`/questions/${item.id}`}
                className="flex flex-col gap-0.5 py-2.5 transition-colors hover:text-primary-text first:pt-0"
              >
                <span className="truncate text-sm font-medium text-text">
                  {cleanPreview(item.statement_md)}
                </span>
                <span className="font-mono text-xs text-text-muted tabular-nums">
                  {item.topic_name ?? "General"}
                  {item.year ? ` · ${item.year}` : ""}
                </span>
              </Link>
            ))}
          </div>
        )}
      </div>

      <div className="flex justify-end border-t border-border pt-3">
        <Link
          to={`/questions?exam=${exam}&status=bookmarked`}
          className="text-xs font-medium text-primary-text hover:underline"
        >
          View all
        </Link>
      </div>
    </section>
  );
}

