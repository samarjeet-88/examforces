import { Check, ChevronDown, Plus, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";

interface ExamSwitcherProps {
  exams: string[];
  activeExam: string;
  onSelect: (examCode: string) => void;
}

function formatExamLabel(code: string): string {
  return code.replace(/_/g, " ");
}

export function ExamSwitcher({
  exams,
  activeExam,
  onSelect,
}: ExamSwitcherProps) {
  const [open, setOpen] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!open) {
      return;
    }
    function onOutside(e: MouseEvent) {
      if (
        containerRef.current &&
        !containerRef.current.contains(e.target as Node)
      ) {
        setOpen(false);
      }
    }
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", onOutside);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onOutside);
      document.removeEventListener("keydown", onKey);
    };
  }, [open]);

  if (exams.length <= 1) {
    return (
      <span className="font-mono text-sm font-medium text-text-muted">
        {formatExamLabel(activeExam)}
      </span>
    );
  }

  return (
    <>
      <div ref={containerRef} className="relative hidden md:block">
        <button
          type="button"
          aria-expanded={open}
          aria-haspopup="listbox"
          onClick={() => setOpen((prev) => !prev)}
          className="inline-flex min-h-10 cursor-pointer items-center gap-2 rounded-[var(--radius-control)] border border-border-strong bg-surface px-3.5 text-sm font-semibold text-text transition-colors hover:border-primary focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
        >
          <span>{formatExamLabel(activeExam)}</span>
          <ChevronDown
            aria-hidden="true"
            className={[
              "h-4 w-4 text-text-muted transition-transform",
              open ? "rotate-180" : "",
            ].join(" ")}
          />
        </button>

        {open ? (
          <div
            role="listbox"
            className="absolute left-0 top-full z-40 mt-2 w-56 rounded-[var(--radius-card)] border border-border-strong bg-surface p-1.5"
          >
            {exams.map((code) => {
              const selected = code === activeExam;
              return (
                <button
                  key={code}
                  type="button"
                  role="option"
                  aria-selected={selected}
                  onClick={() => {
                    onSelect(code);
                    setOpen(false);
                  }}
                  className={[
                    "flex min-h-10 w-full cursor-pointer items-center justify-between rounded-[var(--radius-control)] px-3 text-left text-sm transition-colors",
                    selected
                      ? "bg-primary-subtle font-medium text-primary-text"
                      : "text-text hover:bg-surface-raised",
                  ].join(" ")}
                >
                  <span>{formatExamLabel(code)}</span>
                  {selected ? (
                    <Check className="h-4 w-4" aria-hidden="true" />
                  ) : null}
                </button>
              );
            })}
            <div className="my-1.5 h-px bg-border" />
            <Link
              to="/profile"
              onClick={() => setOpen(false)}
              className="flex min-h-10 w-full items-center gap-2 rounded-[var(--radius-control)] px-3 text-sm text-text-muted transition-colors hover:bg-surface-raised hover:text-text"
            >
              <Plus className="h-4 w-4" aria-hidden="true" />
              <span>Add another exam</span>
            </Link>
          </div>
        ) : null}
      </div>

      <button
        type="button"
        onClick={() => setMobileOpen(true)}
        className="inline-flex min-h-10 w-fit cursor-pointer items-center gap-2 rounded-[var(--radius-control)] border border-border-strong bg-surface px-3 text-sm font-medium text-text md:hidden"
      >
        <span>{formatExamLabel(activeExam)}</span>
        <ChevronDown className="h-4 w-4 text-text-muted" aria-hidden="true" />
      </button>

      {mobileOpen ? (
        <div
          className="fixed inset-0 z-50 flex items-end bg-panel-dark/70 md:hidden"
          onClick={(e) => {
            if (e.target === e.currentTarget) {
              setMobileOpen(false);
            }
          }}
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-label="Choose exam"
            className="flex w-full flex-col gap-3 rounded-t-[var(--radius-card)] border-t border-border bg-surface p-5"
          >
            <div className="flex items-center justify-between">
              <h2 className="text-base font-semibold text-text">Switch exam</h2>
              <button
                type="button"
                aria-label="Close"
                onClick={() => setMobileOpen(false)}
                className="inline-flex h-10 w-10 cursor-pointer items-center justify-center rounded-[var(--radius-control)] border border-border text-text-muted"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <div className="flex flex-col gap-1.5">
              {exams.map((code) => {
                const selected = code === activeExam;
                return (
                  <button
                    key={code}
                    type="button"
                    onClick={() => {
                      onSelect(code);
                      setMobileOpen(false);
                    }}
                    className={[
                      "flex min-h-11 w-full cursor-pointer items-center justify-between rounded-[var(--radius-control)] border px-3.5 text-sm",
                      selected
                        ? "border-primary bg-primary-subtle font-medium text-primary-text"
                        : "border-border bg-bg text-text",
                    ].join(" ")}
                  >
                    <span>{formatExamLabel(code)}</span>
                    {selected ? <Check className="h-4 w-4" /> : null}
                  </button>
                );
              })}
            </div>
            <Link
              to="/profile"
              onClick={() => setMobileOpen(false)}
              className="flex min-h-11 items-center justify-center gap-2 rounded-[var(--radius-control)] border border-dashed border-border-strong text-sm font-medium text-text-muted"
            >
              <Plus className="h-4 w-4" />
              <span>Add another exam</span>
            </Link>
          </div>
        </div>
      ) : null}
    </>
  );
}

