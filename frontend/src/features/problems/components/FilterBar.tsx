import { ChevronDown, Search, SlidersHorizontal, X } from "lucide-react";
import { useState } from "react";

import type { ExamOut, ExamTopicCount } from "../../../types/api";
import { AVAILABLE_YEARS } from "../hooks/useProblemsPage";

interface FilterValues {
  q: string;
  exam: string;
  exams: string[];
  year: string;
  topic: string;
  difficulty: string;
  status: string;
}

interface FilterBarProps {
  searchInput: string;
  onSearchChange: (value: string) => void;
  filters: FilterValues;
  isAuthenticated: boolean;
  exams: ExamOut[];
  topics: ExamTopicCount[];
  showingCount: number;
  totalMatching: number;
  onUpdateParam: (key: string, value: string | undefined) => void;
  onRemoveExam: (code: string) => void;
  onApplyFilters: (next: {
    exam?: string;
    year?: string;
    topic?: string;
    difficulty?: string;
    status?: string;
  }) => void;
  onClearAll: () => void;
}

interface CompactSelectProps {
  label: string;
  value: string;
  onChange: (value: string) => void;
  options: Array<{ value: string; label: string }>;
  allLabel: string;
}

function CompactSelect({
  label,
  value,
  onChange,
  options,
  allLabel,
}: CompactSelectProps) {
  return (
    <div className="relative">
      <select
        aria-label={label}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="min-h-10 cursor-pointer appearance-none rounded-[var(--radius-control)] border border-border bg-bg pl-3 pr-8 text-xs font-medium text-text transition-colors hover:border-border-strong focus-visible:border-primary focus-visible:outline-2 focus-visible:outline-offset-0 focus-visible:outline-primary"
      >
        <option value="">{allLabel}</option>
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
      <ChevronDown
        aria-hidden="true"
        className="pointer-events-none absolute right-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-text-muted"
      />
    </div>
  );
}

export function FilterBar({
  searchInput,
  onSearchChange,
  filters,
  isAuthenticated,
  exams,
  topics,
  showingCount,
  totalMatching,
  onUpdateParam,
  onRemoveExam,
  onApplyFilters,
  onClearAll,
}: FilterBarProps) {
  const [sheetOpen, setSheetOpen] = useState(false);
  const [draftExam, setDraftExam] = useState(filters.exam);
  const [draftYear, setDraftYear] = useState(filters.year);
  const [draftTopic, setDraftTopic] = useState(filters.topic);
  const [draftDifficulty, setDraftDifficulty] = useState(filters.difficulty);
  const [draftStatus, setDraftStatus] = useState(filters.status);

  function openSheet() {
    setDraftExam(filters.exam);
    setDraftYear(filters.year);
    setDraftTopic(filters.topic);
    setDraftDifficulty(filters.difficulty);
    setDraftStatus(filters.status);
    setSheetOpen(true);
  }

  function handleApplySheet() {
    onApplyFilters({
      exam: draftExam || undefined,
      year: draftYear || undefined,
      topic: draftTopic || undefined,
      difficulty: draftDifficulty || undefined,
      status: draftStatus || undefined,
    });
    setSheetOpen(false);
  }

  const activeChips: Array<{ key: string; label: string; onRemove: () => void }> = [];
  for (const code of filters.exams) {
    activeChips.push({
      key: `exam-${code}`,
      label: `Exam: ${code.replace("_", " ")}`,
      onRemove: () => onRemoveExam(code),
    });
  }
  if (filters.year) {
    activeChips.push({
      key: "year",
      label: `Year: ${filters.year}`,
      onRemove: () => onUpdateParam("year", undefined),
    });
  }
  if (filters.topic) {
    const matched = topics.find((t) => t.slug === filters.topic);
    activeChips.push({
      key: "topic",
      label: `Topic: ${matched?.name ?? filters.topic}`,
      onRemove: () => onUpdateParam("topic", undefined),
    });
  }
  if (filters.difficulty) {
    activeChips.push({
      key: "difficulty",
      label: `Difficulty: ${filters.difficulty}`,
      onRemove: () => onUpdateParam("difficulty", undefined),
    });
  }
  if (filters.status && filters.status !== "all") {
    const labelMap: Record<string, string> = {
      solved: "Solved",
      unsolved: "Unsolved",
      bookmarked: "Bookmarked",
    };
    activeChips.push({
      key: "status",
      label: `Status: ${labelMap[filters.status] ?? filters.status}`,
      onRemove: () => onUpdateParam("status", undefined),
    });
  }

  const examOptions = exams.map((e) => ({
    value: e.code,
    label: e.code.replace("_", " "),
  }));
  const yearOptions = AVAILABLE_YEARS.map((y) => ({
    value: String(y),
    label: String(y),
  }));
  const topicOptions = topics.map((t) => ({ value: t.slug, label: t.name }));
  const difficultyOptions = [
    { value: "easy", label: "Easy" },
    { value: "medium", label: "Medium" },
    { value: "hard", label: "Hard" },
  ];
  const statusOptions = [
    { value: "unsolved", label: "Unsolved" },
    { value: "solved", label: "Solved" },
    { value: "bookmarked", label: "Bookmarked" },
  ];

  return (
    <div className="flex flex-col gap-3 rounded-[var(--radius-card)] border border-border bg-surface p-3.5">
      <div className="flex flex-wrap items-center gap-2.5">
        <div className="relative min-w-[180px] flex-1">
          <Search
            aria-hidden="true"
            className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted"
          />
          <input
            type="search"
            value={searchInput}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="Search question"
            aria-label="Search questions"
            className="min-h-10 w-full rounded-[var(--radius-control)] border border-border bg-bg pl-9 pr-3 text-sm text-text placeholder:text-text-muted transition-colors hover:border-border-strong focus-visible:border-primary focus-visible:outline-2 focus-visible:outline-offset-0 focus-visible:outline-primary"
          />
        </div>

        <button
          type="button"
          onClick={openSheet}
          className="inline-flex min-h-10 shrink-0 cursor-pointer items-center gap-1.5 rounded-[var(--radius-control)] border border-border bg-bg px-3 text-xs font-medium text-text md:hidden focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
        >
          <SlidersHorizontal className="h-3.5 w-3.5" aria-hidden="true" />
          <span>
            Filters
            {activeChips.length > 0 ? ` (${activeChips.length})` : ""}
          </span>
        </button>

        <div className="hidden flex-wrap items-center gap-2 md:flex">
          <CompactSelect
            label="Filter by exam"
            value={filters.exam}
            onChange={(val) => onUpdateParam("exam", val || undefined)}
            options={examOptions}
            allLabel="Exam: All"
          />
          <CompactSelect
            label="Filter by year"
            value={filters.year}
            onChange={(val) => onUpdateParam("year", val || undefined)}
            options={yearOptions}
            allLabel="Year: All"
          />
          <CompactSelect
            label="Filter by topic"
            value={filters.topic}
            onChange={(val) => onUpdateParam("topic", val || undefined)}
            options={topicOptions}
            allLabel="Topic: All"
          />
          <CompactSelect
            label="Filter by difficulty"
            value={filters.difficulty}
            onChange={(val) => onUpdateParam("difficulty", val || undefined)}
            options={difficultyOptions}
            allLabel="Difficulty: All"
          />
          {isAuthenticated ? (
            <CompactSelect
              label="Filter by status"
              value={filters.status}
              onChange={(val) => onUpdateParam("status", val || undefined)}
              options={statusOptions}
              allLabel="Status: All"
            />
          ) : null}
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-2">
          {activeChips.map((chip) => (
            <button
              key={chip.key}
              type="button"
              onClick={chip.onRemove}
              className="inline-flex min-h-7 cursor-pointer items-center gap-1.5 rounded-[var(--radius-badge)] border border-primary bg-primary-subtle px-2 py-0.5 font-mono text-[11px] font-medium text-primary-text transition-opacity hover:opacity-85 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
            >
              <span>{chip.label}</span>
              <X className="h-3 w-3" aria-hidden="true" />
            </button>
          ))}
          {activeChips.length > 0 || filters.q ? (
            <button
              type="button"
              onClick={onClearAll}
              className="cursor-pointer text-xs font-medium text-text-muted underline underline-offset-4 transition-colors hover:text-text focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
            >
              Clear all
            </button>
          ) : null}
        </div>

        <p className="font-mono text-xs text-text-muted tabular-nums">
          Showing {showingCount} of {totalMatching} matching
        </p>
      </div>

      {sheetOpen ? (
        <div className="fixed inset-0 z-50 flex items-end bg-panel-dark/60 md:hidden">
          <div
            role="dialog"
            aria-modal="true"
            aria-label="Filter questions"
            className="flex w-full flex-col gap-4 rounded-t-[var(--radius-card)] border-t border-border bg-surface p-5"
          >
            <div className="flex items-center justify-between">
              <h2 className="text-base font-semibold text-text">Filters</h2>
              <button
                type="button"
                aria-label="Close filters"
                onClick={() => setSheetOpen(false)}
                className="inline-flex h-10 w-10 cursor-pointer items-center justify-center rounded-[var(--radius-control)] border border-border text-text-muted"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="flex flex-col gap-3">
              <CompactSelect
                label="Exam"
                value={draftExam}
                onChange={setDraftExam}
                options={examOptions}
                allLabel="Exam: All"
              />
              <CompactSelect
                label="Year"
                value={draftYear}
                onChange={setDraftYear}
                options={yearOptions}
                allLabel="Year: All"
              />
              <CompactSelect
                label="Topic"
                value={draftTopic}
                onChange={setDraftTopic}
                options={topicOptions}
                allLabel="Topic: All"
              />
              <CompactSelect
                label="Difficulty"
                value={draftDifficulty}
                onChange={setDraftDifficulty}
                options={difficultyOptions}
                allLabel="Difficulty: All"
              />
              {isAuthenticated ? (
                <CompactSelect
                  label="Status"
                  value={draftStatus}
                  onChange={setDraftStatus}
                  options={statusOptions}
                  allLabel="Status: All"
                />
              ) : null}
            </div>

            <div className="flex items-center gap-3 pt-1">
              <button
                type="button"
                onClick={() => {
                  setDraftExam("");
                  setDraftYear("");
                  setDraftTopic("");
                  setDraftDifficulty("");
                  setDraftStatus("");
                  onClearAll();
                  setSheetOpen(false);
                }}
                className="inline-flex min-h-11 flex-1 cursor-pointer items-center justify-center rounded-[var(--radius-control)] border border-border bg-bg text-sm font-medium text-text"
              >
                Clear all
              </button>
              <button
                type="button"
                onClick={handleApplySheet}
                className="inline-flex min-h-11 flex-1 cursor-pointer items-center justify-center rounded-[var(--radius-control)] bg-primary text-sm font-medium text-on-primary"
              >
                Apply filters
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}

