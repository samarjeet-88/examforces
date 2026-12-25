import type {
  AttemptAnswerPayload,
  AttemptResultOut,
  BookmarkOut,
  DashboardSummaryOut,
  HistoryAttemptOut,
  PaginatedResponse,
  QuestionDetailOut,
  QuestionListItem,
} from "../types/api";
import { apiClient, apiRequest } from "./client";

export interface ListQuestionsParams {
  q?: string;
  exams?: string[];
  year?: number;
  topic?: string;
  difficulty?: string;
  status?: string;
  limit: number;
  offset: number;
}

export async function fetchQuestionsList(
  params: ListQuestionsParams,
): Promise<PaginatedResponse<QuestionListItem>> {
  const query = new URLSearchParams();
  query.set("limit", String(params.limit));
  query.set("offset", String(params.offset));
  if (params.q && params.q.trim()) {
    query.set("q", params.q.trim());
  }
  if (params.exams && params.exams.length > 0) {
    for (const exam of params.exams) {
      query.append("exam", exam);
    }
  }
  if (params.year) {
    query.set("year", String(params.year));
  }
  if (params.topic) {
    query.set("topic", params.topic);
  }
  if (params.difficulty) {
    query.set("difficulty", params.difficulty);
  }
  if (params.status && params.status !== "all") {
    query.set("status", params.status);
  }

  const response = await apiClient.get<PaginatedResponse<QuestionListItem>>(
    "/questions",
    { params: query },
  );
  return response.data;
}

export function fetchDashboardSummary(exams?: string[]) {
  const query = new URLSearchParams();
  if (exams && exams.length > 0) {
    for (const exam of exams) {
      query.append("exam", exam);
    }
  }
  return apiRequest<DashboardSummaryOut>("/dashboard/summary", {
    method: "GET",
    params: query.size > 0 ? query : undefined,
  });
}

export function fetchQuestionDetail(questionId: string) {
  return apiRequest<QuestionDetailOut>(`/questions/${questionId}`, {
    method: "GET",
  });
}

export function submitQuestionAttempt(
  questionId: string,
  answer: AttemptAnswerPayload,
  timeTakenSec: number,
) {
  return apiRequest<AttemptResultOut>(`/questions/${questionId}/attempts`, {
    method: "POST",
    data: { answer, time_taken_sec: timeTakenSec },
  });
}

export function fetchQuestionHistory(questionId: string) {
  return apiRequest<HistoryAttemptOut[]>(`/history/${questionId}`, {
    method: "GET",
  });
}

export function addBookmark(questionId: string) {
  return apiRequest<BookmarkOut>(`/bookmarks/${questionId}`, {
    method: "POST",
  });
}

export function removeBookmark(questionId: string) {
  return apiRequest<BookmarkOut>(`/bookmarks/${questionId}`, {
    method: "DELETE",
  });
}
