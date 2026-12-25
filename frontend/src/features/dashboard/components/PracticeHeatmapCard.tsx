import { Flame } from "lucide-react";
import { useMemo, useState } from "react";

import type { CalendarOut } from "../../../types/api";

interface PracticeHeatmapCardProps {
  calendar: CalendarOut | null;
  examOnly: boolean;
  onToggleExamOnly: (value: boolean) => void;
}

const WEEKDAY_LABELS = ["", "Mon", "", "Wed", "", "Fri", ""];
const MONTHS = [
  "Jan",
  "Feb",
  "Mar",
  "Apr",
  "May",
  "Jun",
  "Jul",
  "Aug",
  "Sep",
  "Oct",
  "Nov",
  "Dec",
];

function levelClass(count: number): string {
  if (count <= 0) {
    return "bg-surface-raised";
  }
  if (count === 1) {
    return "bg-primary/30";
  }
  if (count <= 3) {
    return "bg-primary/55";
  }
  if (count <= 6) {
    return "bg-primary/80";
  }
  return "bg-primary";
}

export function PracticeHeatmapCard({
  calendar,
  examOnly,
  onToggleExamOnly,
}: PracticeHeatmapCardProps) {
  const [hovered, setHovered] = useState<{ date: string; count: number } | null>(
    null,
  );

  const { weeks, monthLabels } = useMemo(() => {
    const counts = new Map<string, number>();
    for (const item of calendar?.items ?? []) {
      counts.set(item.date, item.count);
    }

    const today = new Date();
    const start = new Date(today);
    start.setDate(today.getDate() - 52 * 7 + 1);
    const dayOffset = start.getDay();
    start.setDate(start.getDate() - dayOffset);

    const grid: Array<Array<{ date: string; count: number }>> = [];
    const labels: Array<{ col: number; label: string }> = [];
    let lastMonth = -1;

    const cursor = new Date(start);
    for (let w = 0; w < 53; w += 1) {
      const col: Array<{ date: string; count: number }> = [];
      for (let d = 0; d < 7; d += 1) {
        const iso = cursor.toISOString().slice(0, 10);
        if (d === 0 && cursor.getMonth() !== lastMonth && cursor <= today) {
          lastMonth = cursor.getMonth();
          labels.push({ col: w, label: MONTHS[lastMonth] ?? "" });
        }
        col.push({ date: iso, count: counts.get(iso) ?? 0 });
        cursor.setDate(cursor.getDate() + 1);
      }
      grid.push(col);
    }
    return { weeks: grid, monthLabels: labels };
  }, [calendar]);

  return (
    <section className="flex flex-col gap-4 rounded-[var(--radius-card)] border border-border bg-surface p-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-baseline gap-2.5">
          <h2 className="text-base font-semibold text-text">
            Practice activity
          </h2>
          <span className="text-xs text-text-muted">
            {examOnly
              ? "Showing this exam only."
              : "Counts practice across all your exams."}
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-4">
          <button
            type="button"
            role="switch"
            aria-checked={examOnly}
            onClick={() => onToggleExamOnly(!examOnly)}
            className="inline-flex cursor-pointer items-center gap-2 text-xs font-medium text-text-muted hover:text-text"
          >
            <span>This exam only</span>
            <span
              className={[
                "inline-flex h-5 w-9 items-center rounded-full border p-0.5 transition-colors",
                examOnly
                  ? "border-primary bg-primary"
                  : "border-border-strong bg-bg",
              ].join(" ")}
            >
              <span
                className={[
                  "h-3.5 w-3.5 rounded-full transition-transform",
                  examOnly
                    ? "translate-x-4 bg-on-primary"
                    : "translate-x-0 bg-text-muted",
                ].join(" ")}
              />
            </span>
          </button>

          <span className="font-mono text-xs text-text-muted tabular-nums">
            Past 12 months · {calendar?.total_solved_in_range ?? 0} solved
          </span>

          <span className="inline-flex items-center gap-1 font-mono text-xs text-text tabular-nums">
            <Flame className="h-3.5 w-3.5 text-text-muted" aria-hidden="true" />
            {calendar?.current_streak ?? 0}d current streak
          </span>
        </div>
      </div>

      <div className="overflow-x-auto pb-1">
        <div className="inline-flex min-w-max flex-col gap-1 lg:flex lg:min-w-0">
          <div className="ml-8 grid grid-cols-[repeat(53,minmax(0,1fr))] gap-1 text-[10px] text-text-muted">
            {weeks.map((_, idx) => {
              const found = monthLabels.find((m) => m.col === idx);
              return <span key={idx}>{found?.label ?? ""}</span>;
            })}
          </div>

          <div className="flex gap-2">
            <div className="grid grid-rows-7 gap-1 text-[10px] leading-none text-text-muted">
              {WEEKDAY_LABELS.map((lbl, idx) => (
                <span key={idx} className="flex w-6 items-center">
                  {lbl}
                </span>
              ))}
            </div>

            <div className="grid flex-1 grid-cols-[repeat(53,minmax(10px,1fr))] gap-1">
              {weeks.map((week, wIdx) => (
                <div key={wIdx} className="grid grid-rows-7 gap-1">
                  {week.map((day) => (
                    <button
                      key={day.date}
                      type="button"
                      aria-label={`${day.date}: ${day.count} solved`}
                      onMouseEnter={() => setHovered(day)}
                      onFocus={() => setHovered(day)}
                      onMouseLeave={() => setHovered(null)}
                      onBlur={() => setHovered(null)}
                      className={`aspect-square w-full min-w-[10px] rounded-[2px] ${levelClass(day.count)} focus-visible:outline-2 focus-visible:outline-primary`}
                    />
                  ))}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-text-muted">
        <span className="font-mono tabular-nums">
          {hovered
            ? `${hovered.date}: ${hovered.count} solved`
            : "Hover or focus any day to inspect activity"}
        </span>
        <div className="flex items-center gap-1.5">
          <span>Less</span>
          <span className="h-2.5 w-2.5 rounded-[2px] bg-surface-raised" />
          <span className="h-2.5 w-2.5 rounded-[2px] bg-primary/30" />
          <span className="h-2.5 w-2.5 rounded-[2px] bg-primary/55" />
          <span className="h-2.5 w-2.5 rounded-[2px] bg-primary/80" />
          <span className="h-2.5 w-2.5 rounded-[2px] bg-primary" />
          <span>More</span>
        </div>
      </div>
    </section>
  );
}

