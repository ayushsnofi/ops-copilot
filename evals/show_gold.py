import os
import yaml
import psycopg
from dotenv import load_dotenv

load_dotenv()
cases = yaml.safe_load(open("evals/sql_cases.yaml"))

with psycopg.connect(os.environ["READONLY_DATABASE_URL"]) as conn:
    for c in cases:
        if "gold_sql" not in c:
            continue
        try:
            rows = conn.execute(c["gold_sql"]).fetchall()
            print(f"{c['id']:<12} {rows}")
        except psycopg.Error as e:
            print(f"{c['id']:<12} ERROR: {str(e).splitlines()[0]}")
            conn.rollback()
