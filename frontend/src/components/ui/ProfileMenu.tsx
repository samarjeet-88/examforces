import { ChevronDown, LogOut, UserPen } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { logoutUser } from "../../api/auth";

interface ProfileMenuProps {
  fullName: string;
  avatarUrl?: string | null;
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

export function ProfileMenu({ fullName, avatarUrl }: ProfileMenuProps) {
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const [loggingOut, setLoggingOut] = useState(false);
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!open) {
      return;
    }

    function handleClickOutside(event: MouseEvent) {
      if (
        containerRef.current &&
        !containerRef.current.contains(event.target as Node)
      ) {
        setOpen(false);
      }
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setOpen(false);
      }
    }

    document.addEventListener("mousedown", handleClickOutside);
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [open]);

  async function handleLogout() {
    setLoggingOut(true);
    try {
      await logoutUser();
    } finally {
      setOpen(false);
      navigate("/login", { replace: true });
    }
  }

  return (
    <div ref={containerRef} className="relative">
      <button
        type="button"
        aria-expanded={open}
        aria-haspopup="menu"
        onClick={() => setOpen((prev) => !prev)}
        className={[
          "inline-flex min-h-11 cursor-pointer items-center gap-2 rounded-[var(--radius-control)] border bg-surface-raised px-3 text-sm font-semibold text-text transition-colors",
          "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary",
          open
            ? "border-primary bg-primary-subtle"
            : "border-border-strong hover:border-primary",
        ].join(" ")}
      >
        {avatarUrl ? (
          <img
            src={avatarUrl}
            alt={fullName}
            className="h-7 w-7 rounded-full border border-border-strong object-cover"
          />
        ) : (
          <span className="inline-flex h-7 w-7 items-center justify-center rounded-full border border-primary bg-primary-subtle font-mono text-xs font-semibold text-primary-text">
            {getInitials(fullName)}
          </span>
        )}
        <span className="hidden max-w-28 truncate sm:inline">
          {fullName.split(" ")[0]}
        </span>
        <ChevronDown
          aria-hidden="true"
          className={[
            "h-4 w-4 shrink-0 text-text-muted transition-transform",
            open ? "rotate-180 text-primary-text" : "",
          ].join(" ")}
        />
      </button>

      {open ? (
        <div
          role="menu"
          className="absolute right-0 top-full z-50 mt-2 w-48 rounded-[var(--radius-card)] border border-border-strong bg-surface p-1.5"
        >
          <Link
            to="/profile"
            role="menuitem"
            onClick={() => setOpen(false)}
            className="flex min-h-10 w-full items-center gap-2.5 rounded-[var(--radius-control)] px-3 text-sm font-medium text-text transition-colors hover:bg-surface-raised focus-visible:outline-2 focus-visible:outline-offset-0 focus-visible:outline-primary"
          >
            <UserPen className="h-4 w-4 text-text-muted" aria-hidden="true" />
            <span>Edit profile</span>
          </Link>

          <button
            type="button"
            role="menuitem"
            disabled={loggingOut}
            onClick={() => void handleLogout()}
            className="flex min-h-10 w-full cursor-pointer items-center gap-2.5 rounded-[var(--radius-control)] px-3 text-left text-sm font-medium text-danger-text transition-colors hover:bg-danger-subtle disabled:cursor-not-allowed disabled:opacity-60 focus-visible:outline-2 focus-visible:outline-offset-0 focus-visible:outline-primary"
          >
            <LogOut className="h-4 w-4" aria-hidden="true" />
            <span>{loggingOut ? "Logging out..." : "Log out"}</span>
          </button>
        </div>
      ) : null}
    </div>
  );
}

