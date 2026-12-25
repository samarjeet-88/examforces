import { MathMarkdown } from "../../components/ui/MathMarkdown";
import { ThemeToggle } from "../../components/ui/ThemeToggle";

const SAMPLE_MATCH_TABLE = `Match the items in Column 1 with the items in Column 2 in the following table:

| Column 1 | Column 2 |
| :--- | :--- |
| (p) Principal Component Analysis | (i) Discriminative Model |
| (q) Naïve Bayes Classification | (ii) Dimensionality Reduction |
| (r) Logistic Regression | (iii) Generative Model |`;

const SAMPLE_MATH_TABLE = `Table with inline LaTeX inside cells:

| Model | Formula | Score |
| :--- | :--- | :--- |
| Conditional | $P(A \\mid B) = \\frac{P(A \\cap B)}{P(B)}$ | $0.75$ |
| Norm | $\\lvert x \\rvert \\le 1$ | $1.0$ |
| Variance | $\\mathrm{Var}(X) = \\mathbb{E}[X^2] - (\\mathbb{E}[X])^2$ | $0.5$ |`;

export function RendererDevPage() {
  return (
    <div className="min-h-screen w-full bg-bg text-text">
      <header className="border-b border-border bg-bg">
        <div className="mx-auto flex min-h-14 max-w-[960px] items-center justify-between px-4 sm:px-6">
          <h1 className="text-base font-semibold">Renderer Preview</h1>
          <ThemeToggle />
        </div>
      </header>

      <main className="mx-auto flex max-w-[960px] flex-col gap-6 px-4 py-8 sm:px-6">
        <section className="rounded-[var(--radius-card)] border border-border bg-surface p-6">
          <h2 className="mb-4 text-sm font-semibold text-text-muted">
            GATE DA 2024 Q16 (displayed Q16 / paper Q18) — Match table
          </h2>
          <MathMarkdown content={SAMPLE_MATCH_TABLE} />
        </section>

        <section className="rounded-[var(--radius-card)] border border-border bg-surface p-6">
          <h2 className="mb-4 text-sm font-semibold text-text-muted">
            Markdown table with inline LaTeX cells
          </h2>
          <MathMarkdown content={SAMPLE_MATH_TABLE} />
        </section>
      </main>
    </div>
  );
}

