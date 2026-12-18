-- Hash SHA-256 del PDF de cada candidato para no permitir CVs repetidos por usuario.
-- Ejecutar despues de 001_tables.sql (es idempotente).
ALTER TABLE candidates ADD COLUMN IF NOT EXISTS file_hash CHAR(64);

CREATE UNIQUE INDEX IF NOT EXISTS candidates_user_file_hash_key
	ON candidates (user_id, file_hash);
