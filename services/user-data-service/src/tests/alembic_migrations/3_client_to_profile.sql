BEGIN;

CREATE TABLE IF NOT EXISTS alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade 4a6861a62593 -> bbe7da570bf3
UPDATE alembic_version SET version_num='bbe7da570bf3' WHERE alembic_version.version_num = '4a6861a62593';

ALTER TABLE client RENAME TO profile;

ALTER TABLE profile ALTER COLUMN phone TYPE varchar(255);

COMMIT;

