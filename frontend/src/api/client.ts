import axios, { AxiosError, type AxiosRequestConfig } from "axios";

import type { BaseResponse, ErrorResponse } from "../types/api";

const API_BASE_URL = (
  import.meta.env.VITE_API_URL ?? "http://localhost:8000"
).replace(/\/$/, "");

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});

const AUTH_SKIP_REFRESH_PATHS = [
  "/auth/login",
  "/auth/register",
  "/auth/google",
  "/auth/refresh",
  "/auth/logout",
];

let refreshInFlight: Promise<void> | null = null;

interface RetryableConfig extends AxiosRequestConfig {
  _retry?: boolean;
}

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const status = error.response?.status;
    const originalConfig = error.config as RetryableConfig | undefined;
    const url = originalConfig?.url ?? "";
    const shouldSkip = AUTH_SKIP_REFRESH_PATHS.some((path) =>
      url.includes(path),
    );

    if (
      status !== 401 ||
      !originalConfig ||
      originalConfig._retry ||
      shouldSkip
    ) {
      return Promise.reject(error);
    }

    originalConfig._retry = true;

    try {
      if (!refreshInFlight) {
        refreshInFlight = apiClient
          .post("/auth/refresh")
          .then(() => undefined)
          .finally(() => {
            refreshInFlight = null;
          });
      }
      await refreshInFlight;
      return apiClient.request(originalConfig);
    } catch {
      return Promise.reject(error);
    }
  },
);

export class ApiClientError extends Error {
  readonly status: number;
  readonly code: string;
  readonly requestId: string | null;
  readonly details: unknown;

  constructor(
    message: string,
    status: number,
    code = "request_failed",
    requestId: string | null = null,
    details?: unknown,
  ) {
    super(message);
    this.name = "ApiClientError";
    this.status = status;
    this.code = code;
    this.requestId = requestId;
    this.details = details;
  }
}

export async function apiRequest<T>(
  path: string,
  config: AxiosRequestConfig = {},
): Promise<BaseResponse<T>> {
  try {
    const response = await apiClient.request<BaseResponse<T>>({
      url: path.startsWith("/") ? path : `/${path}`,
      ...config,
    });
    const body = response.data;
    if (!body.success) {
      throw new ApiClientError(body.message, response.status);
    }
    return body;
  } catch (err) {
    if (err instanceof ApiClientError) {
      throw err;
    }
    if (err instanceof AxiosError) {
      const status = err.response?.status ?? 0;
      const body = err.response?.data as
        | ErrorResponse
        | BaseResponse<unknown>
        | undefined;
      if (body && "error" in body) {
        throw new ApiClientError(
          body.error.message,
          status,
          body.error.code,
          body.request_id,
          body.error.details,
        );
      }
      if (body && "message" in body) {
        throw new ApiClientError(body.message, status);
      }
      throw new ApiClientError(
        err.message || "Network request failed.",
        status,
      );
    }
    throw new ApiClientError("Unexpected request error.", 0);
  }
}
