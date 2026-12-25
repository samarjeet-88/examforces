-- migrate:up
ALTER TABLE users
ADD COLUMN IF NOT EXISTS avatar_storage_key TEXT;

-- migrate:down
ALTER TABLE users DROP COLUMN IF EXISTS avatar_storage_key;

