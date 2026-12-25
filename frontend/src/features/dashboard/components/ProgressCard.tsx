import { useState } from "react";
import { Link } from "react-router-dom";

import type { DashboardProgressOut } from "../../../types/api";

interface ProgressCardProps {
  exam: string;
  progress: DashboardProgressOut | null;
  loading: boolean;
}

export function ProgressCard({ exam, progress, loading }: ProgressCardProps) {
  const [mode, setMode] = useState<"paper" | "difficulty">("paper");

  const diffRows = progress
    ? [
        {
          label: "Easy",
          solved: progress.by_difficulty.easy.solved,
          total: progress.by_difficulty.easy.total,
          fill: "bg-easy",
        },
        {
          label: "Medium",
          solved: progress.by_difficulty.medium.solved,
          total: progress.by_difficulty.medium.total,
          fill: "bg-medium",
        },
        {
          label: "Hard",
          solved: progress.by_difficulty.hard.solved,
          total: progress.by_difficulty.hard.total,
          fill: "bg-hard",
        },
      ]
    : [];

  return (
    <section className="flex flex-1 flex-col justify-between gap-4 rounded-[var(--radius-card)] border border-border bg-surface p-6">
      <div className="flex flex-col gap-4">
        <div className="flex items-center justify-between gap-2">
          <h2 className="text-base font-semibold text-text">Progress</h2>
          <div className="inline-flex rounded-[var(--radius-control)] border border-border bg-bg p-0.5 text-xs">
            <button
              type="button"
              onClick={() => setMode("paper")}
              className={[
                "cursor-pointer rounded-[var(--radius-badge)] px-2.5 py-1 font-medium transition-colors",
                mode === "paper"
                  ? "bg-surface text-text"
                  : "text-text-muted hover:text-text",
              ].join(" ")}
            >
              By paper
            </button>
            <button
              type="button"
              onClick={() => setMode("difficulty")}
              className={[
                "cursor-pointer rounded-[var(--radius-badge)] px-2.5 py-1 font-medium transition-colors",
                mode === "difficulty"
                  ? "bg-surface text-text"
                  : "text-text-muted hover:text-text",
              ].join(" ")}
            >
              By difficulty
            </button>
          </div>
        </div>

        {loading || !progress ? (
          <div className="h-28 rounded-[var(--radius-control)] bg-surface-raised motion-safe:animate-pulse" />
        ) : mode === "paper" ? (
          <div className="flex flex-col gap-3">
            {progress.by_paper.map((row) => {
              const pct = row.total > 0 ? (row.solved / row.total) * 100 : 0;
              return (
                <div key={`${row.paper}-${row.year}`} className="flex flex-col gap-1.5">
                  <div className="flex items-center justify-between gap-2 text-xs">
                    <span className="font-medium text-text">
                      {row.paper} {row.year}
                    </span>
                    <div className="flex items-center gap-3 font-mono tabular-nums">
                      <span className="text-text-muted">
                        {row.solved}/{row.total}
                      </span>
                      <Link
                        to={`/questions?exam=${exam}&year=${row.year}`}
                        className="text-primary-text hover:underline"
                      >
                        Continue
                      </Link>
                    </div>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-surface-raised">
                    <div
                      className="h-full rounded-full bg-primary"
                      style={{ width: `${Math.min(100, Math.max(0, pct))}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="flex flex-col gap-3">
            {diffRows.map((row) => {
              const pct = row.total > 0 ? (row.solved / row.total) * 100 : 0;
              return (
                <div key={row.label} className="flex flex-col gap-1.5">
                  <div className="flex items-center justify-between gap-2 text-xs">
                    <span className="font-medium text-text">{row.label}</span>
                    <span className="font-mono text-text-muted tabular-nums">
                      {row.solved}/{row.total}
                    </span>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-surface-raised">
                    <div
                      className={`h-full rounded-full ${row.fill}`}
                      style={{ width: `${Math.min(100, Math.max(0, pct))}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      <div className="flex items-center justify-between border-t border-border pt-3 text-xs">
        <span className="font-mono text-text-muted tabular-nums">
          {progress?.total_solved ?? 0} of {progress?.total_questions ?? 0}{" "}
          solved
        </span>
        <Link
          to={`/questions?exam=${exam}`}
          className="font-medium text-primary-text hover:underline"
        >
          All papers
        </Link>
      </div>
    </section>
  );
}

