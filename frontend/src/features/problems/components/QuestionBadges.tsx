import {
  Bookmark,
  CheckCircle2,
  Circle,
  SignalHigh,
  SignalLow,
  SignalMedium,
  XCircle,
} from "lucide-react";

import type { QuestionDifficulty, QuestionStatus } from "../../../types/api";

export function StatusIcon({ status }: { status: QuestionStatus }) {
  if (status === "completed") {
    return (
      <CheckCircle2
        aria-label="Solved"
        className="h-4 w-4 text-easy"
      />
    );
  }
  if (status === "wrong") {
    return (
      <XCircle
        aria-label="Attempted wrong"
        className="h-4 w-4 text-hard"
      />
    );
  }
  if (status === "bookmarked") {
    return (
      <Bookmark
        aria-label="Bookmarked"
        className="h-4 w-4 fill-medium text-medium"
      />
    );
  }
  return <Circle aria-label="Unattempted" className="h-4 w-4 text-text-muted" />;
}

export function DifficultyBadge({
  difficulty,
}: {
  difficulty: QuestionDifficulty | null;
}) {
  if (difficulty === "easy") {
    return (
      <span className="inline-flex items-center gap-1 rounded-[var(--radius-badge)] bg-easy-subtle px-2 py-0.5 text-xs font-medium text-easy-text">
        <SignalLow className="h-3.5 w-3.5" aria-hidden="true" />
        <span>Easy</span>
      </span>
    );
  }
  if (difficulty === "medium") {
    return (
      <span className="inline-flex items-center gap-1 rounded-[var(--radius-badge)] bg-medium-subtle px-2 py-0.5 text-xs font-medium text-medium-text">
        <SignalMedium className="h-3.5 w-3.5" aria-hidden="true" />
        <span>Medium</span>
      </span>
    );
  }
  if (difficulty === "hard") {
    return (
      <span className="inline-flex items-center gap-1 rounded-[var(--radius-badge)] bg-hard-subtle px-2 py-0.5 text-xs font-medium text-hard-text">
        <SignalHigh className="h-3.5 w-3.5" aria-hidden="true" />
        <span>Hard</span>
      </span>
    );
  }
  return <span className="text-xs text-text-muted">—</span>;
}
