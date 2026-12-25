import {
  ArrowRight,
  BarChart3,
  Bookmark,
  CheckCircle2,
  Clock,
  History,
  Lock,
  Sparkles,
} from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { STUDY_DESK_QUESTION } from "../data/landingContent";

const TRUST_INITIALS = ["R", "S", "A", "K"];
const ROTATION_INTERVAL_MS = 1200;

export function HeroSection() {
  const [highlightedIndex, setHighlightedIndex] = useState(0);

  useEffect(() => {
    const timer = window.setInterval(() => {
      setHighlightedIndex(
        (prev) => (prev + 1) % STUDY_DESK_QUESTION.options.length,
      );
    }, ROTATION_INTERVAL_MS);

    return () => {
      window.clearInterval(timer);
    };
  }, []);

  return (
    <section className="w-full bg-bg">
      <div className="mx-auto grid max-w-[1280px] grid-cols-1 items-center gap-10 px-4 py-14 sm:px-6 lg:grid-cols-12 lg:gap-12 lg:px-8 lg:py-20">
        <div className="flex flex-col gap-6 lg:col-span-5">
          <div className="flex items-center gap-3 font-mono text-xs tracking-wider text-text-muted uppercase">
            <span
              className="h-2 w-2 rounded-full bg-primary"
              aria-hidden="true"
            />
            <span>Made for the long game</span>
            <span className="h-px flex-1 bg-border" aria-hidden="true" />
          </div>

          <h1 className="text-4xl font-semibold leading-[1.1] tracking-tight text-text sm:text-5xl">
            <span className="block">Practice with purpose.</span>
            <span className="mt-1 block text-text-muted">
              Get there, one question at a time.
            </span>
          </h1>

          <p className="max-w-lg text-base leading-relaxed text-text-muted">
            Previous-year exam questions, thoughtful solutions, and a clear
            picture of your progress. No signup required to start.
          </p>

          <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
            <Link
              to="/problems?exam=gate-da"
              className="inline-flex min-h-11 w-full items-center justify-center gap-2 rounded-[var(--radius-control)] bg-primary px-5 text-sm font-medium text-on-primary transition-opacity hover:opacity-90 sm:w-auto focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
            >
              <span>Start practicing</span>
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </Link>
          </div>

          <div className="flex flex-wrap items-center gap-x-4 gap-y-2 pt-1 text-xs text-text-muted">
            <div className="flex -space-x-1.5" aria-hidden="true">
              {TRUST_INITIALS.map((initial) => (
                <span
                  key={initial}
                  className="inline-flex h-6 w-6 items-center justify-center rounded-full border border-border bg-surface font-mono text-[10px] font-medium text-text"
                >
                  {initial}
                </span>
              ))}
            </div>
            <span>Built for focused practice</span>
            <span className="inline-flex items-center gap-1.5 text-text-muted">
              <CheckCircle2
                className="h-3.5 w-3.5 text-primary"
                aria-hidden="true"
              />
              <span>Free to get started</span>
            </span>
          </div>
        </div>

        <div className="flex flex-col gap-3 lg:col-span-7">
          <div className="flex items-center justify-between font-mono text-xs tracking-wider text-text-muted tabular-nums uppercase">
            <span>Your study desk</span>
            <span>01 / 04</span>
          </div>

          <div
            aria-label="Static sample question preview"
            className="overflow-hidden rounded-[var(--radius-card)] border border-border-strong bg-surface select-none"
          >
            <div className="flex items-center gap-3 border-b border-border bg-surface-raised px-4 py-2.5">
              <div className="hidden items-center gap-1.5 sm:flex">
                <span className="h-2.5 w-2.5 rounded-full bg-border-strong" />
                <span className="h-2.5 w-2.5 rounded-full bg-border-strong" />
                <span className="h-2.5 w-2.5 rounded-full bg-border-strong" />
              </div>
              <div className="mx-auto flex max-w-sm flex-1 items-center justify-center gap-1.5 rounded-[var(--radius-badge)] border border-border bg-bg px-3 py-1 font-mono text-[11px] text-text-muted">
                <Lock className="h-3 w-3 shrink-0" aria-hidden="true" />
                <span className="truncate">{STUDY_DESK_QUESTION.urlSlug}</span>
              </div>
            </div>

            <div className="flex">
              <div className="hidden w-12 shrink-0 flex-col items-center justify-between border-r border-border bg-bg py-4 sm:flex">
                <div className="flex flex-col items-center gap-4 text-text-muted">
                  <Sparkles className="h-4 w-4 text-primary" />
                  <BarChart3 className="h-4 w-4" />
                  <History className="h-4 w-4" />
                </div>
                <span className="inline-flex h-6 w-6 items-center justify-center rounded-full border border-border bg-surface font-mono text-[10px] font-medium text-text">
                  A
                </span>
              </div>

              <div className="flex flex-1 flex-col gap-4 p-4 sm:p-6">
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="font-mono text-[11px] text-text-muted">
                      {STUDY_DESK_QUESTION.breadcrumb}
                    </p>
                    <p className="mt-1 font-mono text-[11px] tracking-wide text-text-muted tabular-nums uppercase">
                      {STUDY_DESK_QUESTION.meta}
                    </p>
                    <h2 className="mt-1 text-lg font-semibold tracking-tight text-text">
                      {STUDY_DESK_QUESTION.title}
                    </h2>
                  </div>
                  <Bookmark
                    className="h-4 w-4 shrink-0 text-text-muted"
                    aria-hidden="true"
                  />
                </div>

                <div className="flex flex-wrap items-center gap-2 font-mono text-[11px]">
                  <span className="rounded-[var(--radius-badge)] border border-primary bg-primary-subtle px-2 py-0.5 font-medium text-primary-text">
                    {STUDY_DESK_QUESTION.difficulty}
                  </span>
                  <span className="rounded-[var(--radius-badge)] border border-border bg-bg px-2 py-0.5 text-text-muted tabular-nums">
                    {STUDY_DESK_QUESTION.marks}
                  </span>
                  <span className="rounded-[var(--radius-badge)] border border-border bg-bg px-2 py-0.5 text-text-muted">
                    {STUDY_DESK_QUESTION.type}
                  </span>
                </div>

                <div className="flex items-center gap-4 border-b border-border text-xs font-medium">
                  <span className="inline-flex min-h-10 items-center border-b-2 border-primary px-1 text-text">
                    Problem
                  </span>
                  <span className="inline-flex min-h-10 items-center border-b-2 border-transparent px-1 text-text-muted">
                    Solution
                  </span>
                  <span className="inline-flex min-h-10 items-center border-b-2 border-transparent px-1 text-text-muted tabular-nums">
                    History {STUDY_DESK_QUESTION.history.length}
                  </span>
                </div>

                <div className="flex flex-col gap-4">
                  <p className="text-sm leading-relaxed text-text">
                    {STUDY_DESK_QUESTION.prompt}
                  </p>

                  <div className="rounded-[var(--radius-control)] border border-border bg-bg px-4 py-3 text-center font-mono text-sm text-text">
                    {STUDY_DESK_QUESTION.formula}
                  </div>

                  <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
                    {STUDY_DESK_QUESTION.options.map((option, index) => {
                      const isHighlighted = index === highlightedIndex;
                      const hideOnMobile = index >= 2;

                      return (
                        <div
                          key={option.label}
                          className={[
                            hideOnMobile ? "hidden sm:flex" : "flex",
                            "min-h-11 items-center gap-3 rounded-[var(--radius-control)] border px-3 text-sm transition-colors duration-500",
                            isHighlighted
                              ? "border-primary bg-primary-subtle text-primary-text"
                              : "border-border bg-bg text-text",
                          ].join(" ")}
                        >
                          <span
                            className={[
                              "inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-[var(--radius-badge)] border font-mono text-xs font-medium transition-colors duration-500",
                              isHighlighted
                                ? "border-primary bg-surface text-primary-text"
                                : "border-border-strong bg-surface text-text",
                            ].join(" ")}
                          >
                            {option.label}
                          </span>
                          <span className="font-mono">{option.text}</span>
                        </div>
                      );
                    })}
                  </div>

                  <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
                    <span className="inline-flex items-center gap-1.5 font-mono text-xs text-text-muted tabular-nums">
                      <Clock className="h-3.5 w-3.5" aria-hidden="true" />
                      <span>00:42</span>
                    </span>
                    <span className="inline-flex min-h-11 items-center gap-2 rounded-[var(--radius-control)] bg-primary px-4 text-sm font-medium text-on-primary">
                      <span>Submit answer</span>
                      <ArrowRight className="h-4 w-4" aria-hidden="true" />
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <p className="text-xs text-text-muted">
            Every attempt leaves a trail.
          </p>
        </div>
      </div>
    </section>
  );
}
