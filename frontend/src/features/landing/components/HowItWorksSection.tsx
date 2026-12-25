import { ArrowRight, CheckCircle2, Lock } from "lucide-react";
import { useEffect, useRef, useState, type ReactNode } from "react";
import { Link } from "react-router-dom";

interface FlowStep {
  number: number;
  title: string;
  description: string;
  snippet: ReactNode;
}

function FindQuestionsSnippet() {
  return (
    <div
      aria-hidden="true"
      className="flex h-40 flex-col gap-2.5 overflow-hidden rounded-[var(--radius-control)] border border-border bg-bg p-3 select-none"
    >
      <div className="flex flex-wrap gap-1.5">
        <span className="rounded-[var(--radius-badge)] border border-primary bg-primary-subtle px-2 py-0.5 text-xs font-medium text-primary-text">
          Probability
        </span>
        <span className="rounded-[var(--radius-badge)] border border-border bg-surface px-2 py-0.5 text-xs text-text-muted">
          2026
        </span>
        <span className="rounded-[var(--radius-badge)] border border-border bg-surface px-2 py-0.5 text-xs text-text-muted">
          Easy
        </span>
      </div>
      <div className="flex flex-1 flex-col justify-between gap-1.5">
        {[
          { label: "Q.14", text: "Conditional probability", tag: "MCQ" },
          { label: "Q.20", text: "Positive integer solutions", tag: "MCQ" },
          { label: "Q.31", text: "Expected value of X", tag: "NAT" },
        ].map((row) => (
          <div
            key={row.label}
            className="flex items-center justify-between gap-2 rounded-[var(--radius-badge)] border border-border bg-surface px-2.5 py-1.5 text-xs"
          >
            <span className="truncate text-text">
              <span className="mr-1.5 text-text-muted tabular-nums">
                {row.label}
              </span>
              {row.text}
            </span>
            <span className="shrink-0 text-text-muted">{row.tag}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

function WorkOnQuestionSnippet() {
  return (
    <div
      aria-hidden="true"
      className="flex h-40 flex-col justify-between gap-2 overflow-hidden rounded-[var(--radius-control)] border border-border bg-bg p-3 select-none"
    >
      <div className="flex flex-col gap-1.5">
        <div className="h-2.5 w-4/5 rounded-full bg-border-strong" />
        <div className="h-2.5 w-3/5 rounded-full bg-border" />
      </div>
      <div className="grid grid-cols-2 gap-1.5 text-xs">
        {[
          { label: "A", value: "4π", selected: false },
          { label: "B", value: "16π", selected: true },
          { label: "C", value: "4π²", selected: false },
          { label: "D", value: "16π²", selected: false },
        ].map((opt) => (
          <div
            key={opt.label}
            className={[
              "flex items-center gap-2 rounded-[var(--radius-badge)] border px-2 py-2",
              opt.selected
                ? "border-primary bg-primary-subtle font-medium text-primary-text"
                : "border-border bg-surface text-text-muted",
            ].join(" ")}
          >
            <span
              className={[
                "inline-flex h-4 w-4 shrink-0 items-center justify-center rounded-sm border text-[10px]",
                opt.selected
                  ? "border-primary bg-surface text-primary-text"
                  : "border-border-strong bg-bg text-text-muted",
              ].join(" ")}
            >
              {opt.label}
            </span>
            <span>{opt.value}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

function SubmitSnippet() {
  return (
    <div
      aria-hidden="true"
      className="relative flex h-40 items-center justify-center overflow-hidden rounded-[var(--radius-control)] border border-border bg-bg p-3 select-none"
    >
      <div className="flex w-full flex-col gap-2 opacity-35">
        <div className="h-2.5 w-3/4 rounded-full bg-border-strong" />
        <div className="grid grid-cols-2 gap-1.5">
          <div className="h-7 rounded-[var(--radius-badge)] border border-border bg-surface" />
          <div className="h-7 rounded-[var(--radius-badge)] border border-primary bg-primary-subtle" />
          <div className="h-7 rounded-[var(--radius-badge)] border border-border bg-surface" />
          <div className="h-7 rounded-[var(--radius-badge)] border border-border bg-surface" />
        </div>
      </div>

      <div className="absolute inset-x-4 flex flex-col gap-2 rounded-[var(--radius-control)] border border-border-strong bg-surface p-3">
        <div className="flex items-center gap-1.5 text-xs font-semibold text-text">
          <Lock className="h-3.5 w-3.5 text-primary" />
          <span>Sign in to submit</span>
        </div>
        <div className="h-6 w-full rounded-[var(--radius-badge)] border border-border bg-bg" />
        <div className="flex h-6 w-full items-center justify-center rounded-[var(--radius-badge)] bg-primary text-[11px] font-medium text-on-primary">
          Continue
        </div>
      </div>
    </div>
  );
}

function CheckAndReviewSnippet() {
  return (
    <div
      aria-hidden="true"
      className="flex h-40 flex-col justify-between gap-2 overflow-hidden rounded-[var(--radius-control)] border border-border bg-bg p-3 select-none"
    >
      <div className="flex items-center gap-1.5 rounded-[var(--radius-badge)] border border-primary bg-primary-subtle px-2.5 py-1 text-xs font-medium text-primary-text">
        <CheckCircle2 className="h-3.5 w-3.5 shrink-0" />
        <span>Correct · Solution unlocked</span>
      </div>

      <div className="flex flex-col gap-2 rounded-[var(--radius-badge)] border border-border bg-surface p-2.5">
        <div className="flex flex-col gap-1">
          <div className="flex items-center justify-between text-xs">
            <span className="text-text">Probability</span>
            <span className="text-text-muted tabular-nums">82%</span>
          </div>
          <div className="h-1.5 w-full overflow-hidden rounded-full bg-border">
            <div className="h-full w-[82%] rounded-full bg-primary" />
          </div>
        </div>
        <div className="flex flex-col gap-1">
          <div className="flex items-center justify-between text-xs">
            <span className="text-text">Linear Algebra</span>
            <span className="text-text-muted tabular-nums">54%</span>
          </div>
          <div className="h-1.5 w-full overflow-hidden rounded-full bg-border">
            <div className="h-full w-[54%] rounded-full bg-border-strong" />
          </div>
        </div>
      </div>
    </div>
  );
}

const FLOW_STEPS: FlowStep[] = [
  {
    number: 1,
    title: "Find questions",
    description:
      "Browse by subject, year or difficulty. No account needed.",
    snippet: <FindQuestionsSnippet />,
  },
  {
    number: 2,
    title: "Work on a question",
    description:
      "Open any question, read it, and choose or type your answer.",
    snippet: <WorkOnQuestionSnippet />,
  },
  {
    number: 3,
    title: "Submit",
    description:
      "Sign in when you submit. Your selection is kept and saved.",
    snippet: <SubmitSnippet />,
  },
  {
    number: 4,
    title: "Check and review",
    description:
      "See your result, read the solution, and spot weak topics.",
    snippet: <CheckAndReviewSnippet />,
  },
];

interface TrackGeometry {
  hLeft: number;
  hTop: number;
  hWidth: number;
  vLeft: number;
  vTop: number;
  vHeight: number;
}

export function HowItWorksSection() {
  const trackWrapperRef = useRef<HTMLDivElement | null>(null);
  const firstCircleRef = useRef<HTMLSpanElement | null>(null);
  const lastCircleRef = useRef<HTMLSpanElement | null>(null);

  const [geometry, setGeometry] = useState<TrackGeometry>({
    hLeft: 16,
    hTop: 16,
    hWidth: 0,
    vLeft: 16,
    vTop: 16,
    vHeight: 0,
  });

  useEffect(() => {
    function measure() {
      const wrapper = trackWrapperRef.current;
      const first = firstCircleRef.current;
      const last = lastCircleRef.current;
      if (!wrapper || !first || !last) {
        return;
      }

      const wRect = wrapper.getBoundingClientRect();
      const fRect = first.getBoundingClientRect();
      const lRect = last.getBoundingClientRect();

      const fCenterX = fRect.left - wRect.left + fRect.width / 2;
      const fCenterY = fRect.top - wRect.top + fRect.height / 2;
      const lCenterX = lRect.left - wRect.left + lRect.width / 2;
      const lCenterY = lRect.top - wRect.top + lRect.height / 2;

      setGeometry({
        hLeft: fCenterX,
        hTop: fCenterY - 1,
        hWidth: Math.max(0, lCenterX - fCenterX),
        vLeft: fCenterX - 1,
        vTop: fCenterY,
        vHeight: Math.max(0, lCenterY - fCenterY),
      });
    }

    measure();
    const wrapper = trackWrapperRef.current;
    if (!wrapper) {
      return;
    }

    const ro = new ResizeObserver(measure);
    ro.observe(wrapper);
    window.addEventListener("resize", measure);
    return () => {
      ro.disconnect();
      window.removeEventListener("resize", measure);
    };
  }, []);

  return (
    <section
      id="how-it-works"
      className="w-full scroll-mt-16 border-t border-border bg-surface"
    >
      <div className="mx-auto max-w-[1120px] px-4 py-16 sm:px-6 lg:px-8 lg:py-24">
        <h2 className="text-2xl font-semibold tracking-tight text-text sm:text-3xl">
          How it works
        </h2>

        <div ref={trackWrapperRef} className="relative mt-10 w-full">
          <div
            aria-hidden="true"
            style={{
              left: `${geometry.hLeft}px`,
              top: `${geometry.hTop}px`,
              width: `${geometry.hWidth}px`,
            }}
            className="pointer-events-none absolute hidden h-0.5 bg-primary lg:block"
          />

          <div
            aria-hidden="true"
            style={{
              left: `${geometry.vLeft}px`,
              top: `${geometry.vTop}px`,
              height: `${geometry.vHeight}px`,
            }}
            className="pointer-events-none absolute w-0.5 bg-primary lg:hidden"
          />

          <ol className="relative grid w-full grid-cols-1 gap-10 lg:grid-cols-4 lg:gap-6">
            {FLOW_STEPS.map((step, index) => {
              const isFirst = index === 0;
              const isLast = index === FLOW_STEPS.length - 1;

              return (
                <li
                  key={step.number}
                  className="grid grid-cols-[2rem_1fr] gap-x-4 lg:flex lg:flex-col lg:justify-between lg:gap-4"
                >
                  <div className="flex flex-col items-start">
                    <span
                      ref={
                        isFirst
                          ? firstCircleRef
                          : isLast
                            ? lastCircleRef
                            : undefined
                      }
                      className="relative z-10 inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-primary bg-primary text-sm font-semibold text-on-primary tabular-nums"
                    >
                      {step.number}
                    </span>
                  </div>

                  <div className="flex min-w-0 flex-1 flex-col justify-between gap-4">
                    <div className="flex flex-col gap-1.5">
                      <h3 className="text-lg font-semibold tracking-tight text-text">
                        {step.title}
                      </h3>
                      <p className="text-base leading-relaxed text-text-muted">
                        {step.description}
                      </p>
                    </div>

                    {step.snippet}
                  </div>
                </li>
              );
            })}
          </ol>
        </div>

        <div className="mt-12">
          <Link
            to="/problems?exam=gate-da"
            className="inline-flex min-h-11 items-center justify-center gap-2 rounded-[var(--radius-control)] bg-primary px-5 text-sm font-medium text-on-primary transition-opacity hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            <span>Start practicing</span>
            <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Link>
        </div>
      </div>
    </section>
  );
}
