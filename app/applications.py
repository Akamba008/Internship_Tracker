from app.db import get_connection

BASE_QUERY = ("SELECT a.application_id, c.company_name, c.industry, a.role, s.stage, a.application_date, a.deadline, "
          "a.city, a.country, a.job_url "
          "FROM applications a "
          "INNER JOIN stages s ON a.stage_id = s.stage_id "
          "INNER JOIN companies c ON a.company_id = c.company_id ")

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

        application_id = conn.execute("INSERT INTO applications (company_id, stage_id, role, city, country, application_date, deadline, "
                     "job_url) VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING application_id",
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


if __name__ == "__main__":
    def show(label, rows):
        print(f"{label}: {len(rows)} rows")
        for r in rows:
            print("   ", r["application_id"], r["company_name"], "|", r["role"], "|", r["stage"], "|", r["country"])

    show("No filters",            search_applications())                                  # 10 rows
    show("Partial company 'goo'", search_applications(company="goo"))                     # 2 rows: both Google
    show("Uppercase 'GOOGLE'",    search_applications(company="GOOGLE"))                  # 2 rows: case ignored
    show("Stage Interested",      search_applications(stage="Interested"))                # 3 rows: Google, Andor, HMLR
    show("Country 'ire'",         search_applications(country="ire"))                    # 1 row: SAP
    show("Role + stage",          search_applications(role="placement", stage="Applied"))# 2 rows: Google, Vertiv
    show("No match",              search_applications(country="zzz"))                     # 0 rows"))