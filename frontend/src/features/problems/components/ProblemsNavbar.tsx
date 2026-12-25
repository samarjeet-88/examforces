import { Link } from "react-router-dom";

import logoIcon from "../../../assets/logo-icon.svg";
import { ProfileMenu } from "../../../components/ui/ProfileMenu";
import { StreakBadge } from "../../../components/ui/StreakBadge";
import { ThemeToggle } from "../../../components/ui/ThemeToggle";
import type { UserOut } from "../../../types/api";

interface ProblemsNavbarProps {
  user: UserOut | null;
  avatarUrl?: string | null;
  currentStreak?: number;
}

export function ProblemsNavbar({
  user,
  avatarUrl,
  currentStreak = 0,
}: ProblemsNavbarProps) {
  const logoTarget = user ? "/problems" : "/";

  return (
    <header className="sticky top-0 z-30 w-full border-b border-border bg-bg">
      <div className="mx-auto flex min-h-14 max-w-[1280px] items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
        <div className="flex items-center gap-4 sm:gap-6">
          <Link
            to={logoTarget}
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

          <nav aria-label="Main navigation" className="flex items-center gap-1">
            {user ? (
              <Link
                to="/dashboard"
                className="inline-flex min-h-10 items-center rounded-[var(--radius-control)] px-3 text-sm font-medium text-text-muted transition-colors hover:bg-primary-subtle hover:text-primary-text focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
              >
                Dashboard
              </Link>
            ) : null}
            <Link
              to="/problems"
              aria-current="page"
              className="inline-flex min-h-10 items-center rounded-[var(--radius-control)] border border-primary bg-primary-subtle px-3 text-sm font-semibold text-primary-text transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
            >
              Problems
            </Link>
          </nav>
        </div>

        <div className="flex items-center gap-2">
          <ThemeToggle />
          {user ? (
            <>
              <StreakBadge streak={currentStreak} />
              <ProfileMenu fullName={user.full_name} avatarUrl={avatarUrl} />
            </>
          ) : (
            <Link
              to="/login"
              className="inline-flex min-h-11 items-center rounded-[var(--radius-control)] bg-primary px-4 text-sm font-medium text-on-primary transition-opacity hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
            >
              Log in
            </Link>
          )}
        </div>
      </div>
    </header>
  );
}
