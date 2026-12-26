import { useEffect, useMemo, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";

import { fetchCurrentUser, fetchSupportedExams } from "../../../api/auth";
import { fetchProfile } from "../../../api/profile";
import {
  fetchDashboardSummary,
  fetchQuestionsList,
} from "../../../api/questions";
import type {
  DashboardSummaryOut,
  ExamOut,
  QuestionListItem,
  UserOut,
} from "../../../types/api";

export const PAGE_SIZE = 20;

export const AVAILABLE_YEARS = [2026, 2025, 2024];

function normalizeExamParam(raw: string | null): string {
  if (!raw) {
    return "";
  }
  return raw.trim().toUpperCase().replace("-", "_");
}

export function useProblemsPage() {
  const [searchParams, setSearchParams] = useSearchParams();

  const urlQuery = searchParams.get("q") ?? "";
  const urlExamsKey = searchParams
    .getAll("exam")
    .map((e) => normalizeExamParam(e))
    .filter(Boolean)
    .join(",");
  const urlExams = useMemo(
    () => (urlExamsKey ? urlExamsKey.split(",") : []),
    [urlExamsKey],
  );
  const urlExam = urlExams.length === 1 ? urlExams[0]! : "";
  const urlYearRaw = searchParams.get("year");
  const urlYear = urlYearRaw ? Number(urlYearRaw) : undefined;
  const urlTopic = (searchParams.get("topic") ?? "").trim().toLowerCase();
  const urlDifficulty = (searchParams.get("difficulty") ?? "")
    .trim()
    .toLowerCase();
  const urlStatus = (searchParams.get("status") ?? "").trim().toLowerCase();
  const urlPageRaw = Number(searchParams.get("page") ?? "1");
  const page = Number.isFinite(urlPageRaw) && urlPageRaw >= 1 ? urlPageRaw : 1;

  const defaultExamAppliedRef = useRef(false);
  const [searchInput, setSearchInput] = useState(urlQuery);
  const [user, setUser] = useState<UserOut | null>(null);
  const [avatarUrl, setAvatarUrl] = useState<string | null>(null);
  const [currentStreak, setCurrentStreak] = useState(0);
  const [authChecked, setAuthChecked] = useState(false);
  const [exams, setExams] = useState<ExamOut[]>([]);
  const [summary, setSummary] = useState<DashboardSummaryOut | null>(null);
  const [items, setItems] = useState<QuestionListItem[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setSearchInput(urlQuery);
  }, [urlQuery]);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      if (searchInput.trim() === urlQuery.trim()) {
        return;
      }
      const next = new URLSearchParams(searchParams);
      if (searchInput.trim()) {
        next.set("q", searchInput.trim());
      } else {
        next.delete("q");
      }
      next.delete("page");
      setSearchParams(next, { replace: true });
    }, 300);

    return () => {
      window.clearTimeout(timer);
    };
  }, [searchInput, searchParams, setSearchParams, urlQuery]);

  useEffect(() => {
    let active = true;

    async function loadMeta() {
      const [meResult, examsResult] = await Promise.allSettled([
        fetchCurrentUser(),
        fetchSupportedExams(),
      ]);
      if (!active) {
        return;
      }
      if (meResult.status === "fulfilled" && meResult.value.data) {
        setUser(meResult.value.data);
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
      } else {
        setUser(null);
        setAvatarUrl(null);
        setCurrentStreak(0);
      }
      if (examsResult.status === "fulfilled" && examsResult.value.data) {
        setExams(examsResult.value.data);
      }
      setAuthChecked(true);
    }

    void loadMeta();
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!authChecked || !user || defaultExamAppliedRef.current) {
      return;
    }
    defaultExamAppliedRef.current = true;
    if (
      searchParams.getAll("exam").length === 0 &&
      user.preferred_exams.length > 0
    ) {
      const next = new URLSearchParams(searchParams);
      for (const code of user.preferred_exams) {
        next.append("exam", code);
      }
      setSearchParams(next, { replace: true });
    }
  }, [authChecked, searchParams, setSearchParams, user]);

  useEffect(() => {
    if (!authChecked || !user) {
      setSummary(null);
      return;
    }
    let active = true;

    async function loadSummary() {
      try {
        const res = await fetchDashboardSummary(
          urlExams.length > 0 ? urlExams : undefined,
        );
        if (active && res.data) {
          setSummary(res.data);
        }
      } catch {
        if (active) {
          setSummary(null);
        }
      }
    }

    void loadSummary();
    return () => {
      active = false;
    };
  }, [authChecked, urlExams, user]);

  useEffect(() => {
    if (!authChecked) {
      return;
    }
    let active = true;

    async function loadQuestions() {
      setLoading(true);
      setError(null);
      try {
        const offset = (page - 1) * PAGE_SIZE;
        const res = await fetchQuestionsList({
          q: urlQuery || undefined,
          exams: urlExams.length > 0 ? urlExams : undefined,
          year: Number.isFinite(urlYear) ? urlYear : undefined,
          topic: urlTopic || undefined,
          difficulty: urlDifficulty || undefined,
          status:
            urlStatus && urlStatus !== "all" ? urlStatus : undefined,
          limit: PAGE_SIZE,
          offset,
        });
        if (!active) {
          return;
        }
        setItems(res.items);
        setTotal(res.meta.total);
      } catch {
        if (active) {
          setError("Could not load questions right now. Please try again.");
          setItems([]);
          setTotal(0);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    void loadQuestions();
    return () => {
      active = false;
    };
  }, [
    authChecked,
    page,
    urlDifficulty,
    urlExams,
    urlQuery,
    urlStatus,
    urlTopic,
    urlYear,
  ]);

  function removeExam(code: string) {
    const next = new URLSearchParams(searchParams);
    const remaining = urlExams.filter((item) => item !== code);
    next.delete("exam");
    for (const item of remaining) {
      next.append("exam", item);
    }
    next.delete("page");
    setSearchParams(next);
  }

  function updateParam(key: string, value: string | undefined) {
    const next = new URLSearchParams(searchParams);
    if (value && value.trim()) {
      next.set(key, value.trim());
    } else {
      next.delete(key);
    }
    if (key !== "page") {
      next.delete("page");
    }
    setSearchParams(next);
  }

  function applyFilters(nextValues: {
    exam?: string;
    year?: string;
    topic?: string;
    difficulty?: string;
    status?: string;
  }) {
    const next = new URLSearchParams(searchParams);
    const entries: Array<[string, string | undefined]> = [
      ["exam", nextValues.exam],
      ["year", nextValues.year],
      ["topic", nextValues.topic],
      ["difficulty", nextValues.difficulty],
      ["status", nextValues.status],
    ];
    for (const [key, val] of entries) {
      if (val && val.trim()) {
        next.set(key, val.trim());
      } else {
        next.delete(key);
      }
    }
    next.delete("page");
    setSearchParams(next);
  }

  function clearAllFilters() {
    setSearchInput("");
    setSearchParams({});
  }

  const activeExamObj = useMemo<ExamOut | null>(() => {
    if (exams.length === 0) {
      return null;
    }
    const targetCodes =
      urlExams.length > 0
        ? urlExams
        : user?.preferred_exams?.length
          ? user.preferred_exams
          : exams.map((e) => e.code);
    const selected = exams.filter((e) => targetCodes.includes(e.code));
    if (selected.length === 0) {
      return exams[0] ?? null;
    }
    if (selected.length === 1) {
      return selected[0]!;
    }
    const topicMap = new Map<
      string,
      { slug: string; name: string; question_count: number }
    >();
    let totalCount = 0;
    for (const exam of selected) {
      totalCount += exam.question_count ?? 0;
      for (const topic of exam.topics ?? []) {
        const existing = topicMap.get(topic.slug);
        if (existing) {
          existing.question_count += topic.question_count;
        } else {
          topicMap.set(topic.slug, {
            slug: topic.slug,
            name: topic.name,
            question_count: topic.question_count,
          });
        }
      }
    }
    return {
      id: "ALL",
      code: "ALL",
      name: "All selected exams",
      question_count: totalCount,
      topics: Array.from(topicMap.values()).sort(
        (a, b) => b.question_count - a.question_count,
      ),
    };
  }, [exams, urlExams, user]);

  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

  return {
    user,
    avatarUrl,
    currentStreak,
    authChecked,
    exams,
    activeExamObj,
    summary,
    items,
    total,
    totalPages,
    page,
    loading,
    error,
    searchInput,
    setSearchInput,
    filters: {
      q: urlQuery,
      exam: urlExam,
      exams: urlExams,
      year: urlYear && Number.isFinite(urlYear) ? String(urlYear) : "",
      topic: urlTopic,
      difficulty: urlDifficulty,
      status: urlStatus,
    },
    updateParam,
    removeExam,
    applyFilters,
    clearAllFilters,
  };
}

