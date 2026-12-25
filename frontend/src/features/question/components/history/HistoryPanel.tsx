import { CheckCircle2, Clock, XCircle } from "lucide-react";

import type {
  AttemptAnswerPayload,
  HistoryAttemptOut,
} from "../../../../types/api";

interface HistoryPanelProps {
  isAuthenticated: boolean;
  attempts: HistoryAttemptOut[];
  loading: boolean;
  onOpenSignIn: () => void;
}

function formatAnswer(answer: AttemptAnswerPayload): string {
  if (answer.option) {
    return `Option ${answer.option}`;
  }
  if (Array.isArray(answer.options) && answer.options.length > 0) {
    return `Options ${answer.options.join(", ")}`;
  }
  if (typeof answer.value === "number") {
    return String(answer.value);
  }
  return "—";
}

function formatDuration(sec: number | null): string {
  if (sec === null || sec < 0) {
    return "—";
  }
  const mins = Math.floor(sec / 60);
  const rem = sec % 60;
  return `${String(mins).padStart(2, "0")}:${String(rem).padStart(2, "0")}`;
}

function formatTimestamp(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return "";
  }
  return date.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function HistoryPanel({
  isAuthenticated,
  attempts,
  loading,
  onOpenSignIn,
}: HistoryPanelProps) {
  if (!isAuthenticated) {
    return (
      <div className="flex flex-col items-center justify-center gap-3 rounded-[var(--radius-control)] border border-dashed border-border-strong bg-bg px-6 py-10 text-center">
        <p className="text-sm font-medium text-text">
          Sign in to view your submission history
        </p>
        <p className="max-w-sm text-xs text-text-muted">
          Every attempt, time taken, and score is saved to your account once you
          sign in.
        </p>
        <button
          type="button"
          onClick={onOpenSignIn}
          className="inline-flex min-h-10 cursor-pointer items-center rounded-[var(--radius-control)] bg-primary px-4 text-sm font-medium text-on-primary transition-opacity hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
        >
          Sign in
        </button>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="flex flex-col gap-2.5">
        {Array.from({ length: 3 }).map((_, idx) => (
          <div
            key={idx}
            className="h-14 rounded-[var(--radius-control)] border border-border bg-bg motion-safe:animate-pulse"
          />
        ))}
      </div>
    );
  }

  if (attempts.length === 0) {
    return (
      <div className="rounded-[var(--radius-control)] border border-border bg-bg px-6 py-10 text-center text-sm text-text-muted">
        No attempts yet. Submit your first answer to start tracking progress.
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-2.5">
      {attempts.map((attempt, index) => {
        const attemptNumber = attempts.length - index;
        const marksLabel =
          attempt.marks_awarded > 0
            ? `+${attempt.marks_awarded}`
            : String(attempt.marks_awarded);

        return (
          <article
            key={attempt.id}
            className="flex flex-wrap items-center justify-between gap-3 rounded-[var(--radius-control)] border border-border bg-bg px-4 py-3"
          >
            <div className="flex items-center gap-3">
              {attempt.is_correct ? (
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
              <div className="flex flex-col gap-0.5">
                <span className="text-sm font-medium text-text">
                  Attempt #{attemptNumber} · {formatAnswer(attempt.answer)}
                </span>
                <span className="font-mono text-[11px] text-text-muted tabular-nums">
                  {formatTimestamp(attempt.created_at)}
                </span>
              </div>
            </div>

            <div className="flex items-center gap-3 font-mono text-xs tabular-nums">
              <span className="inline-flex items-center gap-1 text-text-muted">
                <Clock className="h-3.5 w-3.5" aria-hidden="true" />
                {formatDuration(attempt.time_taken_sec)}
              </span>
              <span
                className={
                  attempt.is_correct
                    ? "rounded-[var(--radius-badge)] bg-easy-subtle px-2 py-0.5 font-medium text-easy-text"
                    : "rounded-[var(--radius-badge)] bg-hard-subtle px-2 py-0.5 font-medium text-hard-text"
                }
              >
                {marksLabel}
              </span>
            </div>
          </article>
        );
      })}
    </div>
  );
}

