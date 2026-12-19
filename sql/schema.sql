DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS companies;
DROP TABLE IF EXISTS stages;

CREATE TABLE stages(
    stage_id SERIAL PRIMARY KEY,
    stage TEXT NOT NULL UNIQUE
);

CREATE TABLE companies(
    company_id SERIAL PRIMARY KEY,
    company_name TEXT NOT NULL,
    industry TEXT
);

CREATE UNIQUE INDEX companies_name_unique ON companies (LOWER(company_name));

CREATE TABLE applications(
    application_id SERIAL PRIMARY KEY,
    company_id INT NOT NULL REFERENCES companies (company_id) ON DELETE RESTRICT,
    stage_id INT NOT NULL REFERENCES stages (stage_id) ON DELETE RESTRICT,
    role TEXT NOT NULL,
    city TEXT,
    country TEXT,
    application_date DATE,
    deadline DATE,
    job_url TEXT
);

INSERT INTO stages (stage)
VALUES ('Interested'), ('Applied'), ('Online Assessment'), ('Video Interview'), ('Interview'),
       ('Assessment Centre'), ('Offer'), ('Accepted'), ('Rejected'), ('Withdrawn');