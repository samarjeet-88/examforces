export interface StudyDeskOption {
  label: string;
  text: string;
  isCorrect: boolean;
}

export interface StudyDeskHistoryEntry {
  attempt: number;
  selected: string;
  correct: boolean;
  time: string;
  when: string;
}

export interface StudyDeskQuestion {
  id: string;
  urlSlug: string;
  breadcrumb: string;
  meta: string;
  title: string;
  difficulty: string;
  marks: string;
  type: string;
  prompt: string;
  formula: string;
  options: StudyDeskOption[];
  solution: string[];
  history: StudyDeskHistoryEntry[];
}

export const STUDY_DESK_QUESTION: StudyDeskQuestion = {
  id: "01a29d50-02a5-74a9-af02-d9e40088c798",
  urlSlug: "app.examforces.in/problems/da-2026-22",
  breadcrumb: "Problems › Linear Algebra › Question 22",
  meta: "GATE DA · 2026 · Q.22",
  title: "Intersection of a ball and subspace",
  difficulty: "Medium",
  marks: "1 mark",
  type: "MCQ",
  prompt:
    "Consider S₁ = {x = (x₁, x₂, x₃)ᵀ ∈ ℝ³ | xᵀx ≤ 16}. Let S₂ be a two-dimensional subspace of ℝ³. Which of the following gives the area of S₁ ∩ S₂?",
  formula: "S₁ ∩ S₂ = { x ∈ S₂ : ‖x‖ ≤ 4 }",
  options: [
    { label: "A", text: "16π", isCorrect: true },
    { label: "B", text: "4π", isCorrect: false },
    { label: "C", text: "4π²", isCorrect: false },
    { label: "D", text: "16π²", isCorrect: false },
  ],
  solution: [
    "S₁ represents a solid ball in ℝ³ centered at the origin with radius r = √16 = 4.",
    "S₂ is a 2-dimensional subspace of ℝ³, which is a plane passing through the origin.",
    "Their intersection S₁ ∩ S₂ is a disk in S₂ with radius r = 4, so its area is πr² = π(4)² = 16π.",
  ],
  history: [
    {
      attempt: 3,
      selected: "A",
      correct: true,
      time: "00:42",
      when: "Today",
    },
    {
      attempt: 2,
      selected: "B",
      correct: false,
      time: "01:08",
      when: "3 days ago",
    },
    {
      attempt: 1,
      selected: "D",
      correct: false,
      time: "01:35",
      when: "1 week ago",
    },
  ],
};

export interface FallbackSubject {
  slug: string;
  name: string;
}

export const FALLBACK_GATE_DA_SUBJECTS: FallbackSubject[] = [
  { slug: "prob", name: "Probability and Statistics" },
  { slug: "dsa", name: "Programming, Data Structures and Algorithms" },
  { slug: "db", name: "Database Management and Warehousing" },
  { slug: "ml", name: "Machine Learning" },
  { slug: "ga", name: "General Aptitude" },
  { slug: "la", name: "Linear Algebra" },
  { slug: "ai", name: "Artificial Intelligence" },
  { slug: "calc", name: "Calculus and Optimization" },
];

export interface ComingSoonExam {
  code: string;
  name: string;
}

export const COMING_SOON_EXAMS: ComingSoonExam[] = [
  { code: "GATE_CSE", name: "GATE CSE" },
  { code: "GATE_EC", name: "GATE EC" },
  { code: "JEE_ADVANCED", name: "JEE Advanced" },
  { code: "OTHER", name: "Other" },
];

export interface FaqItem {
  question: string;
  answer: string;
  defaultOpen?: boolean;
}

export const FAQ_ITEMS: FaqItem[] = [
  {
    question: "Is Examforces free?",
    answer:
      "Yes. Everything on the site is free during early access. If that ever changes, we'll announce it well before it does.",
    defaultOpen: true,
  },
  {
    question: "Do I need an account?",
    answer:
      "Not to read questions or try them. You need one to submit an answer, so your attempts, time and results are saved to your dashboard.",
  },
  {
    question: "Where do the questions come from?",
    answer:
      "From previous-year papers published by the exam's organizing body. Each answer follows that exam's official answer key.",
  },
  {
    question: "Is Examforces affiliated with the exams?",
    answer:
      "No. We're an independent practice site, not affiliated with GATE, its organizing institutes, or any other exam body we cover.",
  },
];

