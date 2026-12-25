import { Eye, EyeOff } from "lucide-react";
import { useState, type InputHTMLAttributes, type ReactNode } from "react";

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label: string;
  error?: string;
  rightSlot?: ReactNode;
}

export function Input({
  label,
  error,
  rightSlot,
  id,
  type = "text",
  className = "",
  ...props
}: InputProps) {
  const inputId = id ?? props.name;
  const isPassword = type === "password";
  const [showPassword, setShowPassword] = useState(false);

  return (
    <div className="flex flex-col gap-1.5">
      <div className="flex items-center justify-between gap-2">
        <label htmlFor={inputId} className="text-sm font-medium text-text">
          {label}
        </label>
        {rightSlot}
      </div>
      <div className="relative">
        <input
          id={inputId}
          type={isPassword && showPassword ? "text" : type}
          className={[
            "min-h-11 w-full rounded-[var(--radius-control)] border border-border bg-surface-raised/60 px-3 text-sm text-text placeholder:text-text-muted transition-colors",
            "hover:border-border-strong focus-visible:border-primary focus-visible:outline-2 focus-visible:outline-offset-0 focus-visible:outline-primary",
            isPassword ? "pr-11" : "",
            error ? "border-danger" : "",
            className,
          ].join(" ")}
          {...props}
        />
        {isPassword ? (
          <button
            type="button"
            onClick={() => setShowPassword((prev) => !prev)}
            aria-label={showPassword ? "Hide password" : "Show password"}
            aria-pressed={showPassword}
            className="absolute right-1 top-1/2 inline-flex h-9 w-9 -translate-y-1/2 cursor-pointer items-center justify-center rounded-[var(--radius-control)] text-text-muted transition-colors hover:text-text focus-visible:outline-2 focus-visible:outline-offset-0 focus-visible:outline-primary"
          >
            {showPassword ? (
              <EyeOff className="h-4 w-4" aria-hidden="true" />
            ) : (
              <Eye className="h-4 w-4" aria-hidden="true" />
            )}
          </button>
        ) : null}
      </div>
      {error ? <p className="text-xs text-danger-text">{error}</p> : null}
    </div>
  );
}

