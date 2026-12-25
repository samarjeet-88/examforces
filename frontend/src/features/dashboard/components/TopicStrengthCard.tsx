import { AlertTriangle } from "lucide-react";
import { Link } from "react-router-dom";

import type { TopicStrengthItem } from "../../../types/api";

interface TopicStrengthCardProps {
  exam: string;
  topics: TopicStrengthItem[];
  loading: boolean;
}

export function TopicStrengthCard({
  exam,
  topics,
  loading,
}: TopicStrengthCardProps) {
  const qualifiedTopics = topics.filter((t) => t.questions_attempted >= 5);
  const weakestSlug = qualifiedTopics[0]?.slug ?? null;

  return (
    <section className="flex h-full flex-col justify-between gap-5 rounded-[var(--radius-card)] border border-border bg-surface p-6">
      <div className="flex flex-col gap-4">
        <div className="flex flex-col gap-1">
          <div className="flex items-center justify-between gap-2">
            <h2 className="text-base font-semibold text-text">
              Topic strength
            </h2>
            <span className="font-mono text-xs text-text-muted tabular-nums">
              {qualifiedTopics.length}{" "}
              {qualifiedTopics.length === 1 ? "subject" : "subjects"}
            </span>
          </div>
          <p className="text-xs text-text-muted">
            Topics appear here once you&apos;ve attempted at least 5 questions
            in them.
          </p>
        </div>

        {loading ? (
          <div className="flex flex-col gap-3">
            {Array.from({ length: 6 }).map((_, i) => (
              <div
                key={i}
                className="h-10 rounded-[var(--radius-control)] bg-surface-raised motion-safe:animate-pulse"
              />
            ))}
          </div>
        ) : qualifiedTopics.length === 0 ? (
          <div className="flex flex-col items-center gap-2 rounded-[var(--radius-control)] border border-dashed border-border-strong bg-bg px-6 py-10 text-center">
            <p className="text-sm font-medium text-text">
              No topics unlocked yet
            </p>
            <p className="max-w-sm text-xs text-text-muted">
              Attempt at least 5 questions in any topic to see its accuracy and
              highlight your weakest areas here.
            </p>
          </div>
        ) : (
          <div className="flex flex-col gap-3">
            {qualifiedTopics.map((topic) => {
              const isWeakest = topic.slug === weakestSlug;
              const barPct =
                topic.has_enough_attempts && topic.accuracy !== null
                  ? Math.min(100, Math.max(0, topic.accuracy))
                  : 0;

              if (isWeakest) {
                return (
                  <div
                    key={topic.slug}
                    className="flex flex-col gap-2.5 rounded-[var(--radius-control)] border border-medium bg-medium-subtle p-3.5"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex flex-wrap items-center gap-2">
                        <AlertTriangle
                          className="h-4 w-4 shrink-0 text-medium"
                          aria-hidden="true"
                        />
                        <span className="text-sm font-semibold text-text">
                          {topic.name}
                        </span>
                        <span className="rounded-[var(--radius-badge)] bg-surface px-1.5 py-0.5 text-[11px] font-medium text-medium-text">
                          Weakest
                        </span>
                      </div>

                      <div className="flex items-center gap-3">
                        <span className="font-mono text-xs text-text-muted tabular-nums">
                          attempted {topic.questions_attempted} of{" "}
                          {topic.total_questions}
                        </span>
                        <span className="font-mono text-xs font-semibold text-medium-text tabular-nums">
                          {topic.accuracy?.toFixed(0)}%
                        </span>
                        <Link
                          to={`/questions?exam=${exam}&topic=${topic.slug}`}
                          className="inline-flex min-h-8 items-center rounded-[var(--radius-control)] border border-border-strong bg-surface px-2.5 text-xs font-medium text-text transition-colors hover:border-primary"
                        >
                          Practice this
                        </Link>
                      </div>
                    </div>
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-surface">
                      <div
                        className="h-full rounded-full bg-medium"
                        style={{ width: `${barPct}%` }}
                      />
                    </div>
                  </div>
                );
              }

              return (
                <div key={topic.slug} className="flex flex-col gap-1.5">
                  <div className="flex items-baseline justify-between gap-3">
                    <span className="truncate text-sm font-medium text-text">
                      {topic.name}
                    </span>
                    <div className="flex shrink-0 items-center gap-3 font-mono text-xs tabular-nums">
                      <span className="text-text-muted">
                        attempted {topic.questions_attempted} of{" "}
                        {topic.total_questions}
                      </span>
                      {topic.has_enough_attempts && topic.accuracy !== null ? (
                        <span className="w-10 text-right font-semibold text-text">
                          {topic.accuracy.toFixed(0)}%
                        </span>
                      ) : (
                        <span className="text-text-muted">
                          Not enough attempts yet
                        </span>
                      )}
                    </div>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-surface-raised">
                    <div
                      className="h-full rounded-full bg-primary"
                      style={{ width: `${barPct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      <div className="flex items-center justify-between border-t border-border pt-3 text-xs">
        <span className="text-text-muted">
          Sorted by accuracy (minimum 5 questions attempted)
        </span>
        <Link
          to={`/questions?exam=${exam}`}
          className="font-medium text-primary-text hover:underline"
        >
          Filter by topic
        </Link>
      </div>
    </section>
  );
}

