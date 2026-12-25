-- migrate:up
CREATE OR REPLACE FUNCTION uuidv7() RETURNS uuid
AS $$
DECLARE
    unix_ts_ms bytea;
    uuid_bytes bytea;
BEGIN
    unix_ts_ms := substring(int8send(floor(extract(epoch FROM clock_timestamp()) * 1000)::bigint) FROM 3);
    uuid_bytes := uuid_send(gen_random_uuid());
    uuid_bytes := overlay(uuid_bytes PLACING unix_ts_ms FROM 1 FOR 6);
    uuid_bytes := set_byte(uuid_bytes, 6, (get_byte(uuid_bytes, 6) & 15) | 112);
    uuid_bytes := set_byte(uuid_bytes, 8, (get_byte(uuid_bytes, 8) & 63) | 128);
    RETURN encode(uuid_bytes, 'hex')::uuid;
END
$$ LANGUAGE plpgsql VOLATILE;

DROP TABLE IF EXISTS extraction_candidates;
DROP TABLE IF EXISTS question_assets;
DROP TABLE IF EXISTS question_embeddings;
DROP TABLE IF EXISTS question_topics;
DROP TABLE IF EXISTS options;
DROP TABLE IF EXISTS question_appearances;
DROP TABLE IF EXISTS questions;
DROP TABLE IF EXISTS topics;
DROP TABLE IF EXISTS exam_papers;
DROP TABLE IF EXISTS sources;

CREATE TABLE sources (
    id UUID PRIMARY KEY DEFAULT uuidv7(),
    name TEXT NOT NULL UNIQUE,
    url TEXT,
    license TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE exam_papers (
    id UUID PRIMARY KEY DEFAULT uuidv7(),
    source_id UUID REFERENCES sources(id),
    exam TEXT NOT NULL,
    paper TEXT NOT NULL,
    year INT NOT NULL CHECK (year >= 1980 AND year <= 2100),
    set_no INT,
    exam_date DATE,
    total_marks NUMERIC(6, 2),
    total_questions INT,
    pdf_storage_key TEXT,
    answer_key_storage_key TEXT,
    storage_provider TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE NULLS NOT DISTINCT (exam, paper, year, set_no)
);

CREATE TABLE topics (
    id UUID PRIMARY KEY DEFAULT uuidv7(),
    exam TEXT NOT NULL,
    name TEXT NOT NULL,
    slug TEXT NOT NULL,
    parent_id UUID REFERENCES topics(id) ON DELETE SET NULL,
    UNIQUE NULLS NOT DISTINCT (exam, parent_id, slug)
);

CREATE TABLE questions (
    id UUID PRIMARY KEY DEFAULT uuidv7(),
    source_id UUID REFERENCES sources(id),
    paper_id UUID REFERENCES exam_papers(id),
    question_number INT,
    section TEXT,
    type TEXT NOT NULL CHECK (type IN ('MCQ', 'MSQ', 'NAT', 'TITA')),
    marks NUMERIC(5, 2) NOT NULL CHECK (marks >= 0),
    negative_marks NUMERIC(5, 2) NOT NULL DEFAULT 0 CHECK (negative_marks >= 0),
    statement_md TEXT NOT NULL,
    nat_min NUMERIC,
    nat_max NUMERIC,
    solution_md TEXT,
    difficulty TEXT CHECK (difficulty IN ('easy', 'medium', 'hard')),
    difficulty_source TEXT CHECK (difficulty_source IN ('llm', 'manual', 'user_stats')),
    review_status TEXT NOT NULL DEFAULT 'pending'
        CHECK (review_status IN ('pending', 'approved', 'rejected')),
    key_status TEXT NOT NULL DEFAULT 'normal'
        CHECK (key_status IN ('normal', 'dropped', 'marks_to_all')),
    text_hash TEXT NOT NULL UNIQUE,
    content_hash TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (
        (nat_min IS NULL AND nat_max IS NULL)
        OR (nat_min IS NOT NULL AND nat_max IS NOT NULL AND nat_min <= nat_max)
    ),
    UNIQUE (paper_id, question_number)
);

CREATE INDEX idx_questions_review_status ON questions (review_status);
CREATE INDEX idx_questions_paper_id ON questions (paper_id);
CREATE INDEX idx_questions_type_difficulty ON questions (type, difficulty);

CREATE TABLE question_appearances (
    question_id UUID NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    paper_id UUID NOT NULL REFERENCES exam_papers(id) ON DELETE CASCADE,
    question_number INT NOT NULL,
    section TEXT,
    marks NUMERIC(5, 2) NOT NULL CHECK (marks >= 0),
    negative_marks NUMERIC(5, 2) NOT NULL DEFAULT 0 CHECK (negative_marks >= 0),
    key_status TEXT NOT NULL DEFAULT 'normal'
        CHECK (key_status IN ('normal', 'dropped', 'marks_to_all')),
    PRIMARY KEY (question_id, paper_id),
    UNIQUE (paper_id, question_number)
);

CREATE TABLE options (
    id UUID PRIMARY KEY DEFAULT uuidv7(),
    question_id UUID NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    label TEXT NOT NULL,
    text_md TEXT NOT NULL,
    is_correct BOOLEAN NOT NULL DEFAULT FALSE,
    UNIQUE (question_id, label)
);

CREATE TABLE question_topics (
    question_id UUID NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    topic_id UUID NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    PRIMARY KEY (question_id, topic_id)
);

CREATE TABLE question_embeddings (
    question_id UUID PRIMARY KEY REFERENCES questions(id) ON DELETE CASCADE,
    model TEXT NOT NULL,
    embedding vector(768) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE question_assets (
    id UUID PRIMARY KEY DEFAULT uuidv7(),
    question_id UUID NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    kind TEXT NOT NULL CHECK (kind IN ('figure', 'source_crop', 'option_image')),
    storage_provider TEXT NOT NULL,
    storage_key TEXT NOT NULL,
    mime_type TEXT NOT NULL DEFAULT 'image/png',
    alt_text TEXT,
    width INT,
    height INT,
    position INT NOT NULL DEFAULT 0,
    sha256 TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (question_id, kind, position)
);

CREATE TABLE extraction_candidates (
    id UUID PRIMARY KEY DEFAULT uuidv7(),
    paper_id UUID NOT NULL REFERENCES exam_papers(id) ON DELETE CASCADE,
    question_number INT NOT NULL,
    source_crop_key TEXT,
    model_name TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    raw_json JSONB NOT NULL,
    validation_status TEXT NOT NULL CHECK (validation_status IN ('valid', 'invalid')),
    validation_errors JSONB NOT NULL DEFAULT '[]'::jsonb,
    transcription_notes JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (paper_id, question_number, model_name, prompt_version)
);

-- migrate:down
DROP TABLE IF EXISTS extraction_candidates;
DROP TABLE IF EXISTS question_assets;
DROP TABLE IF EXISTS question_embeddings;
DROP TABLE IF EXISTS question_topics;
DROP TABLE IF EXISTS options;
DROP TABLE IF EXISTS question_appearances;
DROP TABLE IF EXISTS questions;
DROP TABLE IF EXISTS topics;
DROP TABLE IF EXISTS exam_papers;
DROP TABLE IF EXISTS sources;
DROP FUNCTION IF EXISTS uuidv7();

