BEGIN;

CREATE TABLE IF NOT EXISTS alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade 4a6861a62593 -> bbe7da570bf3
ALTER TABLE client RENAME TO profile;

ALTER TABLE profile ALTER COLUMN phone TYPE varchar(255);

COMMIT;

