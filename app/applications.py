from app.db import get_connection

BASE_QUERY = ("SELECT a.application_id, c.company_name, c.industry, a.role, s.stage, a.application_date, a.deadline, "
          "a.city, a.country, a.job_url "
          "FROM applications a "
          "INNER JOIN stages s ON a.stage_id = s.stage_id "
          "INNER JOIN companies c ON a.company_id = c.company_id ")
_NOT_GIVEN = object()


def add_application(company_name, role, stage, city=None, country=None, application_date=None, deadline=None,
                    job_url=None, industry=None):
    conn = get_connection()
    company_name = company_name.strip()

    with conn.transaction():
        company_row = conn.execute("SELECT company_id FROM companies "
                                   "WHERE LOWER(company_name) = LOWER(%s)",
                            (company_name,)).fetchone()
        if company_row is None:
            company_id = conn.execute("INSERT INTO companies (company_name, industry) "
                                      "VALUES (%s, %s) RETURNING company_id" ,
                         (company_name,industry)).fetchone()["company_id"]
        else:
            company_id = company_row["company_id"]

        stage_row = conn.execute("SELECT stage_id FROM stages "
                                 "WHERE stage = %s", (stage,)).fetchone()
        if stage_row is None:
            raise ValueError (f"Unknown Stage {stage}")
        else:
            stage_id = stage_row["stage_id"]

        application_id = conn.execute("INSERT INTO applications (company_id, stage_id, role, city, country, "
                                      "application_date, deadline, job_url) VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "
                                      "RETURNING application_id",
                     (company_id, stage_id, role, city, country, application_date, deadline, job_url)).fetchone()["application_id"]

    return application_id


def view_applications():
    conn = get_connection()
    applications = conn.execute(BASE_QUERY +
                 "ORDER BY a.application_id DESC").fetchall()
    return applications


def delete_application(application_id):
    conn = get_connection()
    with conn.transaction():
        cur = conn.execute("DELETE FROM applications WHERE application_id = %s", (application_id,))

    return cur.rowcount == 1

def search_applications(company = None, role = None, stage = None, country = None):
    conn = get_connection()
    sql = BASE_QUERY
    conditions = []
    params = []

    if company:
        conditions.append("c.company_name ILIKE %s")
        params.append(f"%{company}%")

    if role:
        conditions.append("a.role ILIKE %s")
        params.append(f"%{role}%")

    if stage:
        conditions.append("s.stage ILIKE %s")
        params.append(stage)

    if country:
        conditions.append("a.country ILIKE %s")
        params.append(f"%{country}%")

    if conditions:
        sql += "WHERE " + " AND ".join(conditions) + " "

    sql += "ORDER BY a.application_id DESC"

    results = conn.execute(sql, params).fetchall()
    return results

def update_application(application_id, company = _NOT_GIVEN, stage = _NOT_GIVEN,
                       country = _NOT_GIVEN, role= _NOT_GIVEN, city = _NOT_GIVEN,
                       application_date = _NOT_GIVEN, deadline = _NOT_GIVEN,
                       job_url = _NOT_GIVEN):
    conn = get_connection()
    sets = []
    params = []
    if city is not _NOT_GIVEN:
        sets.append("city = %s")
        params.append(city)

    if country is not _NOT_GIVEN:
        sets.append("country = %s")
        params.append(country)

    if application_date is not _NOT_GIVEN:
        sets.append("application_date = %s")
        params.append(application_date)

    if job_url is not _NOT_GIVEN:
        sets.append("job_url = %s")
        params.append(job_url)

    if deadline is not _NOT_GIVEN:
        sets.append("deadline = %s")
        params.append(deadline)

    if role is None:
        raise ValueError("Role can not be null.")
    elif role is not _NOT_GIVEN:
        sets.append("role = %s")
        params.append(role)

    if not sets and stage is _NOT_GIVEN and company is _NOT_GIVEN:
        return False

    with (conn.transaction()):
        if stage is not _NOT_GIVEN:
            if stage is None:
                raise ValueError("Stage can not be null.")
            else:
                stage_row = conn.execute("SELECT stage_id FROM stages WHERE stage = %s", (stage,)).fetchone()
                if stage_row is not None:
                    stage_id = stage_row["stage_id"]
                    sets.append("stage_id = %s")
                    params.append(stage_id)
                else:
                    raise ValueError (f"Unknown stage: {stage}")

        if company is not _NOT_GIVEN:
            if company is None:
                raise ValueError ("Company can not be null.")
            else:
                company = company.strip()
                company_row = conn.execute("SELECT company_id FROM companies WHERE LOWER(company_name) = LOWER(%s)", (company,)
                                           ).fetchone()
                if company_row is not None:
                    company_id = company_row["company_id"]
                else:
                    company_row = conn.execute("INSERT INTO companies (company_name) VALUES (%s) RETURNING company_id",
                                               (company,)).fetchone()
                    company_id = company_row["company_id"]
                sets.append("company_id = %s")
                params.append(company_id)

        params.append(application_id)

        sql = "UPDATE applications SET " + ", ".join(sets) + " " + "WHERE application_id = %s"
        cur = conn.execute(sql, params)

    return cur.rowcount > 0


if __name__ == "__main__":
    # ---------- SETUP (reset DB, so IDs start at 1) ----------
    print("Setup:", add_application("Google", "SWE Placement", "Applied",
                                     city="London", country="UK"))           # 1
    print("Setup:", add_application("Holiday Extras", "Software Engineer", "Interested",
                                     city="Folkestone", country="UK"))       # 2

    def show_app(app_id):
        row = next((r for r in view_applications() if r["application_id"] == app_id), None)
        print("   ", row and f"{row['company_name']} | {row['role']} | {row['stage']} | "
                                f"{row['city']} | deadline={row['deadline']}")

    # ---------- NORMAL CASES ----------
    print("1. One simple field:", update_application(1, city="Manchester"))       # True
    show_app(1)                                  # city Manchester, everything else unchanged

    print("2. Set a date:", update_application(1, deadline="2027-01-31"))         # True
    show_app(1)                                  # deadline 2027-01-31

    print("3. Stage lookup + role:", update_application(1, stage="Interview", role="SWE Intern"))  # True
    show_app(1)                                  # Interview, SWE Intern

    # ---------- BRANCHES: clearing, companies ----------
    print("4. Clear deadline (None):", update_application(1, deadline=None))      # True
    show_app(1)                                  # deadline None

    print("5. Existing company, other case:", update_application(1, company="holiday extras"))  # True
    show_app(1)                                  # Holiday Extras, no duplicate company created

    print("6. New company:", update_application(1, company="  Amazon  "))         # True
    show_app(1)                                  # Amazon (spaces stripped)

    # ---------- EDGE CASES ----------
    print("7. ID doesn't exist:", update_application(99, city="Leeds"))           # False
    print("8. Nothing to change:", update_application(1))                         # False

    # ---------- BAD INPUT (should raise, and change nothing) ----------
    for label, kwargs in [("9. Unknown stage", {"stage": "Interviewing"}),
                          ("10. Stage None",   {"stage": None}),
                          ("11. Role None",    {"role": None}),
                          ("12. Company None", {"company": None})]:
        try:
            update_application(1, **kwargs)
            print(label, "→ ❌ no error raised")
        except ValueError as e:
            print(label, "→ ✅ ValueError:", e)

    print("FINAL"); show_app(1); show_app(2)     # app 1 = Amazon/Interview; app 2 untouched
