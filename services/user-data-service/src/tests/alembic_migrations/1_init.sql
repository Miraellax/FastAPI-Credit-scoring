BEGIN;

CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> b38bae1b1d55

CREATE TABLE employment_type (
    id SERIAL NOT NULL, 
    employment_type VARCHAR NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (employment_type), 
    UNIQUE (id)
);

CREATE TABLE client (
    id SERIAL NOT NULL, 
    phone BIGINT NOT NULL, 
    age INTEGER NOT NULL, 
    monthly_income INTEGER NOT NULL, 
    employment_type_id INTEGER NOT NULL, 
    has_property BOOLEAN NOT NULL, 
    PRIMARY KEY (id), 
    FOREIGN KEY(employment_type_id) REFERENCES employment_type (id), 
    UNIQUE (id), 
    UNIQUE (phone)
);

ALTER TABLE client ADD CONSTRAINT char_length_11 CHECK (CHAR_LENGTH(phone::TEXT) = 11);

ALTER TABLE client ADD CONSTRAINT first_digit_7 CHECK (LEFT(phone::text, 1) = '7');

ALTER TABLE client ADD CONSTRAINT age_between_1_and_119 CHECK (age > 0 AND age < 120);

ALTER TABLE client ADD CONSTRAINT monthly_income_positive CHECK (monthly_income > 0);

CREATE TABLE history (
    loan_id VARCHAR NOT NULL, 
    owner_id INTEGER NOT NULL, 
    product_name VARCHAR NOT NULL, 
    amount INTEGER NOT NULL, 
    issue_date TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
    term_days INTEGER NOT NULL, 
    status BOOLEAN NOT NULL, 
    close_date TIMESTAMP WITHOUT TIME ZONE, 
    PRIMARY KEY (loan_id), 
    FOREIGN KEY(owner_id) REFERENCES client (id), 
    UNIQUE (loan_id)
);

ALTER TABLE history ADD CONSTRAINT amount_positive CHECK (amount > 0);

INSERT INTO employment_type (id, employment_type) VALUES
    (1, 'Unemployed'),
    (2, 'Freelance'),
    (3, 'Full_time');

INSERT INTO alembic_version (version_num) VALUES ('b38bae1b1d55') RETURNING alembic_version.version_num;

COMMIT;

