import { useState, type FormEvent } from "react";
import { Link, useLocation } from "react-router-dom";

import { Button } from "../../../components/ui/Button";
import { GoogleAuthButton } from "../../../components/ui/GoogleAuthButton";
import { Input } from "../../../components/ui/Input";
import { Select } from "../../../components/ui/Select";
import type { GooglePrefill } from "../../../types/api";
import { COUNTRY_OPTIONS } from "../../../utils/countries";
import { useRegister } from "../hooks/useRegister";

interface RegisterLocationState {
  googlePrefill?: GooglePrefill;
}

const COUNTRY_SELECT_OPTIONS = COUNTRY_OPTIONS.map((c) => ({
  value: c.code,
  label: c.name,
}));

export function RegisterForm() {
  const location = useLocation();
  const state = (location.state as RegisterLocationState | null) ?? null;
  const prefill = state?.googlePrefill;

  const {
    exams,
    examsLoading,
    examsError,
    isLoading,
    error,
    setError,
    submitRegister,
    submitGoogle,
  } = useRegister();

  const [firstName, setFirstName] = useState(prefill?.first_name ?? "");
  const [middleName, setMiddleName] = useState(prefill?.middle_name ?? "");
  const [lastName, setLastName] = useState(prefill?.last_name ?? "");
  const [email, setEmail] = useState(prefill?.email ?? "");
  const [country, setCountry] = useState("IN");
  const [preferredExams, setPreferredExams] = useState<string[]>([]);
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const passwordMismatchError =
    confirmPassword.length > 0 && password !== confirmPassword
      ? "Passwords do not match."
      : undefined;

  function toggleExam(code: string) {
    setPreferredExams((prev) =>
      prev.includes(code)
        ? prev.filter((item) => item !== code)
        : [...prev, code],
    );
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void submitRegister({
      first_name: firstName,
      middle_name: middleName,
      last_name: lastName,
      email,
      country,
      preferred_exams: preferredExams,
      password,
      confirm_password: confirmPassword,
    });
  }

  async function handleGoogle(token: string) {
    const details = await submitGoogle(token);
    if (details) {
      setEmail(details.email);
      setFirstName(details.first_name);
      setMiddleName(details.middle_name ?? "");
      setLastName(details.last_name);
    }
  }

  return (
    <div className="flex flex-col gap-3.5">
      <div>
        <h1 className="text-xl font-semibold tracking-tight text-text">
          Create your account
        </h1>
        <p className="mt-0.5 text-sm text-text-muted">
          {prefill
            ? "Finish setting up your account to continue with Examforces."
            : "Start practicing competitive exams today."}
        </p>
      </div>

      <GoogleAuthButton
        text="signup_with"
        onSuccess={(token) => void handleGoogle(token)}
        onError={(message) => setError(message)}
      />

      <div className="flex items-center gap-3">
        <div className="h-px flex-1 bg-border" />
        <span className="text-xs text-text-muted">or register with email</span>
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

      <form onSubmit={handleSubmit} className="flex flex-col gap-2.5">
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <Input
            label="First name"
            name="first_name"
            type="text"
            autoComplete="given-name"
            placeholder="Arjun"
            value={firstName}
            onChange={(e) => setFirstName(e.target.value)}
            required
          />
          <Input
            label="Middle (optional)"
            name="middle_name"
            type="text"
            autoComplete="additional-name"
            placeholder="Kumar"
            value={middleName}
            onChange={(e) => setMiddleName(e.target.value)}
          />
          <Input
            label="Last name"
            name="last_name"
            type="text"
            autoComplete="family-name"
            placeholder="Verma"
            value={lastName}
            onChange={(e) => setLastName(e.target.value)}
            required
          />
        </div>

        <Select
          label="Country"
          name="country"
          options={COUNTRY_SELECT_OPTIONS}
          placeholder="Select country"
          value={country}
          onChange={(e) => setCountry(e.target.value)}
          required
        />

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

        <div className="flex flex-col gap-1.5">
          <span className="text-sm font-medium text-text">Preferred exams</span>
          {examsLoading ? (
            <p className="text-xs text-text-muted">Loading exams...</p>
          ) : examsError ? (
            <p className="text-xs text-danger-text">{examsError}</p>
          ) : exams.length === 0 ? (
            <p className="text-xs text-text-muted">No exams available yet.</p>
          ) : (
            <div className="flex flex-wrap gap-2">
              {exams.map((exam) => {
                const selected = preferredExams.includes(exam.code);
                return (
                  <button
                    key={exam.id}
                    type="button"
                    onClick={() => toggleExam(exam.code)}
                    aria-pressed={selected}
                    className={[
                      "min-h-11 cursor-pointer rounded-[var(--radius-control)] border px-3 text-sm font-medium transition-colors",
                      "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary",
                      selected
                        ? "border-primary bg-primary-subtle text-primary-text"
                        : "border-border bg-surface-raised/60 text-text hover:border-border-strong",
                    ].join(" ")}
                  >
                    {exam.code.replace("_", " ")}
                  </button>
                );
              })}
            </div>
          )}
        </div>

        <Input
          label="Password"
          name="password"
          type="password"
          autoComplete="new-password"
          placeholder="Min 8 chars, A-z, 0-9"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />

        <Input
          label="Confirm password"
          name="confirm_password"
          type="password"
          autoComplete="new-password"
          placeholder="Re-enter password"
          value={confirmPassword}
          onChange={(e) => setConfirmPassword(e.target.value)}
          error={passwordMismatchError}
          required
        />

        <Button type="submit" fullWidth isLoading={isLoading}>
          Create account
        </Button>
      </form>

      <p className="text-center text-sm text-text-muted">
        Already have an account?{" "}
        <Link
          to="/login"
          className="font-medium text-text hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
        >
          Sign in
        </Link>
      </p>
    </div>
  );
}

