export interface BaseResponse<T> {
  success: boolean;
  message: string;
  data: T | null;
}

export interface ErrorDetail {
  code: string;
  message: string;
  details?: unknown;
}

export interface ErrorResponse {
  success: false;
  error: ErrorDetail;
  request_id: string | null;
}

export interface ExamTopicCount {
  slug: string;
  name: string;
  question_count: number;
}

export interface ExamOut {
  id: string;
  code: string;
  name: string;
  question_count: number;
  topics: ExamTopicCount[];
}

export interface ExamNotifyOut {
  status: "subscribed" | "already_subscribed";
}

export interface UserOut {
  id: string;
  full_name: string;
  email: string;
  role: "USER" | "ADMIN";
  country: string;
  preferred_exams: string[];
  is_active: boolean;
  created_at: string;
}

export interface GooglePrefill {
  email: string;
  first_name: string;
  middle_name: string | null;
  last_name: string;
}

export interface PaginationMeta {
  total: number;
  limit: number;
  offset: number;
  has_more: boolean;
}

export interface PaginatedResponse<T> {
  success: boolean;
  message: string;
  items: T[];
  meta: PaginationMeta;
}

export interface QuestionTopicOut {
  slug: string;
  name: string;
}

export type QuestionStatus =
  | "completed"
  | "wrong"
  | "bookmarked"
  | "uncompleted";

export type QuestionDifficulty = "easy" | "medium" | "hard";

export interface QuestionListItem {
  id: string;
  q_no: number;
  status: QuestionStatus;
  statement_md: string;
  exam: string | null;
  year: number | null;
  topics: QuestionTopicOut[];
  type: string;
  difficulty: QuestionDifficulty | null;
  marks: number;
  negative_marks: number;
}

export interface DifficultyProgress {
  solved: number;
  total: number;
}

export interface DashboardSummaryOut {
  total_questions: number;
  total_solved: number;
  solved_percentage: number;
  exams: string[];
  by_difficulty: {
    easy: DifficultyProgress;
    medium: DifficultyProgress;
    hard: DifficultyProgress;
  };
}

export interface ProfileOut {
  id: string;
  full_name: string;
  email: string;
  role: "USER" | "ADMIN";
  country: string;
  preferred_exams: string[];
  avatar_url: string | null;
  current_streak: number;
  created_at: string;
}

export interface QuestionOptionOut {
  label: string;
  text_md: string;
}

export interface QuestionAssetOut {
  id?: string;
  kind: string;
  url: string;
  alt_text: string | null;
  position: number;
}

export interface QuestionDetailOut {
  id: string;
  q_no: number;
  exam: string | null;
  year: number | null;
  section: string | null;
  type: string;
  difficulty: QuestionDifficulty | null;
  marks: number;
  negative_marks: number;
  key_status: string;
  statement_md: string;
  options: QuestionOptionOut[];
  assets: QuestionAssetOut[];
  topics: QuestionTopicOut[];
  is_bookmarked: boolean;
  prev_question_id: string | null;
  next_question_id: string | null;
}

export interface AttemptAnswerPayload {
  option?: string;
  options?: string[];
  value?: number;
}

export interface AttemptResultOut {
  id: string;
  question_id: string;
  answer: AttemptAnswerPayload;
  is_correct: boolean;
  marks_awarded: number;
  time_taken_sec: number | null;
  created_at: string;
  correct_answer: Record<string, unknown>;
  current_streak: number;
}

export interface HistoryAttemptOut {
  id: string;
  question_id: string;
  answer: AttemptAnswerPayload;
  is_correct: boolean;
  marks_awarded: number;
  time_taken_sec: number | null;
  created_at: string;
}

export interface BookmarkOut {
  question_id: string;
  bookmarked: boolean;
}

export interface CountStatsOut {
  exam: string | null;
  total_solved: number;
  total_questions: number;
  solved_percentage: number;
  accuracy: number;
  accuracy_delta: number | null;
  weekly_accuracy: number[];
  current_streak: number;
  longest_streak: number;
  avg_time_sec: number;
  avg_time_delta_sec: number | null;
}

export interface TopicStrengthItem {
  topic_id: string;
  slug: string;
  name: string;
  total_questions: number;
  questions_attempted: number;
  questions_solved: number;
  total_attempts: number;
  correct_attempts: number;
  has_enough_attempts: boolean;
  accuracy: number | null;
}

export interface RetryQuestionItem {
  id: string;
  q_no: number;
  statement_md: string;
  type: string;
  difficulty: QuestionDifficulty | null;
  exam: string | null;
  year: number | null;
  topic_name: string | null;
  topic_slug: string | null;
  total_attempts: number;
  wrong_attempts: number;
  success_rate: number;
  last_attempted_at: string;
}

export interface RetryListOut {
  total_wrong: number;
  items: RetryQuestionItem[];
}

export interface PaperProgressItem {
  paper: string;
  year: number;
  solved: number;
  total: number;
}

export interface DashboardProgressOut {
  exam: string | null;
  total_solved: number;
  total_questions: number;
  by_paper: PaperProgressItem[];
  by_difficulty: {
    easy: DifficultyProgress;
    medium: DifficultyProgress;
    hard: DifficultyProgress;
  };
}

export interface CalendarDayItem {
  date: string;
  count: number;
}

export interface CalendarOut {
  days: number;
  exam: string | null;
  total_solved_in_range: number;
  current_streak: number;
  items: CalendarDayItem[];
}

export interface RecentAttemptItem {
  id: string;
  question_id: string;
  q_no: number;
  statement_md: string;
  type: string;
  difficulty: QuestionDifficulty | null;
  exam: string | null;
  year: number | null;
  topic_name: string | null;
  answer: AttemptAnswerPayload;
  is_correct: boolean;
  marks_awarded: number;
  time_taken_sec: number | null;
  created_at: string;
}

export interface BookmarkListItem {
  id: string;
  q_no: number;
  statement_md: string;
  type: string;
  difficulty: QuestionDifficulty | null;
  marks: number;
  negative_marks: number;
  exam: string | null;
  year: number | null;
  topic_name: string | null;
  bookmarked_at: string;
}
