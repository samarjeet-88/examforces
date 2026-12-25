import { Flame } from "lucide-react";

interface StreakBadgeProps {
  streak: number;
}

export function StreakBadge({ streak }: StreakBadgeProps) {
  return (
    <span
      title={`${streak} day streak`}
      aria-label={`${streak} day streak`}
      className="inline-flex min-h-10 items-center gap-1.5 rounded-[var(--radius-control)] border border-danger bg-danger-subtle px-2.5 font-mono text-sm font-semibold text-danger-text tabular-nums"
    >
      <Flame className="h-4 w-4 shrink-0 fill-danger text-danger" aria-hidden="true" />
      <span>{streak}</span>
    </span>
  );
}

