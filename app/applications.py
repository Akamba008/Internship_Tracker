from app.db import get_connection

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
    applications = conn.execute("SELECT a.application_id, c.company_name, c.industry, a.role, s.stage, a.application_date, a.deadline, "
                 "a.city, a.country, a.job_url "
                 "FROM applications a "
                 "INNER JOIN stages s ON a.stage_id = s.stage_id "
                 "INNER JOIN companies c ON a.company_id = c.company_id "
                 "ORDER BY a.application_id DESC").fetchall()
    return applications


def delete_application(application_id):
    conn = get_connection()
    with conn.transaction():
        cur = conn.execute("DELETE FROM applications WHERE application_id = %s", (application_id,))

    return cur.rowcount == 1

if __name__ == "__main__":
    # print(add_application("Google", "Software Engineer Placement", "Applied", city="London"))
    # print(add_application("google", "Data Placement", "Interested"))
    print(delete_application(2))
    for app in view_applications():
        print(app)