import { ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";

import type { CountStatsOut, TopicStrengthItem } from "../../../types/api";

interface NextActionCardProps {
  exam: string;
  stats: CountStatsOut | null;
  weakestTopic: TopicStrengthItem | null;
  loading: boolean;
}

export function NextActionCard({
  exam,
  stats,
  weakestTopic,
  loading,
}: NextActionCardProps) {
  if (loading) {
    return (
      <div className="h-28 rounded-[var(--radius-card)] border border-border bg-surface p-6 motion-safe:animate-pulse" />
    );
  }

  const ctaTo = weakestTopic
    ? `/questions?exam=${exam}&topic=${weakestTopic.slug}`
    : `/questions?exam=${exam}`;

  const heading = weakestTopic
    ? `Focus on ${weakestTopic.name}`
    : "Your personalized dashboard";

  const description =
    weakestTopic && weakestTopic.accuracy !== null
      ? `Your weakest topic right now at ${weakestTopic.accuracy.toFixed(0)}% accuracy across ${weakestTopic.total_attempts} attempts.`
      : (stats?.total_solved ?? 0) > 0
        ? `You've solved ${stats?.total_solved} of ${stats?.total_questions} questions. Keep building consistency every day.`
        : "Pick a question to start tracking your accuracy, streaks, and weak topics.";

  return (
    <section className="flex flex-col justify-between gap-4 rounded-[var(--radius-card)] border border-border bg-surface p-6 md:flex-row md:items-center">
      <div className="flex flex-col gap-1">
        <h2 className="text-lg font-semibold tracking-tight text-text">
          {heading}
        </h2>
        <p className="max-w-2xl text-sm text-text-muted">{description}</p>
      </div>

      <Link
        to={ctaTo}
        className="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-[var(--radius-control)] bg-primary px-5 text-sm font-medium text-on-primary transition-opacity hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
      >
        <span>
          {weakestTopic ? "Practice this topic" : "Start practicing"}
        </span>
        <ArrowRight className="h-4 w-4" aria-hidden="true" />
      </Link>
    </section>
  );
}
