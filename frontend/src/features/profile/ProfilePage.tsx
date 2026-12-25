import { ArrowLeft, Trash2, Upload } from "lucide-react";
import { useEffect, useRef, useState, type ChangeEvent, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";

import { fetchSupportedExams } from "../../api/auth";
import { ApiClientError } from "../../api/client";
import {
  deleteAvatar,
  fetchProfile,
  updateProfile,
  uploadAvatar,
} from "../../api/profile";
import logoIcon from "../../assets/logo-icon.svg";
import { Button } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";
import { ProfileMenu } from "../../components/ui/ProfileMenu";
import { Select } from "../../components/ui/Select";
import { StreakBadge } from "../../components/ui/StreakBadge";
import { ThemeToggle } from "../../components/ui/ThemeToggle";
import type { ExamOut, ProfileOut } from "../../types/api";
import { COUNTRY_OPTIONS } from "../../utils/countries";

const COUNTRY_SELECT_OPTIONS = COUNTRY_OPTIONS.map((c) => ({
  value: c.code,
  label: c.name,
}));

const ALLOWED_IMAGE_TYPES = ["image/png", "image/jpeg", "image/webp"];
const MAX_AVATAR_BYTES = 2 * 1024 * 1024;

function splitFullName(fullName: string): {
  first: string;
  middle: string;
  last: string;
} {
  const parts = fullName.trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) {
    return { first: "", middle: "", last: "" };
  }
  if (parts.length === 1) {
    return { first: parts[0]!, middle: "", last: "" };
  }
  if (parts.length === 2) {
    return { first: parts[0]!, middle: "", last: parts[1]! };
  }
  return {
    first: parts[0]!,
    middle: parts.slice(1, -1).join(" "),
    last: parts[parts.length - 1]!,
  };
}

function getInitials(name: string): string {
  const parts = name.trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) {
    return "U";
  }
  if (parts.length === 1) {
    return parts[0]!.slice(0, 2).toUpperCase();
  }
  return `${parts[0]![0] ?? ""}${parts[parts.length - 1]![0] ?? ""}`.toUpperCase();
}

export function ProfilePage() {
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const [profile, setProfile] = useState<ProfileOut | null>(null);
  const [exams, setExams] = useState<ExamOut[]>([]);
  const [loading, setLoading] = useState(true);

  const [firstName, setFirstName] = useState("");
  const [middleName, setMiddleName] = useState("");
  const [lastName, setLastName] = useState("");
  const [country, setCountry] = useState("IN");
  const [preferredExams, setPreferredExams] = useState<string[]>([]);

  const [saving, setSaving] = useState(false);
  const [avatarBusy, setAvatarBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    async function load() {
      try {
        const [profileRes, examsRes] = await Promise.all([
          fetchProfile(),
          fetchSupportedExams(),
        ]);
        if (!active) {
          return;
        }
        const loaded = profileRes.data;
        if (loaded) {
          setProfile(loaded);
          const parsed = splitFullName(loaded.full_name);
          setFirstName(parsed.first);
          setMiddleName(parsed.middle);
          setLastName(parsed.last);
          setCountry(loaded.country);
          setPreferredExams(loaded.preferred_exams);
        }
        setExams(examsRes.data ?? []);
      } catch (err) {
        if (err instanceof ApiClientError && err.status === 401) {
          navigate("/login", { replace: true });
          return;
        }
        if (active) {
          setError("Could not load profile. Please try again.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    void load();
    return () => {
      active = false;
    };
  }, [navigate]);

  function toggleExam(code: string) {
    setPreferredExams((prev) =>
      prev.includes(code)
        ? prev.filter((item) => item !== code)
        : [...prev, code],
    );
  }

  async function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) {
      return;
    }
    setError(null);
    setSuccess(null);

    if (!ALLOWED_IMAGE_TYPES.includes(file.type)) {
      setError("Invalid file type. Please choose a PNG, JPEG, or WEBP image.");
      return;
    }
    if (file.size > MAX_AVATAR_BYTES) {
      setError("Profile photo must be 2 MB or smaller.");
      return;
    }

    setAvatarBusy(true);
    try {
      const res = await uploadAvatar(file);
      if (res.data) {
        setProfile(res.data);
        setSuccess("Profile photo updated.");
      }
    } catch (err) {
      setError(
        err instanceof ApiClientError
          ? err.message
          : "Failed to upload profile photo.",
      );
    } finally {
      setAvatarBusy(false);
    }
  }

  async function handleRemoveAvatar() {
    setError(null);
    setSuccess(null);
    setAvatarBusy(true);
    try {
      const res = await deleteAvatar();
      if (res.data) {
        setProfile(res.data);
        setSuccess("Profile photo removed.");
      }
    } catch (err) {
      setError(
        err instanceof ApiClientError
          ? err.message
          : "Failed to remove profile photo.",
      );
    } finally {
      setAvatarBusy(false);
    }
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setSuccess(null);

    if (preferredExams.length === 0) {
      setError("Select at least one preferred exam.");
      return;
    }

    setSaving(true);
    try {
      const res = await updateProfile({
        first_name: firstName.trim(),
        middle_name: middleName.trim() || null,
        last_name: lastName.trim(),
        country,
        preferred_exams: preferredExams,
      });
      if (res.data) {
        setProfile(res.data);
        setSuccess("Profile saved.");
      }
    } catch (err) {
      setError(
        err instanceof ApiClientError
          ? err.message
          : "Failed to save profile changes.",
      );
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="min-h-screen w-full bg-bg text-text">
      <header className="sticky top-0 z-30 w-full border-b border-border bg-bg">
        <div className="mx-auto flex min-h-14 max-w-[1280px] items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
          <Link
            to="/questions"
            className="inline-flex min-h-11 items-center gap-2.5 text-text focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            <img
              src={logoIcon}
              alt="Examforces"
              className="h-7 w-7 rounded-[var(--radius-control)]"
            />
            <span className="text-sm font-semibold tracking-tight sm:text-base">
              Examforces
            </span>
          </Link>

          <div className="flex items-center gap-2">
            <ThemeToggle />
            {profile ? (
              <>
                <StreakBadge streak={profile.current_streak} />
                <ProfileMenu
                  fullName={profile.full_name}
                  avatarUrl={profile.avatar_url}
                />
              </>
            ) : null}
          </div>
        </div>
      </header>

      <main className="mx-auto flex max-w-2xl flex-col gap-6 px-4 py-8 sm:px-6">
        <div className="flex flex-col gap-2">
          <Link
            to="/questions"
            className="inline-flex w-fit items-center gap-1.5 text-sm font-medium text-text-muted transition-colors hover:text-text"
          >
            <ArrowLeft className="h-4 w-4" aria-hidden="true" />
            <span>Back to questions</span>
          </Link>
          <h1 className="text-2xl font-semibold tracking-tight text-text">
            Edit profile
          </h1>
          <p className="text-sm text-text-muted">
            Update your name, profile photo, country, and preferred exams.
          </p>
        </div>

        {loading ? (
          <div className="h-64 rounded-[var(--radius-card)] border border-border bg-surface motion-safe:animate-pulse" />
        ) : profile ? (
          <div className="flex flex-col gap-6 rounded-[var(--radius-card)] border border-border bg-surface p-6">
            <div className="flex flex-wrap items-center gap-4 border-b border-border pb-6">
              {profile.avatar_url ? (
                <img
                  src={profile.avatar_url}
                  alt={profile.full_name}
                  className="h-20 w-20 rounded-full border border-border-strong object-cover"
                />
              ) : (
                <span className="inline-flex h-20 w-20 items-center justify-center rounded-full border border-border-strong bg-surface-raised font-mono text-xl font-semibold text-text">
                  {getInitials(profile.full_name)}
                </span>
              )}

              <div className="flex flex-col gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept="image/png,image/jpeg,image/webp"
                    onChange={(e) => void handleFileChange(e)}
                    className="hidden"
                  />
                  <Button
                    type="button"
                    variant="secondary"
                    isLoading={avatarBusy}
                    onClick={() => fileInputRef.current?.click()}
                  >
                    <Upload className="h-4 w-4" aria-hidden="true" />
                    <span>Upload photo</span>
                  </Button>
                  {profile.avatar_url ? (
                    <Button
                      type="button"
                      variant="secondary"
                      disabled={avatarBusy}
                      onClick={() => void handleRemoveAvatar()}
                    >
                      <Trash2 className="h-4 w-4" aria-hidden="true" />
                      <span>Remove</span>
                    </Button>
                  ) : null}
                </div>
                <p className="text-xs text-text-muted">
                  PNG, JPEG, or WEBP. Max 2 MB.
                </p>
              </div>
            </div>

            {error ? (
              <div
                role="alert"
                className="rounded-[var(--radius-control)] border border-danger bg-danger-subtle px-3 py-2.5 text-sm text-danger-text"
              >
                {error}
              </div>
            ) : null}

            {success ? (
              <div
                role="status"
                className="rounded-[var(--radius-control)] border border-primary bg-primary-subtle px-3 py-2.5 text-sm text-primary-text"
              >
                {success}
              </div>
            ) : null}

            <form onSubmit={handleSubmit} className="flex flex-col gap-4">
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
                <Input
                  label="First name"
                  name="first_name"
                  value={firstName}
                  onChange={(e) => setFirstName(e.target.value)}
                  required
                />
                <Input
                  label="Middle (optional)"
                  name="middle_name"
                  value={middleName}
                  onChange={(e) => setMiddleName(e.target.value)}
                />
                <Input
                  label="Last name"
                  name="last_name"
                  value={lastName}
                  onChange={(e) => setLastName(e.target.value)}
                  required
                />
              </div>

              <Input
                label="Email address"
                name="email"
                type="email"
                value={profile.email}
                disabled
              />

              <Select
                label="Country"
                name="country"
                options={COUNTRY_SELECT_OPTIONS}
                value={country}
                onChange={(e) => setCountry(e.target.value)}
                required
              />

              <div className="flex flex-col gap-1.5">
                <span className="text-sm font-medium text-text">
                  Preferred exams
                </span>
                <div className="flex flex-wrap gap-2">
                  {exams.map((exam) => {
                    const selected = preferredExams.includes(exam.code);
                    return (
                      <button
                        key={exam.id}
                        type="button"
                        aria-pressed={selected}
                        onClick={() => toggleExam(exam.code)}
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
              </div>

              <div className="flex justify-end pt-2">
                <Button type="submit" isLoading={saving}>
                  Save changes
                </Button>
              </div>
            </form>
          </div>
        ) : null}
      </main>
    </div>
  );
}

