import { GoogleLogin } from "@react-oauth/google";
import { useEffect, useState } from "react";

interface GoogleAuthButtonProps {
  text: "signin_with" | "signup_with" | "continue_with";
  onSuccess: (credential: string) => void;
  onError: (message: string) => void;
}

const HAS_GOOGLE_CLIENT_ID = Boolean(import.meta.env.VITE_GOOGLE_CLIENT_ID);

function useIsDarkMode(): boolean {
  const [isDark, setIsDark] = useState(() =>
    typeof document !== "undefined"
      ? document.documentElement.classList.contains("dark")
      : false,
  );

  useEffect(() => {
    const root = document.documentElement;
    const sync = () => setIsDark(root.classList.contains("dark"));
    sync();

    const observer = new MutationObserver(sync);
    observer.observe(root, { attributes: true, attributeFilter: ["class"] });
    return () => observer.disconnect();
  }, []);

  return isDark;
}

export function GoogleAuthButton({
  text,
  onSuccess,
  onError,
}: GoogleAuthButtonProps) {
  const isDark = useIsDarkMode();

  if (!HAS_GOOGLE_CLIENT_ID) {
    return (
      <button
        type="button"
        onClick={() =>
          onError("Google Sign-In is not configured (set VITE_GOOGLE_CLIENT_ID).")
        }
        className="flex min-h-11 w-full cursor-pointer items-center justify-center gap-2.5 rounded-[var(--radius-control)] border border-border bg-surface px-4 text-sm font-medium text-text transition-colors hover:border-border-strong hover:bg-surface-raised/60 dark:border-border-strong dark:bg-surface-raised dark:hover:border-primary focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
      >
        <svg
          aria-hidden="true"
          className="h-4 w-4 shrink-0"
          viewBox="0 0 24 24"
        >
          <path
            fill="var(--color-google-blue)"
            d="M23.49 12.27c0-.79-.07-1.54-.19-2.27H12v4.51h6.47c-.29 1.48-1.14 2.73-2.4 3.58v3h3.86c2.26-2.09 3.56-5.17 3.56-8.82z"
          />
          <path
            fill="var(--color-google-green)"
            d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.86-3c-1.08.72-2.45 1.16-4.07 1.16-3.13 0-5.78-2.11-6.73-4.96H1.29v3.09C3.26 21.3 7.31 24 12 24z"
          />
          <path
            fill="var(--color-google-yellow)"
            d="M5.27 14.29c-.25-.72-.38-1.49-.38-2.29s.14-1.57.38-2.29V6.62H1.29C.47 8.24 0 10.06 0 12s.47 3.76 1.29 5.38l3.98-3.09z"
          />
          <path
            fill="var(--color-google-red)"
            d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.31 0 3.26 2.7 1.29 6.62l3.98 3.09c.95-2.85 3.6-4.96 6.73-4.96z"
          />
        </svg>
        <span>
          {text === "signup_with"
            ? "Sign up with Google"
            : "Continue with Google"}
        </span>
      </button>
    );
  }

  return (
    <div className="flex w-full justify-center overflow-hidden">
      <div
        className={
          isDark
            ? "inline-flex overflow-hidden rounded-[var(--radius-badge)] border border-border-strong bg-surface-raised"
            : "inline-flex overflow-hidden rounded-[var(--radius-badge)]"
        }
      >
        <GoogleLogin
          key={isDark ? "dark" : "light"}
          onSuccess={(response) => {
            if (response.credential) {
              onSuccess(response.credential);
            } else {
              onError("Google did not return a valid credential.");
            }
          }}
          onError={() => onError("Google sign-in failed. Please try again.")}
          text={text}
          theme={isDark ? "filled_black" : "outline"}
          shape="rectangular"
          size="large"
          width="380"
        />
      </div>
    </div>
  );
}

