import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { loginUser, loginWithGoogle } from "../../../api/auth";
import { ApiClientError } from "../../../api/client";
import type { GooglePrefill } from "../../../types/api";
import type { LoginFormValues } from "../types";

function isGooglePrefill(value: unknown): value is GooglePrefill {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const obj = value as Record<string, unknown>;
  return typeof obj.email === "string";
}

export function useLogin() {
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submitLogin(values: LoginFormValues) {
    setError(null);
    setIsLoading(true);
    try {
      await loginUser({
        email: values.email.trim(),
        password: values.password,
      });
      navigate("/questions", { replace: true });
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.message);
      } else {
        setError("Unable to sign in. Please try again.");
      }
    } finally {
      setIsLoading(false);
    }
  }

  async function submitGoogle(idToken: string) {
    setError(null);
    setIsLoading(true);
    try {
      await loginWithGoogle(idToken);
      navigate("/questions", { replace: true });
    } catch (err) {
      if (
        err instanceof ApiClientError &&
        err.status === 401 &&
        err.code === "user_not_registered" &&
        isGooglePrefill(err.details)
      ) {
        navigate("/register", { state: { googlePrefill: err.details } });
        return;
      }
      if (err instanceof ApiClientError) {
        setError(err.message);
      } else {
        setError("Google sign-in failed. Please try again.");
      }
    } finally {
      setIsLoading(false);
    }
  }

  return {
    isLoading,
    error,
    setError,
    submitLogin,
    submitGoogle,
  };
}

