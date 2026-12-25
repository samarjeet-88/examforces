import { ChevronLeft, ChevronRight } from "lucide-react";
import { Link, useLocation } from "react-router-dom";

import type { QuestionListItem } from "../../../types/api";
import { formatMarks, formatQuestionPreview } from "../utils/format";
import { DifficultyBadge, StatusIcon } from "./QuestionBadges";

interface QuestionsTableProps {
  items: QuestionListItem[];
  loading: boolean;
  error: string | null;
  page: number;
  totalPages: number;
  total: number;
  onPageChange: (nextPage: number) => void;
}

function buildPageNumbers(current: number, totalPages: number): number[] {
  const maxVisible = 5;
  const half = Math.floor(maxVisible / 2);
  let start = Math.max(1, current - half);
  const end = Math.min(totalPages, start + maxVisible - 1);
  start = Math.max(1, end - maxVisible + 1);
  const pages: number[] = [];
  for (let p = start; p <= end; p += 1) {
    pages.push(p);
  }
  return pages;
}

export function QuestionsTable({
  items,
  loading,
  error,
  page,
  totalPages,
  total,
  onPageChange,
}: QuestionsTableProps) {
  const location = useLocation();
  const pageNumbers = buildPageNumbers(page, totalPages);
  const linkState = { fromSearch: location.search };

  return (
    <div className="rounded-[var(--radius-card)] border border-border bg-surface">
      <div className="hidden md:block">
        <table className="w-full table-fixed border-collapse text-left">
          <colgroup>
            <col className="w-12" />
            <col />
            <col className="w-36" />
            <col className="w-16" />
            <col className="w-24" />
            <col className="w-24" />
          </colgroup>
          <thead>
            <tr className="border-b border-border bg-surface-raised/60 text-xs font-medium text-text-muted">
              <th scope="col" className="px-2 py-3 text-center">
                Status
              </th>
              <th scope="col" className="px-3 py-3">
                Question
              </th>
              <th scope="col" className="px-3 py-3">
                Topic
              </th>
              <th scope="col" className="px-2 py-3">
                Type
              </th>
              <th scope="col" className="px-2 py-3">
                Difficulty
              </th>
              <th scope="col" className="px-3 py-3 text-right">
                Marks
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {loading ? (
              Array.from({ length: 8 }).map((_, i) => (
                <tr key={i} className="h-16">
                  <td colSpan={6} className="px-4">
                    <div className="h-4 w-3/4 rounded-[var(--radius-badge)] bg-surface-raised motion-safe:animate-pulse" />
                  </td>
                </tr>
              ))
            ) : error ? (
              <tr>
                <td
                  colSpan={6}
                  className="px-4 py-10 text-center text-sm text-danger-text"
                >
                  {error}
                </td>
              </tr>
            ) : items.length === 0 ? (
              <tr>
                <td
                  colSpan={6}
                  className="px-4 py-10 text-center text-sm text-text-muted"
                >
                  No questions match your current filters.
                </td>
              </tr>
            ) : (
              items.map((item, rowIndex) => {
                const primaryTopic = item.topics[0]?.name ?? "General";
                const preview = formatQuestionPreview(item.statement_md);
                const allTopicsLabel =
                  item.topics.length > 0
                    ? item.topics.map((t) => t.name).join(", ")
                    : "General";
                const tooltipPos =
                  rowIndex === 0 ? "top-full mt-1.5" : "bottom-full mb-1.5";

                return (
                  <tr
                    key={item.id}
                    className="h-16 transition-colors hover:bg-surface-raised/50"
                  >
                    <td className="px-2">
                      <div className="flex items-center justify-center">
                        <StatusIcon status={item.status} />
                      </div>
                    </td>
                    <td className="px-3">
                      <Link
                        to={`/questions/${item.id}`}
                        state={linkState}
                        className="group/link flex min-w-0 flex-col gap-0.5 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
                      >
                        <div className="flex items-baseline gap-2 truncate">
                          <span className="truncate text-sm font-medium text-text transition-colors group-hover/link:text-primary-text">
                            <span className="mr-1.5 font-mono text-xs text-text-muted tabular-nums">
                              Q{item.q_no}.
                            </span>
                            {preview}
                          </span>
                          {item.year ? (
                            <span className="shrink-0 font-mono text-xs text-text-muted tabular-nums">
                              {item.year}
                            </span>
                          ) : null}
                        </div>
                        <p className="truncate text-xs text-text-muted">
                          {item.exam ? item.exam.replace("_", " ") : "Exam"} ·{" "}
                          {primaryTopic}
                        </p>
                      </Link>
                    </td>
                    <td className="px-3">
                      <div className="group/topic relative inline-flex max-w-full">
                        <span
                          title={allTopicsLabel}
                          className="inline-block max-w-full cursor-default truncate rounded-[var(--radius-badge)] border border-border bg-bg px-2 py-0.5 text-xs text-text-muted transition-colors group-hover/topic:border-border-strong group-hover/topic:text-text"
                        >
                          {primaryTopic}
                        </span>
                        <span
                          role="tooltip"
                          className={`pointer-events-none invisible absolute left-0 z-40 w-max max-w-xs rounded-[var(--radius-control)] border border-border-strong bg-surface-raised px-2.5 py-1.5 text-xs leading-snug text-text opacity-0 transition-opacity group-hover/topic:visible group-hover/topic:opacity-100 ${tooltipPos}`}
                        >
                          {allTopicsLabel}
                        </span>
                      </div>
                    </td>
                    <td className="px-2 font-mono text-xs font-medium text-text">
                      {item.type}
                    </td>
                    <td className="px-2">
                      <DifficultyBadge difficulty={item.difficulty} />
                    </td>
                    <td className="px-3 text-right font-mono text-xs whitespace-nowrap text-text-muted tabular-nums">
                      {formatMarks(item.marks, item.negative_marks)}
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      <div className="divide-y divide-border md:hidden">
        {loading ? (
          Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="p-4">
              <div className="h-12 w-full rounded-[var(--radius-control)] bg-surface-raised motion-safe:animate-pulse" />
            </div>
          ))
        ) : error ? (
          <p className="p-6 text-center text-sm text-danger-text">{error}</p>
        ) : items.length === 0 ? (
          <p className="p-6 text-center text-sm text-text-muted">
            No questions match your current filters.
          </p>
        ) : (
          items.map((item) => {
            const primaryTopic = item.topics[0]?.name ?? "General";
            const preview = formatQuestionPreview(item.statement_md);

            return (
              <article key={item.id} className="flex flex-col gap-2 p-4">
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <StatusIcon status={item.status} />
                    <span className="font-mono text-xs text-text-muted tabular-nums">
                      {item.exam ? item.exam.replace("_", " ") : "Exam"}
                      {item.year ? ` ${item.year}` : ""} · Q{item.q_no}
                    </span>
                  </div>
                  <DifficultyBadge difficulty={item.difficulty} />
                </div>

                <Link
                  to={`/questions/${item.id}`}
                  state={linkState}
                  className="line-clamp-2 text-sm font-medium text-text hover:text-primary-text"
                >
                  {preview}
                </Link>

                <div className="flex items-center justify-between gap-2 pt-0.5">
                  <span className="max-w-[55%] truncate rounded-[var(--radius-badge)] border border-border bg-bg px-2 py-0.5 text-xs text-text-muted">
                    {primaryTopic}
                  </span>
                  <span className="shrink-0 font-mono text-xs text-text-muted tabular-nums">
                    {item.type} · {formatMarks(item.marks, item.negative_marks)}
                  </span>
                </div>
              </article>
            );
          })
        )}
      </div>

      <footer className="flex flex-col items-center justify-between gap-3 rounded-b-[var(--radius-card)] border-t border-border bg-surface-raised/40 px-4 py-3 sm:flex-row">
        <p className="font-mono text-xs text-text-muted tabular-nums">
          Page {page} of {totalPages} ({total} questions)
        </p>

        <div className="flex items-center gap-1.5">
          <button
            type="button"
            disabled={page <= 1}
            onClick={() => onPageChange(page - 1)}
            className="inline-flex min-h-9 cursor-pointer items-center gap-1 rounded-[var(--radius-control)] border border-border bg-surface px-2.5 text-xs font-medium text-text transition-colors hover:border-border-strong disabled:cursor-not-allowed disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            <ChevronLeft className="h-3.5 w-3.5" aria-hidden="true" />
            <span>Previous</span>
          </button>

          {pageNumbers.map((num) => (
            <button
              key={num}
              type="button"
              aria-current={num === page ? "page" : undefined}
              onClick={() => onPageChange(num)}
              className={[
                "inline-flex h-9 w-9 cursor-pointer items-center justify-center rounded-[var(--radius-control)] border font-mono text-xs font-medium tabular-nums transition-colors",
                "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary",
                num === page
                  ? "border-primary bg-primary text-on-primary"
                  : "border-border bg-surface text-text hover:border-border-strong",
              ].join(" ")}
            >
              {num}
            </button>
          ))}

          <button
            type="button"
            disabled={page >= totalPages}
            onClick={() => onPageChange(page + 1)}
            className="inline-flex min-h-9 cursor-pointer items-center gap-1 rounded-[var(--radius-control)] border border-border bg-surface px-2.5 text-xs font-medium text-text transition-colors hover:border-border-strong disabled:cursor-not-allowed disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            <span>Next</span>
            <ChevronRight className="h-3.5 w-3.5" aria-hidden="true" />
          </button>
        </div>
      </footer>
    </div>
  );
}
