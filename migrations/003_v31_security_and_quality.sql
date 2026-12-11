-- TLU SmartBook Studio V3.1 Security, Access Control, Immutability & Quality Upgrade
-- Safe idempotent migration matching services/api/app/database.py _ensure_v31_schema()

ALTER TABLE book_versions ADD COLUMN IF NOT EXISTS parent_version_id VARCHAR(64);
ALTER TABLE book_versions ADD COLUMN IF NOT EXISTS rollback_from_version_id VARCHAR(64);
ALTER TABLE book_versions ADD COLUMN IF NOT EXISTS storage_dir VARCHAR(512);
ALTER TABLE book_versions ADD COLUMN IF NOT EXISTS source_bundle_sha256 VARCHAR(128);

ALTER TABLE resources ADD COLUMN IF NOT EXISTS book_id VARCHAR(64);
ALTER TABLE resources ADD COLUMN IF NOT EXISTS access_scope VARCHAR(32) NOT NULL DEFAULT 'authenticated';

ALTER TABLE simulations ADD COLUMN IF NOT EXISTS access_scope VARCHAR(32) NOT NULL DEFAULT 'authenticated';
