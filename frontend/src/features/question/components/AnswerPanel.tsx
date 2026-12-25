import { CheckCircle2, Clock, XCircle } from "lucide-react";

import { Button } from "../../../components/ui/Button";
import { MathMarkdown } from "../../../components/ui/MathMarkdown";
import type { AttemptResultOut, QuestionDetailOut } from "../../../types/api";

interface AnswerPanelProps {
  question: QuestionDetailOut;
  selectedOption: string;
  selectedOptions: string[];
  natValue: string;
  elapsedSec: number;
  submitting: boolean;
  submitError: string | null;
  result: AttemptResultOut | null;
  onSelectMcq: (label: string) => void;
  onToggleMsq: (label: string) => void;
  onChangeNat: (value: string) => void;
  onClear: () => void;
  onSubmit: () => void;
}

function formatTimer(totalSec: number): string {
  const mins = Math.floor(totalSec / 60);
  const secs = totalSec % 60;
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
}

function formatCorrectAnswer(result: AttemptResultOut): string {
  const correct = result.correct_answer;
  if (typeof correct.option === "string") {
    return `Correct answer: Option ${correct.option}`;
  }
  if (Array.isArray(correct.options) && correct.options.length > 0) {
    return `Correct answers: ${correct.options.join(", ")}`;
  }
  if (typeof correct.min === "number" && typeof correct.max === "number") {
    return correct.min === correct.max
      ? `Correct answer: ${correct.min}`
      : `Accepted range: ${correct.min} to ${correct.max}`;
  }
  return "";
}

export function AnswerPanel({
  question,
  selectedOption,
  selectedOptions,
  natValue,
  elapsedSec,
  submitting,
  submitError,
  result,
  onSelectMcq,
  onToggleMsq,
  onChangeNat,
  onClear,
  onSubmit,
}: AnswerPanelProps) {
  const qType = question.type.toUpperCase();
  const hasAnswer =
    qType === "MCQ"
      ? Boolean(selectedOption)
      : qType === "MSQ"
        ? selectedOptions.length > 0
        : natValue.trim().length > 0;

  const typeLabel =
    qType === "MCQ"
      ? "Single choice (MCQ)"
      : qType === "MSQ"
        ? "Multiple select (MSQ)"
        : "Numerical answer (NAT)";

  const hintLabel =
    qType === "MCQ"
      ? `Keys 1–${question.options.length || 4} to select · Negative marking: ${
          question.negative_marks > 0 ? `-${question.negative_marks}` : "0"
        }`
      : qType === "MSQ"
        ? "Select all correct options · Negative marking: 0"
        : "Enter your numerical value · Negative marking: 0";

  return (
    <aside className="flex flex-col gap-4 rounded-[var(--radius-card)] border border-border bg-surface p-5 lg:sticky lg:top-20">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h2 className="text-sm font-semibold text-text">{typeLabel}</h2>
          <p className="mt-0.5 text-xs text-text-muted">{hintLabel}</p>
        </div>
        <span className="inline-flex shrink-0 items-center gap-1.5 rounded-[var(--radius-control)] border border-border bg-bg px-2.5 py-1 font-mono text-xs text-text-muted tabular-nums">
          <Clock className="h-3.5 w-3.5" aria-hidden="true" />
          <span>{formatTimer(elapsedSec)}</span>
        </span>
      </div>

      {qType === "MCQ" || qType === "MSQ" ? (
        <div className="flex flex-col gap-2.5">
          {question.options.map((opt, idx) => {
            const isSelected =
              qType === "MCQ"
                ? selectedOption === opt.label
                : selectedOptions.includes(opt.label);

            return (
              <button
                key={opt.label}
                type="button"
                aria-pressed={isSelected}
                onClick={() =>
                  qType === "MCQ"
                    ? onSelectMcq(opt.label)
                    : onToggleMsq(opt.label)
                }
                className={[
                  "flex min-h-12 w-full cursor-pointer items-start gap-3 rounded-[var(--radius-control)] border px-3.5 py-3 text-left text-sm transition-colors",
                  "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary",
                  isSelected
                    ? "border-primary bg-primary-subtle text-text"
                    : "border-border bg-bg text-text hover:border-border-strong",
                ].join(" ")}
              >
                <span
                  className={[
                    "mt-0.5 inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-[var(--radius-badge)] border font-mono text-xs font-semibold",
                    isSelected
                      ? "border-primary bg-primary text-on-primary"
                      : "border-border-strong bg-surface text-text-muted",
                  ].join(" ")}
                >
                  {qType === "MCQ" ? idx + 1 : opt.label}
                </span>
                <MathMarkdown content={opt.text_md} inline />
              </button>
            );
          })}
        </div>
      ) : (
        <div className="flex flex-col gap-2">
          <label
            htmlFor="nat-answer-input"
            className="text-xs font-medium text-text-muted"
          >
            Your answer
          </label>
          <input
            id="nat-answer-input"
            type="number"
            inputMode="decimal"
            step="any"
            value={natValue}
            onChange={(e) => onChangeNat(e.target.value)}
            placeholder="e.g. 14.5"
            className="min-h-12 w-full rounded-[var(--radius-control)] border border-border bg-bg px-3.5 font-mono text-sm text-text placeholder:text-text-muted [appearance:textfield] focus-visible:border-primary focus-visible:outline-2 focus-visible:outline-offset-0 focus-visible:outline-primary [&::-webkit-inner-spin-button]:appearance-none [&::-webkit-outer-spin-button]:appearance-none"
          />
        </div>
      )}

      {submitError ? (
        <div
          role="alert"
          className="rounded-[var(--radius-control)] border border-danger bg-danger-subtle px-3 py-2 text-xs text-danger-text"
        >
          {submitError}
        </div>
      ) : null}

      {result ? (
        <div
          role="status"
          className={[
            "flex items-start gap-2.5 rounded-[var(--radius-control)] border px-3.5 py-3 text-sm",
            result.is_correct
              ? "border-easy bg-easy-subtle text-easy-text"
              : "border-hard bg-hard-subtle text-hard-text",
          ].join(" ")}
        >
          {result.is_correct ? (
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0" />
          ) : (
            <XCircle className="mt-0.5 h-4 w-4 shrink-0" />
          )}
          <div className="flex flex-col gap-0.5">
            <span className="font-semibold">
              {result.is_correct ? "Correct!" : "Incorrect"} (
              {result.marks_awarded > 0
                ? `+${result.marks_awarded}`
                : result.marks_awarded}{" "}
              marks)
            </span>
            {result.is_correct && formatCorrectAnswer(result) ? (
              <span className="text-xs opacity-90">
                {formatCorrectAnswer(result)}
              </span>
            ) : null}
          </div>
        </div>
      ) : null}

      <div className="flex items-center gap-2.5 pt-1">
        <Button
          type="button"
          variant="secondary"
          disabled={!hasAnswer || submitting}
          onClick={onClear}
        >
          Clear
        </Button>
        <Button
          type="button"
          fullWidth
          isLoading={submitting}
          disabled={!hasAnswer}
          onClick={onSubmit}
        >
          Submit answer
        </Button>
      </div>
    </aside>
  );
}

