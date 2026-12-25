import type { ExamTopicCount } from "../../../types/api";

interface SubjectChipsRowProps {
  topics: ExamTopicCount[];
  selectedTopic: string;
  totalQuestions: number;
  onSelect: (slug: string | undefined) => void;
}

export function SubjectChipsRow({
  topics,
  selectedTopic,
  totalQuestions,
  onSelect,
}: SubjectChipsRowProps) {
  if (topics.length === 0) {
    return null;
  }

  return (
    <section
      aria-label="Filter by subject"
      className="flex flex-col rounded-[var(--radius-card)] border border-border bg-surface p-4"
    >
      <div className="mb-3 flex items-center justify-between gap-2 px-1">
        <h2 className="text-sm font-semibold text-text">Subjects</h2>
        <span className="font-mono text-xs text-text-muted tabular-nums">
          {topics.length} topics
        </span>
      </div>

      <div className="flex flex-col gap-1">
        <button
          type="button"
          aria-pressed={!selectedTopic}
          onClick={() => onSelect(undefined)}
          className={[
            "flex min-h-10 w-full cursor-pointer items-center justify-between gap-3 rounded-[var(--radius-control)] px-3 py-2 text-left text-sm transition-colors",
            "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary",
            !selectedTopic
              ? "bg-primary-subtle font-medium text-primary-text"
              : "text-text hover:bg-surface-raised/70",
          ].join(" ")}
        >
          <span>All subjects</span>
          <span
            className={[
              "shrink-0 font-mono text-xs tabular-nums",
              !selectedTopic ? "text-primary-text" : "text-text-muted",
            ].join(" ")}
          >
            {totalQuestions}
          </span>
        </button>

        {topics.map((topic) => {
          const active = selectedTopic === topic.slug;
          return (
            <button
              key={topic.slug}
              type="button"
              aria-pressed={active}
              onClick={() => onSelect(active ? undefined : topic.slug)}
              className={[
                "flex min-h-10 w-full cursor-pointer items-center justify-between gap-3 rounded-[var(--radius-control)] px-3 py-2 text-left text-sm transition-colors",
                "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary",
                active
                  ? "bg-primary-subtle font-medium text-primary-text"
                  : "text-text hover:bg-surface-raised/70",
              ].join(" ")}
            >
              <span className="leading-snug">{topic.name}</span>
              <span
                className={[
                  "shrink-0 font-mono text-xs tabular-nums",
                  active ? "text-primary-text" : "text-text-muted",
                ].join(" ")}
              >
                {topic.question_count}
              </span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
