from fastapi.testclient import TestClient
from ops_copilot.main import app, get_llm
from ops_copilot.llm import client as client_mod
from ops_copilot.llm.client import LLMClient


class FakeLLM:
    def stream(self,message, system=None,**kw):
        yield from ["Check ","twilio ","status ."]


def test_chat_stream_and_finishes():
    app.dependency_overrides[get_llm] = lambda: FakeLLM()
    r=TestClient(app).post("/chat",json={"message":"SMS failing?"})
    assert r.status_code==200
    assert '"delta": "Check "' in r.text
    assert r.text.strip().endswith("data: [Done]")
    app.dependency_overrides.clear()

def test_chat_rejects_empty_message():
    app.dependency_overrides[get_llm]=lambda: FakeLLM()
    r= TestClient(app).post("/chat",json={"message":""})
    assert r.status_code==422 
    app.dependency_overrides.clear()

def test_retires_then_succeeds(monkeypatch):
    monkeypatch.setattr(client_mod, "RETRYABLE", (ValueError,))
    monkeypatch.setattr(client_mod.time, "sleep", lambda s: None)  # don't actually wait
    llm = LLMClient.__new__(LLMClient)  # skip __init__: no API key needed
    llm.max_retries = 3
    calls = {"n": 0}
    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise ValueError("temporary")
        return "ok"
    assert llm._with_retries(flaky) == "ok"
    assert calls["n"] == 3