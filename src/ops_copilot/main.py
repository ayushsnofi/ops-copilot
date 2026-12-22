import os
import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()
app = FastAPI(title="Ops Copilot")
VERSION = "0.1.0"

@app.get("/health")
def health():
    try:
        with psycopg.connect(os.environ["DATABASE_URL"],connect_timeout=2) as conn:
            conn.execute("SELECT 1")
        db="ok"
    except Exception as e:
        db=f"down: {e}"

    return {"status": "ok", "version": VERSION, "db":db}