import {
  ArrowLeft,
  Bookmark,
  ChevronLeft,
  ChevronRight,
  FileText,
  History,
  Info,
} from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";

import { fetchCurrentUser } from "../../api/auth";
import { ApiClientError } from "../../api/client";
import { fetchProfile } from "../../api/profile";
import {
  addBookmark,
  fetchQuestionDetail,
  fetchQuestionHistory,
  removeBookmark,
  submitQuestionAttempt,
} from "../../api/questions";
import { ProblemsNavbar } from "../problems/components/ProblemsNavbar";
import { DifficultyBadge } from "../problems/components/QuestionBadges";
import { formatMarks } from "../problems/utils/format";
import type {
  AttemptAnswerPayload,
  AttemptResultOut,
  HistoryAttemptOut,
  QuestionDetailOut,
  UserOut,
} from "../../types/api";
import { AnswerPanel } from "./components/AnswerPanel";
import { HistoryPanel } from "./components/history/HistoryPanel";
import { SignInModal } from "./components/SignInModal";
import { MathMarkdown } from "../../components/ui/MathMarkdown";

type ActiveTab = "description" | "history";

export function QuestionPage() {
  const { questionId } = useParams<{ questionId: string }>();
  const navigate = useNavigate();
  const location = useLocation();
  const fromSearch =
    (location.state as { fromSearch?: string } | null)?.fromSearch ?? "";
  const backToListUrl = `/questions${fromSearch}`;

  const [user, setUser] = useState<UserOut | null>(null);
  const [avatarUrl, setAvatarUrl] = useState<string | null>(null);
  const [currentStreak, setCurrentStreak] = useState(0);
  const [question, setQuestion] = useState<QuestionDetailOut | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [activeTab, setActiveTab] = useState<ActiveTab>("description");
  const [attempts, setAttempts] = useState<HistoryAttemptOut[]>([]);
  const [historyLoading, setHistoryLoading] = useState(false);

  const [selectedOption, setSelectedOption] = useState("");
  const [selectedOptions, setSelectedOptions] = useState<string[]>([]);
  const [natValue, setNatValue] = useState("");
  const [elapsedSec, setElapsedSec] = useState(0);

  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [result, setResult] = useState<AttemptResultOut | null>(null);
  const [bookmarkBusy, setBookmarkBusy] = useState(false);
  const [signInOpen, setSignInOpen] = useState(false);

  useEffect(() => {
    let active = true;
    async function loadUser() {
      try {
        const meRes = await fetchCurrentUser();
        if (!active || !meRes.data) {
          return;
        }
        setUser(meRes.data);
        try {
          const profileRes = await fetchProfile();
          if (active) {
            setAvatarUrl(profileRes.data?.avatar_url ?? null);
            setCurrentStreak(profileRes.data?.current_streak ?? 0);
          }
        } catch {
          if (active) {
            setAvatarUrl(null);
            setCurrentStreak(0);
          }
        }
      } catch {
        if (active) {
          setUser(null);
          setAvatarUrl(null);
          setCurrentStreak(0);
        }
      }
    }
    void loadUser();
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!questionId) {
      return;
    }
    let active = true;

    async function loadQuestion() {
      setLoading(true);
      setError(null);
      setSelectedOption("");
      setSelectedOptions([]);
      setNatValue("");
      setElapsedSec(0);
      setResult(null);
      setSubmitError(null);
      setActiveTab("description");

      try {
        const res = await fetchQuestionDetail(questionId!);
        if (active && res.data) {
          setQuestion(res.data);
        }
      } catch (err) {
        if (active) {
          setError(
            err instanceof ApiClientError
              ? err.message
              : "Could not load question.",
          );
          setQuestion(null);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    void loadQuestion();
    return () => {
      active = false;
    };
  }, [questionId]);

  useEffect(() => {
    if (!questionId || !user) {
      setAttempts([]);
      return;
    }
    let active = true;
    async function loadHistory() {
      setHistoryLoading(true);
      try {
        const res = await fetchQuestionHistory(questionId!);
        if (active && res.data) {
          setAttempts(res.data);
        }
      } catch {
        if (active) {
          setAttempts([]);
        }
      } finally {
        if (active) {
          setHistoryLoading(false);
        }
      }
    }
    void loadHistory();
    return () => {
      active = false;
    };
  }, [questionId, user]);

  useEffect(() => {
    if (loading || !question || result?.is_correct) {
      return;
    }
    const timer = window.setInterval(() => {
      setElapsedSec((prev) => prev + 1);
    }, 1000);
    return () => {
      window.clearInterval(timer);
    };
  }, [loading, question, result?.is_correct]);

  useEffect(() => {
    if (!question || question.type.toUpperCase() !== "MCQ" || signInOpen) {
      return;
    }
    function onKeyDown(event: KeyboardEvent) {
      const target = event.target as HTMLElement | null;
      if (
        target &&
        (target.tagName === "INPUT" ||
          target.tagName === "TEXTAREA" ||
          target.tagName === "SELECT")
      ) {
        return;
      }
      const num = Number(event.key);
      if (num >= 1 && num <= question!.options.length) {
        const opt = question!.options[num - 1];
        if (opt) {
          setSelectedOption(opt.label);
          setResult(null);
        }
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => {
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [question, signInOpen]);

  function handleToggleMsq(label: string) {
    setResult(null);
    setSelectedOptions((prev) =>
      prev.includes(label)
        ? prev.filter((item) => item !== label)
        : [...prev, label],
    );
  }

  function handleClear() {
    setSelectedOption("");
    setSelectedOptions([]);
    setNatValue("");
    setResult(null);
    setSubmitError(null);
  }

  async function handleToggleBookmark() {
    if (!question) {
      return;
    }
    if (!user) {
      setSignInOpen(true);
      return;
    }
    setBookmarkBusy(true);
    try {
      const res = question.is_bookmarked
        ? await removeBookmark(question.id)
        : await addBookmark(question.id);
      if (res.data) {
        setQuestion((prev) =>
          prev ? { ...prev, is_bookmarked: res.data!.bookmarked } : prev,
        );
      }
    } finally {
      setBookmarkBusy(false);
    }
  }

  async function handleSubmit() {
    if (!question) {
      return;
    }
    if (!user) {
      setSignInOpen(true);
      return;
    }

    const qType = question.type.toUpperCase();
    let answer: AttemptAnswerPayload;
    if (qType === "MCQ") {
      answer = { option: selectedOption };
    } else if (qType === "MSQ") {
      answer = { options: selectedOptions };
    } else {
      const parsed = Number(natValue);
      if (!Number.isFinite(parsed)) {
        setSubmitError("Please enter a valid number.");
        return;
      }
      answer = { value: parsed };
    }

    setSubmitting(true);
    setSubmitError(null);
    try {
      const res = await submitQuestionAttempt(question.id, answer, elapsedSec);
      if (res.data) {
        setResult(res.data);
        setCurrentStreak(res.data.current_streak);
        const historyRes = await fetchQuestionHistory(question.id);
        if (historyRes.data) {
          setAttempts(historyRes.data);
        }
      }
    } catch (err) {
      if (err instanceof ApiClientError && err.status === 401) {
        setUser(null);
        setSignInOpen(true);
        return;
      }
      setSubmitError(
        err instanceof ApiClientError
          ? err.message
          : "Could not submit your answer. Please try again.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  function handleSignedIn(loggedInUser: UserOut) {
    setUser(loggedInUser);
    setSignInOpen(false);
    void fetchProfile()
      .then((res) => {
        setAvatarUrl(res.data?.avatar_url ?? null);
        setCurrentStreak(res.data?.current_streak ?? 0);
      })
      .catch(() => {
        setAvatarUrl(null);
        setCurrentStreak(0);
      });
  }

  return (
    <div className="min-h-screen w-full bg-bg text-text">
      <ProblemsNavbar
        user={user}
        avatarUrl={avatarUrl}
        currentStreak={currentStreak}
      />

      {!user && !loading ? (
        <div className="border-b border-border bg-primary-subtle/60">
          <div className="mx-auto flex max-w-[1280px] flex-wrap items-center justify-between gap-3 px-4 py-2 text-xs sm:px-6 lg:px-8">
            <span className="inline-flex items-center gap-2 text-primary-text">
              <Info className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
              <span>
                Practicing as a guest — Sign in to save your progress and
                submission history.
              </span>
            </span>
            <button
              type="button"
              onClick={() => setSignInOpen(true)}
              className="inline-flex min-h-8 cursor-pointer items-center rounded-[var(--radius-control)] border border-primary bg-surface px-3 text-xs font-medium text-primary-text hover:bg-primary-subtle"
            >
              Sign in
            </button>
          </div>
        </div>
      ) : null}

      <main className="mx-auto flex max-w-[1280px] flex-col gap-5 px-4 py-6 sm:px-6 lg:px-8">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Link
              to={backToListUrl}
              className="inline-flex min-h-10 items-center gap-1.5 rounded-[var(--radius-control)] border border-border bg-surface px-3 text-sm font-medium text-text transition-colors hover:border-border-strong"
            >
              <ArrowLeft className="h-4 w-4" aria-hidden="true" />
              <span>Problem list</span>
            </Link>

            <button
              type="button"
              aria-label="Previous question"
              disabled={!question?.prev_question_id}
              onClick={() =>
                question?.prev_question_id &&
                navigate(`/questions/${question.prev_question_id}`, {
                  state: { fromSearch },
                })
              }
              className="inline-flex h-10 w-10 cursor-pointer items-center justify-center rounded-[var(--radius-control)] border border-border bg-surface text-text transition-colors hover:border-border-strong disabled:cursor-not-allowed disabled:opacity-40"
            >
              <ChevronLeft className="h-4 w-4" />
            </button>

            <button
              type="button"
              aria-label="Next question"
              disabled={!question?.next_question_id}
              onClick={() =>
                question?.next_question_id &&
                navigate(`/questions/${question.next_question_id}`, {
                  state: { fromSearch },
                })
              }
              className="inline-flex h-10 w-10 cursor-pointer items-center justify-center rounded-[var(--radius-control)] border border-border bg-surface text-text transition-colors hover:border-border-strong disabled:cursor-not-allowed disabled:opacity-40"
            >
              <ChevronRight className="h-4 w-4" />
            </button>

            <button
              type="button"
              disabled={!question || bookmarkBusy}
              onClick={() => void handleToggleBookmark()}
              aria-pressed={Boolean(question?.is_bookmarked)}
              className={[
                "inline-flex min-h-10 cursor-pointer items-center gap-1.5 rounded-[var(--radius-control)] border px-3 text-sm font-medium transition-colors",
                question?.is_bookmarked
                  ? "border-medium bg-medium-subtle text-medium-text"
                  : "border-border bg-surface text-text hover:border-border-strong",
              ].join(" ")}
            >
              <Bookmark
                className={[
                  "h-4 w-4",
                  question?.is_bookmarked ? "fill-current" : "",
                ].join(" ")}
                aria-hidden="true"
              />
              <span>{question?.is_bookmarked ? "Bookmarked" : "Bookmark"}</span>
            </button>
          </div>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <div className="h-96 rounded-[var(--radius-card)] border border-border bg-surface motion-safe:animate-pulse lg:col-span-7" />
            <div className="h-80 rounded-[var(--radius-card)] border border-border bg-surface motion-safe:animate-pulse lg:col-span-5" />
          </div>
        ) : error || !question ? (
          <div className="rounded-[var(--radius-card)] border border-danger bg-danger-subtle p-8 text-center text-sm text-danger-text">
            {error ?? "Question not found."}
          </div>
        ) : (
          <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-12">
            <section className="flex flex-col overflow-hidden rounded-[var(--radius-card)] border border-border bg-surface lg:col-span-7">
              <div className="flex items-center gap-1 border-b border-border bg-surface-raised/50 px-4">
                <button
                  type="button"
                  onClick={() => setActiveTab("description")}
                  className={[
                    "inline-flex min-h-12 cursor-pointer items-center gap-2 border-b-2 px-3 text-sm font-medium transition-colors",
                    activeTab === "description"
                      ? "border-primary text-text"
                      : "border-transparent text-text-muted hover:text-text",
                  ].join(" ")}
                >
                  <FileText className="h-4 w-4" aria-hidden="true" />
                  <span>Description</span>
                </button>
                <button
                  type="button"
                  onClick={() => setActiveTab("history")}
                  className={[
                    "inline-flex min-h-12 cursor-pointer items-center gap-2 border-b-2 px-3 text-sm font-medium transition-colors",
                    activeTab === "history"
                      ? "border-primary text-text"
                      : "border-transparent text-text-muted hover:text-text",
                  ].join(" ")}
                >
                  <History className="h-4 w-4" aria-hidden="true" />
                  <span>
                    History{user ? ` (${attempts.length})` : ""}
                  </span>
                </button>
              </div>

              <div className="flex flex-col gap-5 p-6">
                {activeTab === "description" ? (
                  <>
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex flex-wrap items-center gap-2.5">
                        <span className="font-mono text-xs text-text-muted tabular-nums">
                          {question.exam ? question.exam.replace("_", " ") : ""}
                          {question.year ? ` ${question.year}` : ""} · Q
                          {question.q_no}
                        </span>
                        <DifficultyBadge difficulty={question.difficulty} />
                      </div>
                      <span className="font-mono text-xs text-text-muted tabular-nums">
                        Marks:{" "}
                        {formatMarks(question.marks, question.negative_marks)}
                      </span>
                    </div>

                    {question.topics.length > 0 ? (
                      <div className="flex flex-wrap gap-1.5">
                        {question.topics.map((topic) => (
                          <span
                            key={topic.slug}
                            className="rounded-[var(--radius-badge)] border border-border bg-bg px-2.5 py-0.5 text-xs text-text-muted"
                          >
                            {topic.name}
                          </span>
                        ))}
                      </div>
                    ) : null}

                    <MathMarkdown
                      content={question.statement_md}
                      assets={question.assets}
                    />

                    {question.assets
                      .filter(
                        (asset) =>
                          !asset.id ||
                          !question.statement_md.includes(`asset:${asset.id}`),
                      )
                      .map((asset, idx) => (
                        <figure
                          key={`${asset.position}-${idx}`}
                          className="overflow-hidden rounded-[var(--radius-control)] border border-border bg-surface-raised/30 p-3"
                        >
                          <img
                            src={asset.url}
                            alt={asset.alt_text ?? `Figure ${idx + 1}`}
                            className="mx-auto max-h-96 w-auto object-contain"
                          />
                        </figure>
                      ))}
                  </>
                ) : (
                  <HistoryPanel
                    isAuthenticated={Boolean(user)}
                    attempts={attempts}
                    loading={historyLoading}
                    onOpenSignIn={() => setSignInOpen(true)}
                  />
                )}
              </div>
            </section>

            <div className="lg:col-span-5">
              <AnswerPanel
                question={question}
                selectedOption={selectedOption}
                selectedOptions={selectedOptions}
                natValue={natValue}
                elapsedSec={elapsedSec}
                submitting={submitting}
                submitError={submitError}
                result={result}
                onSelectMcq={(label) => {
                  setSelectedOption(label);
                  setResult(null);
                }}
                onToggleMsq={handleToggleMsq}
                onChangeNat={(val) => {
                  setNatValue(val);
                  setResult(null);
                }}
                onClear={handleClear}
                onSubmit={() => void handleSubmit()}
              />
            </div>
          </div>
        )}
      </main>

      <SignInModal
        open={signInOpen}
        onClose={() => setSignInOpen(false)}
        onSuccess={handleSignedIn}
      />
    </div>
  );
}
