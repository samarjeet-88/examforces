import { LayoutDashboard } from "lucide-react";
import { Link } from "react-router-dom";

import logoIcon from "../../../assets/logo-icon.svg";
import { ThemeToggle } from "../../../components/ui/ThemeToggle";

interface LandingNavbarProps {
  isAuthenticated: boolean;
}

export function LandingNavbar({ isAuthenticated }: LandingNavbarProps) {
  const logoTarget = isAuthenticated ? "/questions" : "/";

  function handleLogoClick() {
    if (!isAuthenticated) {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  }

  return (
    <header className="sticky top-0 z-30 w-full border-b border-border bg-bg">
      <div className="mx-auto flex h-16 max-w-[1280px] items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
        <Link
          to={logoTarget}
          onClick={handleLogoClick}
          className="inline-flex min-h-11 items-center gap-2.5 text-text focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
        >
          <img
            src={logoIcon}
            alt="Examforces"
            className="h-8 w-8 rounded-[var(--radius-control)]"
          />
          <span className="text-base font-semibold tracking-tight">
            Examforces
          </span>
        </Link>

        <nav
          aria-label="Primary navigation"
          className="hidden items-center gap-1 md:flex"
        >
          <a
            href="#how-it-works"
            className="inline-flex min-h-10 items-center rounded-[var(--radius-control)] px-3 text-sm font-medium text-text-muted transition-colors hover:bg-primary-subtle hover:text-primary-text focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            How it works
          </a>
          <a
            href="#faq"
            className="inline-flex min-h-10 items-center rounded-[var(--radius-control)] px-3 text-sm font-medium text-text-muted transition-colors hover:bg-primary-subtle hover:text-primary-text focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            FAQ
          </a>
          <Link
            to="/questions"
            className="inline-flex min-h-10 items-center rounded-[var(--radius-control)] px-3 text-sm font-medium text-text-muted transition-colors hover:bg-primary-subtle hover:text-primary-text focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            Questions
          </Link>
          {isAuthenticated ? (
            <Link
              to="/dashboard"
              className="inline-flex min-h-10 items-center gap-1.5 rounded-[var(--radius-control)] px-3 text-sm font-medium text-text-muted transition-colors hover:bg-primary-subtle hover:text-primary-text focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
            >
              <LayoutDashboard className="h-4 w-4" aria-hidden="true" />
              <span>Dashboard</span>
            </Link>
          ) : null}
        </nav>

        <div className="flex items-center gap-2 sm:gap-3">
          <ThemeToggle />
          {isAuthenticated ? (
            <Link
              to="/dashboard"
              className="inline-flex min-h-11 items-center gap-1.5 rounded-[var(--radius-control)] border border-border bg-surface px-3.5 text-sm font-medium text-text transition-colors hover:border-border-strong md:hidden focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
            >
              <LayoutDashboard className="h-4 w-4" aria-hidden="true" />
              <span>Dashboard</span>
            </Link>
          ) : (
            <Link
              to="/login"
              className="inline-flex min-h-11 items-center rounded-[var(--radius-control)] px-3.5 text-sm font-medium text-text transition-colors hover:bg-surface-raised focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
            >
              Log in
            </Link>
          )}
        </div>
      </div>
    </header>
  );
}

