import json
from fastapi import Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from ops_copilot.llm import LLMClient
from ops_copilot.llm.usage import log_call
import os
import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI
from ops_copilot.ask_data import ask_question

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


SYSTEM="You are an on-call assistant for a notification platform. Be brief and never invent facts."

class ChatRequest(BaseModel):
    message: str=Field(min_length=1,max_length=4000)
    history: list[dict]=[]

def get_llm() -> LLMClient: # a deps, so test can swap
    return LLMClient(on_call=log_call)

@app.post("/chat")
def chat(req:ChatRequest,llm: LLMClient=Depends(get_llm)):
    messages=req.history +[{"role":"user","content":req.message}]

    def events():
        for piece in llm.stream(messages,system=SYSTEM):
            yield f"data: {json.dumps({'delta':piece})}\n\n"
        yield "data: [Done]\n\n"
    return StreamingResponse(events(),media_type="text/event-stream")


class AskRequest(BaseModel):
    question:str=Field(min_length=3,max_length=500)

@app.post("/ask-data")
def ask_data(req:AskRequest,llm: LLMClient=Depends(get_llm)):
    return ask_question(req.question,llm)