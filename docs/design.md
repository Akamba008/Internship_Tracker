# Internship Tracker v2 – Database Design

## Tables

### companies
| Column        | Type    | Constraints                                   |
|---------------|---------|-----------------------------------------------|
| company_id    | SERIAL  | PRIMARY KEY                                   |
| company_name  | TEXT    | NOT NULL, unique (case-insensitive, via index)|
| industry      | TEXT    | nullable                                      |

### stages
| Column    | Type    | Constraints        |
|-----------|---------|--------------------|
| stage_id  | SERIAL  | PRIMARY KEY        |
| stage     | TEXT    | NOT NULL, UNIQUE   |

Stages: Interested, Applied, Online Assessment, Video Interview, Interview,
Assessment Centre, Offer, Accepted, Rejected, Withdrawn

### applications
| Column            | Type    | Constraints                                        |
|-------------------|---------|----------------------------------------------------|
| application_id    | SERIAL  | PRIMARY KEY                                        |
| company_id        | INT     | NOT NULL, FK → companies, ON DELETE RESTRICT       |
| stage_id          | INT     | NOT NULL, FK → stages, ON DELETE RESTRICT          |
| role              | TEXT    | NOT NULL                                           |
| city              | TEXT    | nullable                                           |
| country           | TEXT    | nullable                                           |
| application_date  | DATE    | nullable                                           |
| deadline          | DATE    | nullable                                           |
| job_url           | TEXT    | nullable                                           |

## Relationships
- One company → many applications (FK `company_id` on applications).
- One stage → many applications (FK `stage_id` on applications).

## Design decisions
- **Companies in their own table:** in v1 the company name was repeated for every
  application, which wastes space and causes inconsistencies ("Google" vs "google").
  Storing each company once (normalisation, 3NF) fixes this.
- **Surrogate IDs instead of names as keys:** company names can change and aren't
  guaranteed unique, so each table uses an auto-generated ID as its primary key.
- **SERIAL for IDs:** simple auto-incrementing keys. (GENERATED ALWAYS AS IDENTITY
  is the newer SQL-standard alternative.)
- **Case-insensitive unique company names:** enforced with a unique index on
  LOWER(company_name), so "Google" and "google" can't both exist, while the
  original spelling is still stored.
- **Stages as a lookup table (not free text, CHECK or ENUM):** the database rejects
  invalid stages, the UI dropdown can read the options straight from the database
  (single source of truth), stages can be added or renamed by changing a row, and it
  gives a clean foreign key for a future stage-history table.
- **No fixed stage order:** companies run their processes in different orders, so
  the design doesn't assume a sequence.
- **Role on the application, not the company:** I can apply to the same company for
  different roles.
- **Location (city, country) on the application:** the same company can have several
  offices. A separate locations table would add complexity a personal tracker doesn't need.
- **Nullable industry:** the AI feature may not always find it in a job advert.
- **Nullable application_date:** applications in the "Interested" stage haven't been
  submitted yet.
- **ON DELETE RESTRICT:** deleting a company or stage that still has applications is
  blocked, so that existing applications aren't lost.
- **Database constraints as well as UI validation:** the dropdown helps users, but
  constraints protect the data whatever the source (UI, AI feature, direct SQL) –
  defence in depth.

## Future improvements
- **Salary:** amount (NUMERIC) + currency (ISO code), distinguishing unpaid from unknown.
- **Stage history:** a `stage_history` table to record each application's actual path
  and dates.
- **Skills:** a `skills` table + `application_skills` junction table (many-to-many),
  needed for the AI job-advert feature.