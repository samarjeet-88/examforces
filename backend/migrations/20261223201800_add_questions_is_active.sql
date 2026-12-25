-- migrate:up
ALTER TABLE questions
ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE;

CREATE INDEX IF NOT EXISTS idx_questions_is_active ON questions (is_active);

-- migrate:down
DROP INDEX IF EXISTS idx_questions_is_active;
ALTER TABLE questions DROP COLUMN IF EXISTS is_active;

