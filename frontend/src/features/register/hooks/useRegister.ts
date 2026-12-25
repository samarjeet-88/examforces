import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import {
  fetchSupportedExams,
  loginWithGoogle,
  registerUser,
} from "../../../api/auth";
import { ApiClientError } from "../../../api/client";
import type { ExamOut, GooglePrefill } from "../../../types/api";
import type { RegisterFormValues } from "../types";

function isGooglePrefill(value: unknown): value is GooglePrefill {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const obj = value as Record<string, unknown>;
  return typeof obj.email === "string";
}

export function useRegister() {
  const navigate = useNavigate();
  const [exams, setExams] = useState<ExamOut[]>([]);
  const [examsLoading, setExamsLoading] = useState(true);
  const [examsError, setExamsError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function loadExams() {
      try {
        const res = await fetchSupportedExams();
        if (active) {
          setExams(res.data ?? []);
        }
      } catch (err) {
        if (active) {
          setExamsError(
            err instanceof ApiClientError
              ? err.message
              : "Failed to load supported exams.",
          );
        }
      } finally {
        if (active) {
          setExamsLoading(false);
        }
      }
    }
    void loadExams();
    return () => {
      active = false;
    };
  }, []);

  async function submitRegister(values: RegisterFormValues) {
    setError(null);
    if (values.password !== values.confirm_password) {
      setError("Password and confirm password do not match.");
      return;
    }
    if (values.preferred_exams.length === 0) {
      setError("Select at least one preferred exam.");
      return;
    }

    setIsLoading(true);
    try {
      await registerUser({
        first_name: values.first_name.trim(),
        middle_name: values.middle_name.trim() || null,
        last_name: values.last_name.trim(),
        email: values.email.trim(),
        country: values.country,
        preferred_exams: values.preferred_exams,
        password: values.password,
        confirm_password: values.confirm_password,
      });
      navigate("/dashboard", { replace: true });
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.message);
      } else {
        setError("Unable to create account. Please try again.");
      }
    } finally {
      setIsLoading(false);
    }
  }

  async function submitGoogle(idToken: string): Promise<GooglePrefill | null> {
    setError(null);
    setIsLoading(true);
    try {
      await loginWithGoogle(idToken);
      navigate("/dashboard", { replace: true });
      return null;
    } catch (err) {
      if (
        err instanceof ApiClientError &&
        err.status === 401 &&
        err.code === "user_not_registered" &&
        isGooglePrefill(err.details)
      ) {
        return err.details;
      }
      if (err instanceof ApiClientError) {
        setError(err.message);
      } else {
        setError("Google sign-up failed. Please try again.");
      }
      return null;
    } finally {
      setIsLoading(false);
    }
  }

  return {
    exams,
    examsLoading,
    examsError,
    isLoading,
    error,
    setError,
    submitRegister,
    submitGoogle,
  };
}

