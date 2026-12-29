import os
import psycopg
from psycopg.rows import dict_row

def run_readonly(sql:str)-> list[dict]:
    with psycopg.connect(os.environ["READONLY_DATABASE_URL"],row_factory=dict_row) as conn:
        return conn.execute(sql).fetchall()
