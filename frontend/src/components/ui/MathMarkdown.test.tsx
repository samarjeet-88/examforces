import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { QuestionRenderer } from "./MathMarkdown";

afterEach(() => {
  cleanup();
});

describe("QuestionRenderer", () => {
  it("renders a GFM markdown table with one header row, three body rows, and inline LaTeX", () => {
    const markdown = `Match the items in Column 1 with the items in Column 2 in the following table:

| Column 1 | Column 2 |
| :--- | :--- |
| (p) Principal Component Analysis | (i) $\\lvert x \\rvert$ |
| (q) Naïve Bayes Classification | (ii) $P(A \\mid B)$ |
| (r) Logistic Regression | (iii) Generative Model |`;

    const { container } = render(<QuestionRenderer content={markdown} />);

    const table = screen.getByRole("table");
    expect(table).toBeTruthy();

    const headerRows = table.querySelectorAll("thead tr");
    const bodyRows = table.querySelectorAll("tbody tr");
    expect(headerRows).toHaveLength(1);
    expect(bodyRows).toHaveLength(3);

    const katexNodes = container.querySelectorAll(".katex");
    expect(katexNodes.length).toBeGreaterThanOrEqual(2);
  });
});

