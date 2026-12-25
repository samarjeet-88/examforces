import type { ProfileOut } from "../types/api";
import { apiRequest } from "./client";

export interface UpdateProfilePayload {
  first_name: string;
  middle_name?: string | null;
  last_name: string;
  country: string;
  preferred_exams: string[];
}

export function fetchProfile() {
  return apiRequest<ProfileOut>("/profile", { method: "GET" });
}

export function updateProfile(payload: UpdateProfilePayload) {
  return apiRequest<ProfileOut>("/profile", {
    method: "PATCH",
    data: payload,
  });
}

export function uploadAvatar(file: File) {
  const formData = new FormData();
  formData.append("file", file);
  return apiRequest<ProfileOut>("/profile/avatar", {
    method: "POST",
    data: formData,
    headers: { "Content-Type": "multipart/form-data" },
  });
}

export function deleteAvatar() {
  return apiRequest<ProfileOut>("/profile/avatar", {
    method: "DELETE",
  });
}

