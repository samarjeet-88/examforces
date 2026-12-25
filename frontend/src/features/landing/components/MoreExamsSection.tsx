import { useState, type FormEvent } from "react";

import { notifyExamWaitlist } from "../../../api/auth";
import { ApiClientError } from "../../../api/client";
import { COMING_SOON_EXAMS } from "../data/landingContent";

type FormStatus =
  | "default"
  | "submitting"
  | "success"
  | "already-subscribed"
  | "validation-error"
  | "server-error";

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function MoreExamsSection() {
  const [selectedCode, setSelectedCode] = useState<string>(
    COMING_SOON_EXAMS[0]?.code ?? "GATE_CSE",
  );
  const [otherExam, setOtherExam] = useState("");
  const [email, setEmail] = useState("");
  const [status, setStatus] = useState<FormStatus>("default");
  const [feedback, setFeedback] = useState<string | null>(null);

  const isOther = selectedCode === "OTHER";

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const cleanedEmail = email.trim();
    const cleanedOther = otherExam.trim();

    if (isOther && !cleanedOther) {
      setStatus("validation-error");
      setFeedback("Please tell us which exam you're preparing for.");
      return;
    }

    if (!EMAIL_PATTERN.test(cleanedEmail)) {
      setStatus("validation-error");
      setFeedback("Please enter a valid email address.");
      return;
    }

    const examCode = isOther ? `OTHER_${cleanedOther.slice(0, 50)}` : selectedCode;
    setStatus("submitting");
    setFeedback(null);

    try {
      const res = await notifyExamWaitlist(examCode, cleanedEmail);
      if (res.data?.status === "already_subscribed") {
        setStatus("already-subscribed");
        setFeedback("You're already on the list for this exam.");
      } else {
        setStatus("success");
        setFeedback("Thanks. We'll email you once, when it's ready.");
      }
    } catch (err) {
      setStatus("server-error");
      setFeedback(
        err instanceof ApiClientError
          ? err.message
          : "Something went wrong. Please try again in a moment.",
      );
    }
  }

  return (
    <section
      id="more-exams"
      className="w-full border-t border-border bg-surface"
    >
      <div className="mx-auto max-w-[1120px] px-4 py-16 sm:px-6 lg:px-8 lg:py-24">
        <div className="max-w-2xl">
          <h2 className="text-xl font-semibold tracking-tight text-text sm:text-2xl">
            More exams are on the way
          </h2>
          <p className="mt-2 max-w-[60ch] text-base leading-relaxed text-text-muted">
            Tell us which one you&apos;re preparing for and we&apos;ll email you
            once, when it&apos;s ready.
          </p>

          <form onSubmit={handleSubmit} noValidate className="mt-6 flex flex-col gap-4">
            <div
              role="group"
              aria-label="Choose an upcoming exam"
              className="flex flex-wrap gap-2"
            >
              {COMING_SOON_EXAMS.map((exam) => {
                const active = selectedCode === exam.code;
                return (
                  <button
                    key={exam.code}
                    type="button"
                    aria-pressed={active}
                    onClick={() => {
                      setSelectedCode(exam.code);
                      if (status !== "default") {
                        setStatus("default");
                        setFeedback(null);
                      }
                    }}
                    className={[
                      "inline-flex min-h-11 cursor-pointer items-center rounded-[var(--radius-control)] border px-4 text-sm font-medium transition-colors",
                      "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary",
                      active
                        ? "border-primary bg-primary-subtle text-primary-text"
                        : "border-border bg-bg text-text-muted hover:border-border-strong hover:text-text",
                    ].join(" ")}
                  >
                    {exam.name}
                  </button>
                );
              })}
            </div>

            {isOther ? (
              <div className="max-w-sm">
                <label
                  htmlFor="other-exam-input"
                  className="mb-1.5 block text-sm font-medium text-text"
                >
                  Exam name
                </label>
                <input
                  id="other-exam-input"
                  type="text"
                  value={otherExam}
                  onChange={(e) => {
                    setOtherExam(e.target.value);
                    if (status === "validation-error") {
                      setStatus("default");
                      setFeedback(null);
                    }
                  }}
                  placeholder="e.g. UGC NET, CAT, UPSC"
                  disabled={status === "submitting"}
                  className="min-h-11 w-full rounded-[var(--radius-control)] border border-border bg-bg px-3.5 text-sm text-text placeholder:text-text-muted transition-colors hover:border-border-strong focus-visible:border-primary focus-visible:outline-2 focus-visible:outline-offset-0 focus-visible:outline-primary"
                />
              </div>
            ) : null}

            <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
              <label htmlFor="waitlist-email" className="sr-only">
                Email address
              </label>
              <input
                id="waitlist-email"
                type="email"
                required
                value={email}
                onChange={(e) => {
                  setEmail(e.target.value);
                  if (status !== "default" && status !== "submitting") {
                    setStatus("default");
                    setFeedback(null);
                  }
                }}
                placeholder="you@example.com"
                disabled={status === "submitting"}
                className="min-h-11 flex-1 rounded-[var(--radius-control)] border border-border bg-bg px-3.5 text-sm text-text placeholder:text-text-muted transition-colors hover:border-border-strong focus-visible:border-primary focus-visible:outline-2 focus-visible:outline-offset-0 focus-visible:outline-primary"
              />
              <button
                type="submit"
                disabled={status === "submitting"}
                className="inline-flex min-h-11 shrink-0 cursor-pointer items-center justify-center rounded-[var(--radius-control)] border border-border-strong bg-bg px-5 text-sm font-medium text-text transition-colors hover:bg-surface-raised disabled:cursor-not-allowed disabled:opacity-60 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
              >
                {status === "submitting" ? "Sending..." : "Notify me"}
              </button>
            </div>

            {feedback ? (
              <p
                role={
                  status === "validation-error" || status === "server-error"
                    ? "alert"
                    : "status"
                }
                className={[
                  "text-sm",
                  status === "success"
                    ? "text-primary-text"
                    : status === "validation-error" || status === "server-error"
                      ? "text-danger-text"
                      : "text-text-muted",
                ].join(" ")}
              >
                {feedback}
              </p>
            ) : null}
          </form>
        </div>
      </div>
    </section>
  );
}

