import type { ReactNode } from "react";
import { Link } from "react-router-dom";

import logoIcon from "../../assets/logo-icon.svg";
import { ThemeToggle } from "../ui/ThemeToggle";

interface AuthLayoutProps {
  illustrationSrc: string;
  illustrationAlt: string;
  captionLeft: string;
  captionRight: string;
  tagline: string;
  topLabel?: string;
  children: ReactNode;
}

export function AuthLayout({
  illustrationSrc,
  illustrationAlt,
  captionLeft,
  captionRight,
  tagline,
  children,
}: AuthLayoutProps) {
  return (
    <div className="min-h-screen w-full grid grid-cols-1 lg:grid-cols-2 bg-bg">
      <aside className="hidden lg:flex flex-col justify-between bg-art-panel text-panel-dark-text p-8 xl:p-10 dark:border-r dark:border-border-strong">
        <Link
          to="/"
          className="inline-flex w-fit items-center gap-3 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
        >
          <img src={logoIcon} alt="Examforces" className="h-8 w-8 rounded-md" />
          <span className="text-base font-semibold tracking-tight">
            Examforces
          </span>
        </Link>

        <div className="mx-auto w-full max-w-md flex flex-col gap-3">
          <div className="rounded-[var(--radius-card)] border border-panel-dark-border bg-panel-dark-card overflow-hidden">
            <img
              src={illustrationSrc}
              alt={illustrationAlt}
              className="w-full h-auto block"
            />
          </div>
          {captionLeft || captionRight ? (
            <div className="flex items-center justify-between gap-4 font-mono text-xs text-panel-dark-muted tabular-nums">
              <span>{captionLeft}</span>
              <span>{captionRight}</span>
            </div>
          ) : null}
        </div>

        <p className="text-xs text-panel-dark-muted">{tagline}</p>
      </aside>

      <main className="flex min-h-screen flex-col justify-between px-4 py-3 sm:px-8 sm:py-5 lg:px-10 lg:py-6">
        <header className="flex items-center justify-between gap-4 lg:justify-end">
          <Link
            to="/"
            className="inline-flex items-center gap-3 lg:hidden focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
          >
            <img src={logoIcon} alt="Examforces" className="h-7 w-7 rounded-md" />
            <span className="text-sm font-semibold">Examforces</span>
          </Link>
          <ThemeToggle />
        </header>

        <div className="mx-auto flex w-full max-w-lg flex-1 items-center py-3">
          <div className="w-full rounded-[var(--radius-card)] border border-border bg-surface p-5 sm:p-6">
            {children}
          </div>
        </div>

        <div className="h-0" />
      </main>
    </div>
  );
}

