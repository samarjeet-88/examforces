import type { DashboardSummaryOut } from "../../../types/api";

interface ProgressStatsCardProps {
  summary: DashboardSummaryOut;
}

const RADIUS = 36;
const CIRCUMFERENCE = 2 * Math.PI * RADIUS;

export function ProgressStatsCard({ summary }: ProgressStatsCardProps) {
  const { total_questions, total_solved, solved_percentage, by_difficulty } =
    summary;
  const denom = Math.max(1, total_questions);

  const easyLen = (by_difficulty.easy.solved / denom) * CIRCUMFERENCE;
  const medLen = (by_difficulty.medium.solved / denom) * CIRCUMFERENCE;
  const hardLen = (by_difficulty.hard.solved / denom) * CIRCUMFERENCE;

  const bars = [
    {
      label: "Easy",
      solved: by_difficulty.easy.solved,
      total: by_difficulty.easy.total,
      fillClass: "bg-easy",
    },
    {
      label: "Medium",
      solved: by_difficulty.medium.solved,
      total: by_difficulty.medium.total,
      fillClass: "bg-medium",
    },
    {
      label: "Hard",
      solved: by_difficulty.hard.solved,
      total: by_difficulty.hard.total,
      fillClass: "bg-hard",
    },
  ];

  return (
    <section
      aria-label="Practice progress"
      className="flex flex-col gap-5 rounded-[var(--radius-card)] border border-border bg-surface p-5"
    >
      <div className="flex items-center gap-4">
        <div className="relative h-20 w-20 shrink-0">
          <svg
            viewBox="0 0 88 88"
            className="h-20 w-20 -rotate-90"
            aria-hidden="true"
          >
            <circle
              cx="44"
              cy="44"
              r={RADIUS}
              fill="none"
              stroke="var(--border)"
              strokeWidth="7"
            />
            {easyLen > 0 ? (
              <circle
                cx="44"
                cy="44"
                r={RADIUS}
                fill="none"
                stroke="var(--easy)"
                strokeWidth="7"
                strokeDasharray={`${easyLen} ${CIRCUMFERENCE}`}
                strokeDashoffset={0}
              />
            ) : null}
            {medLen > 0 ? (
              <circle
                cx="44"
                cy="44"
                r={RADIUS}
                fill="none"
                stroke="var(--medium)"
                strokeWidth="7"
                strokeDasharray={`${medLen} ${CIRCUMFERENCE}`}
                strokeDashoffset={-easyLen}
              />
            ) : null}
            {hardLen > 0 ? (
              <circle
                cx="44"
                cy="44"
                r={RADIUS}
                fill="none"
                stroke="var(--hard)"
                strokeWidth="7"
                strokeDasharray={`${hardLen} ${CIRCUMFERENCE}`}
                strokeDashoffset={-(easyLen + medLen)}
              />
            ) : null}
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center font-mono tabular-nums">
            <span className="text-base leading-none font-semibold text-text">
              {total_solved}
            </span>
            <span className="mt-1 text-[10px] leading-none text-text-muted">
              /{total_questions}
            </span>
          </div>
        </div>

        <div className="flex flex-col gap-0.5">
          <h2 className="text-sm font-semibold text-text">Your Progress</h2>
          <p className="font-mono text-xs text-text-muted tabular-nums">
            {solved_percentage.toFixed(1)}% solved
          </p>
        </div>
      </div>

      <div className="flex flex-col gap-2.5">
        {bars.map((bar) => {
          const pct = bar.total > 0 ? (bar.solved / bar.total) * 100 : 0;
          return (
            <div key={bar.label} className="flex items-center gap-3">
              <span className="w-14 shrink-0 text-xs font-medium text-text">
                {bar.label}
              </span>
              <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-surface-raised">
                <div
                  className={`h-full rounded-full ${bar.fillClass}`}
                  style={{ width: `${Math.min(100, Math.max(0, pct))}%` }}
                />
              </div>
              <span className="w-12 shrink-0 text-right font-mono text-xs text-text-muted tabular-nums">
                <span className="font-medium text-text">{bar.solved}</span>/
                {bar.total}
              </span>
            </div>
          );
        })}
      </div>
    </section>
  );
}
