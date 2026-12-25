import type { ExamNotifyOut, ExamOut, UserOut } from "../types/api";
import { apiRequest } from "./client";

export interface RegisterPayload {
  first_name: string;
  middle_name?: string | null;
  last_name: string;
  country: string;
  preferred_exams: string[];
  email: string;
  password: string;
  confirm_password: string;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export function fetchSupportedExams() {
  return apiRequest<ExamOut[]>("/auth/exams", { method: "GET" });
}

export function notifyExamWaitlist(examCode: string, email: string) {
  return apiRequest<ExamNotifyOut>("/auth/exams/notify", {
    method: "POST",
    data: { exam_code: examCode, email },
  });
}

export function registerUser(payload: RegisterPayload) {
  return apiRequest<UserOut>("/auth/register", {
    method: "POST",
    data: payload,
  });
}

export function loginUser(payload: LoginPayload) {
  return apiRequest<UserOut>("/auth/login", {
    method: "POST",
    data: payload,
  });
}

export function loginWithGoogle(idToken: string) {
  return apiRequest<UserOut>("/auth/google", {
    method: "POST",
    data: { id_token: idToken },
  });
}

export function refreshSession() {
  return apiRequest<UserOut>("/auth/refresh", { method: "POST" });
}

export function logoutUser() {
  return apiRequest<null>("/auth/logout", { method: "POST" });
}

export function fetchCurrentUser() {
  return apiRequest<UserOut>("/auth/me", { method: "GET" });
}

