import { X } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";

import {
  fetchCalendar,
  fetchCountStats,
  fetchDashboardBookmarks,
  fetchDashboardProgress,
  fetchRecentAttempts,
  fetchRetryList,
  fetchTopicStrength,
} from "../../api/dashboard";
import { fetchProfile } from "../../api/profile";
import logoIcon from "../../assets/logo-icon.svg";
import { ProfileMenu } from "../../components/ui/ProfileMenu";
import { StreakBadge } from "../../components/ui/StreakBadge";
import { ThemeToggle } from "../../components/ui/ThemeToggle";
import type {
  BookmarkListItem,
  CalendarOut,
  CountStatsOut,
  DashboardProgressOut,
  RecentAttemptItem,
  RetryQuestionItem,
  TopicStrengthItem,
} from "../../types/api";
import { BookmarksCard } from "./components/BookmarksCard";
import { ExamSwitcher } from "./components/ExamSwitcher";
import { NextActionCard } from "./components/NextActionCard";
import { PracticeHeatmapCard } from "./components/PracticeHeatmapCard";
import { ProgressCard } from "./components/ProgressCard";
import { RecentAttemptsCard } from "./components/RecentAttemptsCard";
import { RetryListCard } from "./components/RetryListCard";
import { StatCardsRow } from "./components/StatCardsRow";
import { TopicStrengthCard } from "./components/TopicStrengthCard";
import { useDashboardUser } from "./hooks/useDashboardUser";

function normalizeExam(raw: string | null): string {
  if (!raw) {
    return "";
  }
  return raw.trim().toUpperCase().replace(/-/g, "_");
}

export function DashboardPage() {
  const { user, isLoading: userLoading } = useDashboardUser();
  const [searchParams, setSearchParams] = useSearchParams();
  const [avatarUrl, setAvatarUrl] = useState<string | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  const [stats, setStats] = useState<CountStatsOut | null>(null);
  const [globalStreak, setGlobalStreak] = useState(0);
  const [globalLongestStreak, setGlobalLongestStreak] = useState(0);
  const [topics, setTopics] = useState<TopicStrengthItem[]>([]);
  const [retryItems, setRetryItems] = useState<RetryQuestionItem[]>([]);
  const [retryTotal, setRetryTotal] = useState(0);
  const [retryOffset, setRetryOffset] = useState(0);
  const [retryLoading, setRetryLoading] = useState(false);
  const [progress, setProgress] = useState<DashboardProgressOut | null>(null);
  const [calendar, setCalendar] = useState<CalendarOut | null>(null);
  const [calendarExamOnly, setCalendarExamOnly] = useState(false);
  const [recentAttempts, setRecentAttempts] = useState<RecentAttemptItem[]>([]);
  const [bookmarks, setBookmarks] = useState<BookmarkListItem[]>([]);
  const [bookmarksTotal, setBookmarksTotal] = useState(0);
  const [dataLoading, setDataLoading] = useState(true);

  const userExams = useMemo(
    () => user?.preferred_exams ?? [],
    [user?.preferred_exams],
  );
  const rawExam = normalizeExam(searchParams.get("exam"));
  const primaryExam = userExams[0] ?? "";
  const activeExam =
    userExams.length > 0
      ? userExams.includes(rawExam)
        ? rawExam
        : primaryExam
      : "";

  useEffect(() => {
    if (!user) {
      return;
    }
    let active = true;
    void fetchProfile()
      .then((res) => {
        if (active) {
          setAvatarUrl(res.data?.avatar_url ?? null);
          setGlobalStreak(res.data?.current_streak ?? 0);
        }
      })
      .catch(() => {
        if (active) {
          setAvatarUrl(null);
        }
      });
    return () => {
      active = false;
    };
  }, [user]);

  useEffect(() => {
    if (!user || userExams.length === 0) {
      return;
    }
    if (!rawExam) {
      const next = new URLSearchParams(searchParams);
      next.set("exam", primaryExam);
      setSearchParams(next, { replace: true });
      return;
    }
    if (!userExams.includes(rawExam)) {
      setToast(
        `That exam isn't on your list. Showing ${primaryExam.replace(/_/g, " ")}.`,
      );
      const next = new URLSearchParams(searchParams);
      next.set("exam", primaryExam);
      setSearchParams(next, { replace: true });
    }
  }, [primaryExam, rawExam, searchParams, setSearchParams, user, userExams]);

  useEffect(() => {
    if (!user || !activeExam) {
      return;
    }
    let active = true;
    setDataLoading(true);

    async function loadPerExam() {
      const [statsRes, topicsRes, progressRes, recentRes, bmRes] =
        await Promise.allSettled([
          fetchCountStats(activeExam),
          fetchTopicStrength(activeExam, 20, 0),
          fetchDashboardProgress(activeExam),
          fetchRecentAttempts(activeExam, 6, 0),
          fetchDashboardBookmarks(activeExam, 5, 0),
        ]);
      if (!active) {
        return;
      }
      if (statsRes.status === "fulfilled" && statsRes.value.data) {
        setStats(statsRes.value.data);
        setGlobalStreak(statsRes.value.data.current_streak);
        setGlobalLongestStreak(statsRes.value.data.longest_streak);
      }
      if (topicsRes.status === "fulfilled") {
        setTopics(topicsRes.value.items);
      }
      if (progressRes.status === "fulfilled" && progressRes.value.data) {
        setProgress(progressRes.value.data);
      }
      if (recentRes.status === "fulfilled") {
        setRecentAttempts(recentRes.value.items);
      }
      if (bmRes.status === "fulfilled") {
        setBookmarks(bmRes.value.items);
        setBookmarksTotal(bmRes.value.meta.total);
      }
      setDataLoading(false);
    }

    setRetryOffset(0);
    void loadPerExam();
    return () => {
      active = false;
    };
  }, [activeExam, user]);

  useEffect(() => {
    if (!user || !activeExam) {
      return;
    }
    let active = true;
    setRetryLoading(true);
    void fetchRetryList(activeExam, 5, retryOffset)
      .then((res) => {
        if (active) {
          setRetryItems(res.items);
          setRetryTotal(res.meta.total);
        }
      })
      .catch(() => {
        if (active) {
          setRetryItems([]);
          setRetryTotal(0);
        }
      })
      .finally(() => {
        if (active) {
          setRetryLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, [activeExam, retryOffset, user]);

  useEffect(() => {
    if (!user) {
      return;
    }
    let active = true;
    const calExam = calendarExamOnly && activeExam ? activeExam : undefined;
    void fetchCalendar(365, calExam)
      .then((res) => {
        if (active && res.data) {
          setCalendar(res.data);
        }
      })
      .catch(() => {
        if (active) {
          setCalendar(null);
        }
      });
    return () => {
      active = false;
    };
  }, [activeExam, calendarExamOnly, user]);

  function handleSelectExam(code: string) {
    const next = new URLSearchParams(searchParams);
    next.set("exam", code);
    setSearchParams(next);
  }

  const weakestTopic = topics.find((t) => t.has_enough_attempts) ?? null;

  return (
    <div className="min-h-screen w-full bg-bg text-text">
      <header className="sticky top-0 z-30 w-full border-b border-border bg-bg">
        <div className="mx-auto flex min-h-14 max-w-[1280px] items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-4 sm:gap-6">
            <Link
              to="/questions"
              className="inline-flex min-h-11 items-center gap-2.5 text-text focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
            >
              <img
                src={logoIcon}
                alt="Examforces"
                className="h-7 w-7 rounded-[var(--radius-control)]"
              />
              <span className="text-sm font-semibold tracking-tight sm:text-base">
                Examforces
              </span>
            </Link>

            <nav aria-label="Main navigation" className="flex items-center gap-1">
              <Link
                to="/dashboard"
                aria-current="page"
                className="inline-flex min-h-10 items-center rounded-[var(--radius-control)] border border-primary bg-primary-subtle px-3 text-sm font-semibold text-primary-text"
              >
                Dashboard
              </Link>
              <Link
                to={activeExam ? `/questions?exam=${activeExam}` : "/questions"}
                className="inline-flex min-h-10 items-center rounded-[var(--radius-control)] px-3 text-sm font-medium text-text-muted transition-colors hover:bg-primary-subtle hover:text-primary-text"
              >
                Problems
              </Link>
            </nav>
          </div>

          <div className="flex items-center gap-2">
            <ThemeToggle />
            {user ? (
              <>
                <StreakBadge streak={globalStreak} />
                <ProfileMenu fullName={user.full_name} avatarUrl={avatarUrl} />
              </>
            ) : null}
          </div>
        </div>
      </header>

      <main className="mx-auto flex max-w-[1280px] flex-col gap-4 px-4 py-6 sm:px-6 lg:gap-6 lg:px-8 lg:py-8">
        {toast ? (
          <div
            role="status"
            className="flex items-center justify-between gap-3 rounded-[var(--radius-control)] border border-border-strong bg-surface px-4 py-3 text-sm text-text"
          >
            <span>{toast}</span>
            <button
              type="button"
              aria-label="Dismiss notification"
              onClick={() => setToast(null)}
              className="cursor-pointer text-text-muted hover:text-text"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        ) : null}

        {userLoading ? (
          <div className="h-96 rounded-[var(--radius-card)] border border-border bg-surface motion-safe:animate-pulse" />
        ) : user && userExams.length === 0 ? (
          <div className="mx-auto flex max-w-lg flex-col items-center gap-4 rounded-[var(--radius-card)] border border-border bg-surface p-8 text-center">
            <h1 className="text-xl font-semibold text-text">
              Choose your exam
            </h1>
            <p className="text-sm text-text-muted">
              Select at least one exam in your profile to start tracking
              progress and personalized stats.
            </p>
            <Link
              to="/profile"
              className="inline-flex min-h-11 items-center rounded-[var(--radius-control)] bg-primary px-5 text-sm font-medium text-on-primary hover:opacity-90"
            >
              Continue
            </Link>
          </div>
        ) : (
          <>
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div className="flex flex-col gap-1">
                <h1 className="text-2xl font-semibold tracking-tight text-text">
                  Welcome back{user ? `, ${user.full_name.split(" ")[0]}` : ""}
                </h1>
                <p className="text-sm text-text-muted">
                  Your progress, weak spots, and practice consistency at a
                  glance.
                </p>
              </div>
              {activeExam ? (
                <ExamSwitcher
                  exams={userExams}
                  activeExam={activeExam}
                  onSelect={handleSelectExam}
                />
              ) : null}
            </div>

            <NextActionCard
              exam={activeExam}
              stats={stats}
              weakestTopic={weakestTopic}
              loading={dataLoading}
            />

            <StatCardsRow
              stats={stats}
              globalStreak={globalStreak}
              globalLongestStreak={globalLongestStreak}
              loading={dataLoading}
            />

            <PracticeHeatmapCard
              calendar={calendar}
              examOnly={calendarExamOnly}
              onToggleExamOnly={setCalendarExamOnly}
            />

            <div className="grid grid-cols-1 gap-4 lg:grid-cols-12 lg:gap-6">
              <div className="order-2 lg:order-1 lg:col-span-7">
                <TopicStrengthCard
                  exam={activeExam}
                  topics={topics}
                  loading={dataLoading}
                />
              </div>

              <div className="order-1 flex flex-col gap-4 lg:order-2 lg:col-span-5 lg:gap-6">
                <RetryListCard
                  exam={activeExam}
                  items={retryItems}
                  total={retryTotal}
                  offset={retryOffset}
                  limit={5}
                  loading={dataLoading || retryLoading}
                  onPageChange={setRetryOffset}
                />
                <ProgressCard
                  exam={activeExam}
                  progress={progress}
                  loading={dataLoading}
                />
              </div>
            </div>

            <div className="grid grid-cols-1 gap-4 lg:grid-cols-12 lg:gap-6">
              <div className="lg:col-span-7">
                <RecentAttemptsCard
                  exam={activeExam}
                  items={recentAttempts}
                  loading={dataLoading}
                />
              </div>
              <div className="lg:col-span-5">
                <BookmarksCard
                  exam={activeExam}
                  items={bookmarks}
                  total={bookmarksTotal}
                  loading={dataLoading}
                />
              </div>
            </div>
          </>
        )}
      </main>
    </div>
  );
}
