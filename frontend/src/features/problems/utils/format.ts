export function formatMarks(marks: number, negativeMarks: number): string {
  const pos = Number.isInteger(marks) ? String(marks) : marks.toFixed(2);
  const neg =
    negativeMarks === 0
      ? "0"
      : `-${Number.isInteger(negativeMarks) ? String(negativeMarks) : negativeMarks.toFixed(2)}`;
  return `+${pos} / ${neg}`;
}

export function formatQuestionPreview(statementMd: string): string {
  return statementMd
    .replace(/\$\$?/g, "")
    .replace(/\\text\{([^}]*)\}/g, "$1")
    .replace(/\\[a-zA-Z]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

