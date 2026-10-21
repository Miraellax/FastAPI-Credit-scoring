BEGIN;

CREATE TABLE IF NOT EXISTS alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade b38bae1b1d55 -> 4a6861a62593

CREATE TABLE flow_type (
    id SERIAL NOT NULL, 
    flow_type VARCHAR NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (id), 
    UNIQUE (flow_type)
);

CREATE TABLE product (
    id SERIAL NOT NULL, 
    name VARCHAR NOT NULL, 
    max_amount INTEGER NOT NULL, 
    term_days INTEGER NOT NULL, 
    flow_type_id INTEGER NOT NULL, 
    interest_rate_daily FLOAT NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (id), 
    UNIQUE (name), 
    FOREIGN KEY(flow_type_id) REFERENCES flow_type (id)
);

UPDATE alembic_version SET version_num='4a6861a62593' WHERE alembic_version.version_num = 'b38bae1b1d55';

INSERT INTO flow_type (id, flow_type) VALUES
    (1, 'Pioneer'),
    (2, 'Repeater');

INSERT INTO product ("name", max_amount, term_days, interest_rate_daily, flow_type_id) VALUES
    (
        'MicroLoan', 3000000, 30, 2.0, 1
    ),
    (
        'QuickMoney', 1500000, 15, 2.5, 1
    ),
    (
        'ConsumerLoan', 50000000, 90, 1.5, 1
    ),
    (
        'LoyaltyLoan', 50000, 60, 1.8, 2
    ),
    (
        'AdvantagePlus', 120000, 90, 1.6, 2
    ),
    (
        'PrimeCredit', 150000, 120, 1.4, 2
    );

COMMIT;

