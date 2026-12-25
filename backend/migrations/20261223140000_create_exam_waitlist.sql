-- migrate:up
CREATE TABLE exam_waitlist (
    id UUID PRIMARY KEY DEFAULT uuidv7(),
    exam_code TEXT NOT NULL,
    email TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (exam_code, email)
);

-- migrate:down
DROP TABLE IF EXISTS exam_waitlist;

