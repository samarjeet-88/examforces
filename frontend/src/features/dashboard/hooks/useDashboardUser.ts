import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import {
  fetchCurrentUser,
  logoutUser,
  refreshSession,
} from "../../../api/auth";
import { ApiClientError } from "../../../api/client";
import type { UserOut } from "../../../types/api";

export function useDashboardUser() {
  const navigate = useNavigate();
  const [user, setUser] = useState<UserOut | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function loadUser() {
      try {
        const res = await fetchCurrentUser();
        if (active) {
          setUser(res.data);
        }
      } catch (err) {
        if (err instanceof ApiClientError && err.status === 401) {
          try {
            const refreshed = await refreshSession();
            if (active) {
              setUser(refreshed.data);
            }
            return;
          } catch {
            if (active) {
              navigate("/login", { replace: true });
            }
            return;
          }
        }
        if (active) {
          setError(
            err instanceof ApiClientError
              ? err.message
              : "Failed to load profile.",
          );
        }
      } finally {
        if (active) {
          setIsLoading(false);
        }
      }
    }
    void loadUser();
    return () => {
      active = false;
    };
  }, [navigate]);

  async function signOut() {
    try {
      await logoutUser();
    } finally {
      navigate("/login", { replace: true });
    }
  }

  return { user, isLoading, error, signOut };
}

