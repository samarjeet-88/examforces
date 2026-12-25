-- migrate:up
CREATE TABLE IF NOT EXISTS user_streaks (
    user_id           UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    current_streak    INT  NOT NULL DEFAULT 0,
    longest_streak    INT  NOT NULL DEFAULT 0,
    last_active_day   DATE,
    streak_started_on DATE,
    longest_ended_on  DATE,
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

WITH active_days AS (
    SELECT DISTINCT user_id, (created_at AT TIME ZONE 'UTC')::date AS day
    FROM attempts
),
islands AS (
    SELECT
        user_id,
        day,
        day - (ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY day))::int AS grp
    FROM active_days
),
streaks AS (
    SELECT
        user_id,
        MIN(day) AS start_day,
        MAX(day) AS end_day,
        COUNT(*)::int AS streak_len
    FROM islands
    GROUP BY user_id, grp
),
latest AS (
    SELECT DISTINCT ON (user_id)
        user_id,
        start_day,
        end_day,
        streak_len
    FROM streaks
    ORDER BY user_id, end_day DESC
),
longest AS (
    SELECT DISTINCT ON (user_id)
        user_id,
        end_day AS longest_ended_on,
        streak_len AS longest_streak
    FROM streaks
    ORDER BY user_id, streak_len DESC, end_day DESC
)
INSERT INTO user_streaks (
    user_id,
    current_streak,
    longest_streak,
    last_active_day,
    streak_started_on,
    longest_ended_on
)
SELECT
    l.user_id,
    CASE
        WHEN l.end_day >= (now() AT TIME ZONE 'UTC')::date - 1 THEN l.streak_len
        ELSE 0
    END,
    lg.longest_streak,
    l.end_day,
    l.start_day,
    lg.longest_ended_on
FROM latest l
JOIN longest lg ON lg.user_id = l.user_id
ON CONFLICT (user_id) DO NOTHING;

-- migrate:down
DROP TABLE IF EXISTS user_streaks;

