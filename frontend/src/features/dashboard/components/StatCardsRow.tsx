import { Flame } from "lucide-react";

import type { CountStatsOut } from "../../../types/api";

interface StatCardsRowProps {
  stats: CountStatsOut | null;
  globalStreak: number;
  globalLongestStreak: number;
  loading: boolean;
}

function formatTime(sec: number): string {
  if (!sec || sec <= 0) {
    return "0s";
  }
  const rounded = Math.round(sec);
  const mins = Math.floor(rounded / 60);
  const rem = rounded % 60;
  if (mins === 0) {
    return `${rem}s`;
  }
  return `${mins}m ${rem}s`;
}

function Sparkline({ values }: { values: number[] }) {
  const safe = values.length >= 2 ? values : [0, 0, 0, 0];
  const min = Math.min(...safe);
  const max = Math.max(...safe);
  const span = Math.max(1, max - min);
  const width = 64;
  const height = 22;

  const points = safe
    .map((v, i) => {
      const x = (i / (safe.length - 1)) * width;
      const y = height - ((v - min) / span) * (height - 4) - 2;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");

  return (
    <svg
      width={width}
      height={height}
      viewBox={`0 0 ${width} ${height}`}
      className="shrink-0"
      aria-hidden="true"
    >
      <polyline
        fill="none"
        stroke="var(--primary)"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
        points={points}
      />
    </svg>
  );
}

export function StatCardsRow({
  stats,
  globalStreak,
  globalLongestStreak,
  loading,
}: StatCardsRowProps) {
  const radius = 18;
  const circumference = 2 * Math.PI * radius;
  const solvedPct = stats?.solved_percentage ?? 0;
  const dash = (Math.min(100, Math.max(0, solvedPct)) / 100) * circumference;

  const accuracyDelta = stats?.accuracy_delta ?? null;
  const timeDelta =
    stats?.avg_time_delta_sec !== null &&
    stats?.avg_time_delta_sec !== undefined
      ? Math.round(stats.avg_time_delta_sec)
      : null;

  return (
    <div className="grid grid-cols-2 gap-4 lg:grid-cols-4 lg:gap-6">
      <div className="flex flex-col justify-between gap-3 rounded-[var(--radius-card)] border border-border bg-surface p-5 lg:p-6">
        {loading ? (
          <div className="h-20 rounded-[var(--radius-control)] bg-surface-raised motion-safe:animate-pulse" />
        ) : (
          <>
            <span className="text-xs font-medium text-text-muted">Solved</span>
            <div className="flex items-center justify-between gap-3">
              <div className="flex items-baseline gap-1.5 font-mono tabular-nums">
                <span className="text-2xl font-semibold text-text">
                  {stats?.total_solved ?? 0}
                </span>
                <span className="text-xs text-text-muted">
                  of {stats?.total_questions ?? 0}
                </span>
              </div>
              <svg
                viewBox="0 0 44 44"
                className="h-11 w-11 shrink-0 -rotate-90"
                aria-hidden="true"
              >
                <circle
                  cx="22"
                  cy="22"
                  r={radius}
                  fill="none"
                  stroke="var(--border)"
                  strokeWidth="4"
                />
                {dash > 0 ? (
                  <circle
                    cx="22"
                    cy="22"
                    r={radius}
                    fill="none"
                    stroke="var(--primary)"
                    strokeWidth="4"
                    strokeDasharray={`${dash} ${circumference}`}
                    strokeLinecap="round"
                  />
                ) : null}
              </svg>
            </div>
            <span className="font-mono text-xs text-text-muted tabular-nums">
              {solvedPct.toFixed(1)}% of question bank
            </span>
          </>
        )}
      </div>

      <div className="flex flex-col justify-between gap-3 rounded-[var(--radius-card)] border border-border bg-surface p-5 lg:p-6">
        {loading ? (
          <div className="h-20 rounded-[var(--radius-control)] bg-surface-raised motion-safe:animate-pulse" />
        ) : (
          <>
            <div className="flex items-center justify-between gap-2">
              <span className="text-xs font-medium text-text-muted">
                Accuracy
              </span>
              <Sparkline values={stats?.weekly_accuracy ?? [0, 0, 0, 0]} />
            </div>
            <span className="font-mono text-2xl font-semibold text-text tabular-nums">
              {(stats?.accuracy ?? 0).toFixed(0)}%
            </span>
            <span className="font-mono text-xs text-text-muted tabular-nums">
              {accuracyDelta === null
                ? "No attempts last week"
                : accuracyDelta > 0
                  ? `+${accuracyDelta.toFixed(1)}% vs last week`
                  : accuracyDelta < 0
                    ? `${accuracyDelta.toFixed(1)}% vs last week`
                    : "Same as last week"}
            </span>
          </>
        )}
      </div>

      <div className="flex flex-col justify-between gap-3 rounded-[var(--radius-card)] border border-border bg-surface p-5 lg:p-6">
        <span className="text-xs font-medium text-text-muted">
          Current streak
        </span>
        <div className="flex items-center gap-2 font-mono tabular-nums">
          <Flame
            className="h-5 w-5 shrink-0 text-text-muted"
            aria-hidden="true"
          />
          <span className="text-2xl font-semibold text-text">
            {globalStreak} {globalStreak === 1 ? "day" : "days"}
          </span>
        </div>
        <span className="text-xs text-text-muted">
          Longest: {globalLongestStreak} days · Counts practice across all your
          exams.
        </span>
      </div>

      <div className="flex flex-col justify-between gap-3 rounded-[var(--radius-card)] border border-border bg-surface p-5 lg:p-6">
        {loading ? (
          <div className="h-20 rounded-[var(--radius-control)] bg-surface-raised motion-safe:animate-pulse" />
        ) : (
          <>
            <span className="text-xs font-medium text-text-muted">
              Average time per question
            </span>
            <span className="font-mono text-2xl font-semibold text-text tabular-nums">
              {formatTime(stats?.avg_time_sec ?? 0)}
            </span>
            <span className="font-mono text-xs text-text-muted tabular-nums">
              {timeDelta === null
                ? "No attempts last week"
                : timeDelta < 0
                  ? `${Math.abs(timeDelta)}s faster than last week`
                  : timeDelta > 0
                    ? `${timeDelta}s slower than last week`
                    : "Steady vs last week"}
            </span>
          </>
        )}
      </div>
    </div>
  );
}

