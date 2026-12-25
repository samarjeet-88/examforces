-- migrate:up
CREATE TABLE attempts (
    id              UUID PRIMARY KEY DEFAULT uuidv7(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    question_id     UUID NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    answer          JSONB NOT NULL,
    is_correct      BOOLEAN NOT NULL,
    marks_awarded   NUMERIC(4, 2) NOT NULL,
    time_taken_sec  INT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX attempts_user_question_idx ON attempts (user_id, question_id);
CREATE INDEX attempts_user_created_idx ON attempts (user_id, created_at DESC);

CREATE TABLE bookmarks (
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    question_id UUID NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, question_id)
);

CREATE INDEX bookmarks_user_created_idx ON bookmarks (user_id, created_at DESC);

-- migrate:down
DROP TABLE IF EXISTS bookmarks;
DROP TABLE IF EXISTS attempts;

