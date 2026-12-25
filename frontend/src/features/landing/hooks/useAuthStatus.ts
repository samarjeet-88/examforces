import { useEffect, useState } from "react";

import { fetchCurrentUser } from "../../../api/auth";

export function useAuthStatus() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    let active = true;

    async function checkSession() {
      try {
        await fetchCurrentUser();
        if (active) {
          setIsAuthenticated(true);
        }
      } catch {
        if (active) {
          setIsAuthenticated(false);
        }
      }
    }

    void checkSession();
    return () => {
      active = false;
    };
  }, []);

  return { isAuthenticated };
}

