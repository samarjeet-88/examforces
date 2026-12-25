import { X } from "lucide-react";
import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import { loginUser, loginWithGoogle } from "../../../api/auth";
import { ApiClientError } from "../../../api/client";
import { Button } from "../../../components/ui/Button";
import { GoogleAuthButton } from "../../../components/ui/GoogleAuthButton";
import { Input } from "../../../components/ui/Input";
import type { UserOut } from "../../../types/api";

interface SignInModalProps {
  open: boolean;
  onClose: () => void;
  onSuccess: (user: UserOut) => void;
}

export function SignInModal({ open, onClose, onSuccess }: SignInModalProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!open) {
    return null;
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await loginUser({ email: email.trim(), password });
      if (res.data) {
        onSuccess(res.data);
      }
    } catch (err) {
      setError(
        err instanceof ApiClientError
          ? err.message
          : "Unable to sign in. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleGoogle(idToken: string) {
    setError(null);
    setLoading(true);
    try {
      const res = await loginWithGoogle(idToken);
      if (res.data) {
        onSuccess(res.data);
      }
    } catch (err) {
      setError(
        err instanceof ApiClientError
          ? err.message
          : "Google sign-in failed. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="signin-modal-title"
      className="fixed inset-0 z-50 flex items-center justify-center bg-panel-dark/70 p-4"
      onClick={(e) => {
        if (e.target === e.currentTarget) {
          onClose();
        }
      }}
    >
      <div className="flex w-full max-w-md flex-col gap-4 rounded-[var(--radius-card)] border border-border-strong bg-surface p-6">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2
              id="signin-modal-title"
              className="text-lg font-semibold text-text"
            >
              Sign in to continue
            </h2>
            <p className="mt-1 text-sm text-text-muted">
              Your selected answer is kept while you sign in.
            </p>
          </div>
          <button
            type="button"
            aria-label="Close sign in dialog"
            onClick={onClose}
            className="inline-flex h-9 w-9 cursor-pointer items-center justify-center rounded-[var(--radius-control)] border border-border text-text-muted hover:border-border-strong hover:text-text"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <GoogleAuthButton
          text="continue_with"
          onSuccess={(token) => void handleGoogle(token)}
          onError={(msg) => setError(msg)}
        />

        <div className="flex items-center gap-3">
          <div className="h-px flex-1 bg-border" />
          <span className="text-xs text-text-muted">or sign in with email</span>
          <div className="h-px flex-1 bg-border" />
        </div>

        {error ? (
          <div
            role="alert"
            className="rounded-[var(--radius-control)] border border-danger bg-danger-subtle px-3 py-2 text-xs text-danger-text"
          >
            {error}
          </div>
        ) : null}

        <form onSubmit={handleSubmit} className="flex flex-col gap-3">
          <Input
            label="Email address"
            name="modal_email"
            type="email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <Input
            label="Password"
            name="modal_password"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          <Button type="submit" fullWidth isLoading={loading}>
            Sign in
          </Button>
        </form>

        <p className="text-center text-xs text-text-muted">
          New to Examforces?{" "}
          <Link to="/register" className="font-medium text-text hover:underline">
            Create an account
          </Link>
        </p>
      </div>
    </div>
  );
}

