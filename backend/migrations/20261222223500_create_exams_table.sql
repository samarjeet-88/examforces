-- migrate:up
CREATE TABLE exams (
    id UUID PRIMARY KEY DEFAULT uuidv7(),
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO exams (code, name) VALUES
    ('GATE_DA', 'GATE Data Science and Artificial Intelligence'),
    ('GATE_CS', 'GATE Computer Science and Information Technology')
ON CONFLICT (code) DO NOTHING;

-- migrate:down
DROP TABLE IF EXISTS exams;

