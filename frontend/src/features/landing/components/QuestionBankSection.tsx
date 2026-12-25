import { ArrowRight } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { fetchSupportedExams } from "../../../api/auth";
import type { ExamOut, ExamTopicCount } from "../../../types/api";
import { FALLBACK_GATE_DA_SUBJECTS } from "../data/landingContent";

export function QuestionBankSection() {
  const [gateDa, setGateDa] = useState<ExamOut | null>(null);
  const [loading, setLoading] = useState(true);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let active = true;

    async function loadExams() {
      try {
        const res = await fetchSupportedExams();
        if (!active) {
          return;
        }
        const found =
          res.data?.find((exam) => exam.code === "GATE_DA") ??
          res.data?.[0] ??
          null;
        if (!found) {
          setFailed(true);
        } else {
          setGateDa(found);
        }
      } catch {
        if (active) {
          setFailed(true);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    void loadExams();
    return () => {
      active = false;
    };
  }, []);

  const totalQuestions = gateDa?.question_count ?? 195;
  const topics: ExamTopicCount[] = failed
    ? FALLBACK_GATE_DA_SUBJECTS.map((subject) => ({
        slug: subject.slug,
        name: subject.name,
        question_count: 0,
      }))
    : (gateDa?.topics ?? []);

  return (
    <section
      id="question-bank"
      className="w-full border-t border-border bg-bg"
    >
      <div className="mx-auto max-w-[1120px] px-4 py-16 sm:px-6 lg:px-8 lg:py-24">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div className="flex flex-col gap-2">
            <h2 className="text-balance text-2xl font-semibold tracking-tight text-text tabular-nums sm:text-3xl">
              {failed
                ? "Questions from three GATE DA papers"
                : `${totalQuestions} questions from three GATE DA papers`}
            </h2>
            <p className="max-w-[60ch] text-base leading-relaxed text-text-muted">
              From the 2024, 2025 and 2026 papers, with answers from the
              official answer keys.
            </p>
          </div>

          <Link
            to="/problems?exam=gate-da"
            className="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-[var(--radius-control)] bg-primary px-5 text-sm font-medium text-on-primary transition-opacity hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            <span>
              {failed
                ? "Browse all questions"
                : `Browse all ${totalQuestions} questions`}
            </span>
            <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Link>
        </div>

        <div className="mt-8 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {loading
            ? Array.from({ length: 8 }).map((_, index) => (
                <div
                  key={index}
                  aria-hidden="true"
                  className="flex min-h-[104px] flex-col justify-between gap-4 rounded-[var(--radius-control)] border border-border bg-surface p-4 motion-safe:animate-pulse"
                >
                  <div className="h-4 w-3/4 rounded-[var(--radius-badge)] bg-surface-raised" />
                  <div className="flex flex-col gap-2">
                    <div className="ml-auto h-3.5 w-8 rounded-[var(--radius-badge)] bg-surface-raised" />
                    <div className="h-1 w-full rounded-full bg-surface-raised" />
                  </div>
                </div>
              ))
            : topics.map((topic) => {
                const sharePercent =
                  !failed && totalQuestions > 0
                    ? Math.round((topic.question_count / totalQuestions) * 100)
                    : 0;

                return (
                  <Link
                    key={topic.slug}
                    to={`/problems?exam=gate-da&topic=${topic.slug}`}
                    className="group flex min-h-[104px] flex-col justify-between gap-4 rounded-[var(--radius-control)] border border-border bg-surface p-4 transition-colors hover:border-border-strong hover:bg-surface-raised focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <span className="text-base leading-snug font-medium text-text">
                        {topic.name}
                      </span>
                      <ArrowRight
                        aria-hidden="true"
                        className="mt-0.5 h-4 w-4 shrink-0 text-text-muted opacity-0 transition-opacity group-hover:opacity-100 motion-reduce:transition-none"
                      />
                    </div>

                    {!failed ? (
                      <div className="flex flex-col gap-2">
                        <span className="self-end text-sm font-medium text-text-muted tabular-nums">
                          {topic.question_count}
                        </span>
                        <div
                          className="h-1 w-full overflow-hidden rounded-full bg-border"
                          aria-hidden="true"
                        >
                          <div
                            className="h-full rounded-full bg-primary"
                            style={{ width: `${sharePercent}%` }}
                          />
                        </div>
                      </div>
                    ) : null}
                  </Link>
                );
              })}
        </div>
      </div>
    </section>
  );
}

