BEGIN;

CREATE TABLE IF NOT EXISTS schema_migrations (
    version VARCHAR(20) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    checksum CHAR(64) NOT NULL,
    applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

ALTER TABLE users
    ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT true,
    ADD COLUMN IF NOT EXISTS last_login_at TIMESTAMPTZ;

ALTER TABLE cafes
    ADD COLUMN IF NOT EXISTS updated_by UUID
        REFERENCES users(user_id) ON DELETE SET NULL;

DO $$
DECLARE
    constraint_name TEXT;
BEGIN
    SELECT conname INTO constraint_name
    FROM pg_constraint
    WHERE conrelid = 'cafes'::regclass
      AND contype = 'c'
      AND pg_get_constraintdef(oid) LIKE '%status%';
    IF constraint_name IS NOT NULL THEN
        EXECUTE format('ALTER TABLE cafes DROP CONSTRAINT %I', constraint_name);
    END IF;
END $$;

UPDATE cafes SET status = 'hidden' WHERE status = 'inactive';

ALTER TABLE cafes
    ADD CONSTRAINT cafes_status_check
    CHECK (status IN ('draft', 'active', 'hidden', 'closed'));

DO $$
DECLARE
    constraint_name TEXT;
BEGIN
    SELECT conname INTO constraint_name
    FROM pg_constraint
    WHERE conrelid = 'cafe_vibe_scores'::regclass
      AND contype = 'c'
      AND pg_get_constraintdef(oid) LIKE '%source%';
    IF constraint_name IS NOT NULL THEN
        EXECUTE format(
            'ALTER TABLE cafe_vibe_scores DROP CONSTRAINT %I',
            constraint_name
        );
    END IF;
END $$;

ALTER TABLE cafe_vibe_scores
    ADD CONSTRAINT cafe_vibe_scores_source_check
    CHECK (source IN ('editorial', 'community', 'model', 'admin'));

CREATE TABLE IF NOT EXISTS admin_audit_log (
    audit_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_id UUID NOT NULL REFERENCES users(user_id) ON DELETE RESTRICT,
    action VARCHAR(30) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id UUID NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_admin_audit_created
    ON admin_audit_log (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_admin_audit_entity
    ON admin_audit_log (entity_type, entity_id);

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS trigger AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS users_set_updated_at ON users;
CREATE TRIGGER users_set_updated_at
BEFORE UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

DROP TRIGGER IF EXISTS cafes_set_updated_at ON cafes;
CREATE TRIGGER cafes_set_updated_at
BEFORE UPDATE ON cafes
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

COMMIT;
