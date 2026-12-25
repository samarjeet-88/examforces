import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import { Button } from "../../../components/ui/Button";
import { GoogleAuthButton } from "../../../components/ui/GoogleAuthButton";
import { Input } from "../../../components/ui/Input";
import { useLogin } from "../hooks/useLogin";

export function LoginForm() {
  const { isLoading, error, setError, submitLogin, submitGoogle } = useLogin();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void submitLogin({ email, password });
  }

  return (
    <div className="flex flex-col gap-5">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-text">
          Welcome back
        </h1>
        <p className="mt-1 text-sm text-text-muted">
          Sign in to continue your practice streak.
        </p>
      </div>

      <GoogleAuthButton
        text="continue_with"
        onSuccess={(token) => void submitGoogle(token)}
        onError={(message) => setError(message)}
      />

      <div className="flex items-center gap-3">
        <div className="h-px flex-1 bg-border" />
        <span className="text-xs text-text-muted">or sign in with email</span>
        <div className="h-px flex-1 bg-border" />
      </div>

      {error ? (
        <div
          role="alert"
          className="rounded-[var(--radius-control)] border border-danger bg-danger-subtle px-3 py-2.5 text-sm text-danger-text"
        >
          {error}
        </div>
      ) : null}

      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        <Input
          label="Email address"
          name="email"
          type="email"
          autoComplete="email"
          placeholder="arjun@iitb.ac.in"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />

        <Input
          label="Password"
          name="password"
          type="password"
          autoComplete="current-password"
          placeholder="••••••••"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />

        <Button type="submit" fullWidth isLoading={isLoading}>
          Sign In
        </Button>
      </form>

      <p className="text-center text-sm text-text-muted">
        New to Examforces?{" "}
        <Link
          to="/register"
          className="font-medium text-text hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
        >
          Create an account
        </Link>
      </p>
    </div>
  );
}

