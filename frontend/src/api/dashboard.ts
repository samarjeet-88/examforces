import type {
  BookmarkListItem,
  CalendarOut,
  CountStatsOut,
  DashboardProgressOut,
  PaginatedResponse,
  RecentAttemptItem,
  RetryQuestionItem,
  TopicStrengthItem,
} from "../types/api";
import { apiClient, apiRequest } from "./client";

export function fetchCountStats(exam: string) {
  return apiRequest<CountStatsOut>("/dashboard/count-stats", {
    method: "GET",
    params: { exam },
  });
}

export async function fetchTopicStrength(exam: string, limit = 20, offset = 0) {
  const res = await apiClient.get<PaginatedResponse<TopicStrengthItem>>(
    "/dashboard/topic-strength",
    { params: { exam, limit, offset } },
  );
  return res.data;
}

export async function fetchRetryList(exam: string, limit = 5, offset = 0) {
  const res = await apiClient.get<PaginatedResponse<RetryQuestionItem>>(
    "/dashboard/retry-list",
    { params: { exam, limit, offset } },
  );
  return res.data;
}

export function fetchDashboardProgress(exam: string) {
  return apiRequest<DashboardProgressOut>("/dashboard/progress", {
    method: "GET",
    params: { exam },
  });
}

export function fetchCalendar(days = 365, exam?: string) {
  return apiRequest<CalendarOut>("/dashboard/calendar", {
    method: "GET",
    params: exam ? { days, exam } : { days },
  });
}

export async function fetchRecentAttempts(exam: string, limit = 6, offset = 0) {
  const res = await apiClient.get<PaginatedResponse<RecentAttemptItem>>(
    "/dashboard/recent-attempts",
    { params: { exam, limit, offset } },
  );
  return res.data;
}

export async function fetchDashboardBookmarks(
  exam: string,
  limit = 5,
  offset = 0,
) {
  const res = await apiClient.get<PaginatedResponse<BookmarkListItem>>(
    "/dashboard/bookmarks",
    { params: { exam, limit, offset } },
  );
  return res.data;
}

