import { FilterBar } from "./components/FilterBar";
import { ProblemsNavbar } from "./components/ProblemsNavbar";
import { ProgressStatsCard } from "./components/ProgressStatsCard";
import { QuestionsTable } from "./components/QuestionsTable";
import { SubjectChipsRow } from "./components/SubjectChipsRow";
import { useProblemsPage } from "./hooks/useProblemsPage";

export function ProblemsPage() {
  const {
    user,
    avatarUrl,
    currentStreak,
    exams,
    activeExamObj,
    summary,
    items,
    total,
    totalPages,
    page,
    loading,
    error,
    searchInput,
    setSearchInput,
    filters,
    updateParam,
    removeExam,
    applyFilters,
    clearAllFilters,
  } = useProblemsPage();

  const bankTotal = activeExamObj?.question_count ?? total;
  const topics = activeExamObj?.topics ?? [];

  return (
    <div className="min-h-screen w-full bg-bg text-text">
      <ProblemsNavbar
        user={user}
        avatarUrl={avatarUrl}
        currentStreak={currentStreak}
      />

      <main className="mx-auto flex max-w-[1280px] flex-col gap-5 px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
        <header className="flex flex-col gap-1.5">
          <div className="flex flex-wrap items-center gap-2.5">
            <h1 className="text-2xl font-semibold tracking-tight text-text sm:text-3xl">
              Question Bank
            </h1>
            <span className="rounded-[var(--radius-badge)] border border-primary bg-primary-subtle px-2 py-0.5 font-mono text-xs font-medium text-primary-text tabular-nums">
              {bankTotal} PYQs
            </span>
          </div>
          <p className="text-sm text-text-muted">
            Previous-year questions organized by syllabus topic and exam
            weightage.
          </p>
        </header>

        <div className="flex flex-col-reverse gap-5 lg:flex-row lg:items-start lg:gap-6">
          <div className="flex min-w-0 flex-1 flex-col gap-4">
            <FilterBar
              searchInput={searchInput}
              onSearchChange={setSearchInput}
              filters={filters}
              isAuthenticated={Boolean(user)}
              exams={exams}
              topics={topics}
              showingCount={items.length}
              totalMatching={total}
              onUpdateParam={updateParam}
              onRemoveExam={removeExam}
              onApplyFilters={applyFilters}
              onClearAll={clearAllFilters}
            />

            <QuestionsTable
              items={items}
              loading={loading}
              error={error}
              page={page}
              totalPages={totalPages}
              total={total}
              onPageChange={(nextPage) => {
                updateParam(
                  "page",
                  nextPage > 1 ? String(nextPage) : undefined,
                );
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
            />
          </div>

          <aside className="flex w-full shrink-0 flex-col gap-4 lg:sticky lg:top-20 lg:w-72 xl:w-80">
            {user && summary ? <ProgressStatsCard summary={summary} /> : null}
            <SubjectChipsRow
              topics={topics}
              selectedTopic={filters.topic}
              totalQuestions={bankTotal}
              onSelect={(slug) => updateParam("topic", slug)}
            />
          </aside>
        </div>
      </main>
    </div>
  );
}
