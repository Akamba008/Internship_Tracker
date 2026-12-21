import os
import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

_connection = None

def get_connection():
    global _connection
    if _connection is None:
        _connection = psycopg.connect(
            host = os.getenv("DB_HOST"),
            port = os.getenv("DB_PORT"),
            dbname = os.getenv("DB_NAME"),
            password = os.getenv("DB_PASSWORD"),
            user = os.getenv("DB_USER"),
            row_factory = dict_row
        )
    return _connection

if __name__ == '__main__':
    conn = get_connection()
    print(conn.execute("SELECT company_id FROM companies WHERE LOWER(company_name) = LOWER(%s)", ("Google",)).fetchone())