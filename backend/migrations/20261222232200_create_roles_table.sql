-- migrate:up
CREATE TABLE roles (
    id UUID PRIMARY KEY DEFAULT uuidv7(),
    name TEXT NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO roles (name) VALUES
    ('USER'),
    ('ADMIN')
ON CONFLICT (name) DO NOTHING;

ALTER TABLE users ADD COLUMN role_id UUID REFERENCES roles(id);

UPDATE users
SET role_id = (SELECT id FROM roles WHERE name = 'USER')
WHERE role_id IS NULL;

ALTER TABLE users ALTER COLUMN role_id SET NOT NULL;

CREATE INDEX idx_users_role_id ON users (role_id);

-- migrate:down
DROP INDEX IF EXISTS idx_users_role_id;
ALTER TABLE users DROP COLUMN IF EXISTS role_id;
DROP TABLE IF EXISTS roles;

