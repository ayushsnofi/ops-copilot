import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client=OpenAI(base_url=os.environ["LLM_BASE_URL"],api_key=os.environ["LLM_API_KEY"])
MODEL=os.environ["LLM_MODEL"]


history=[{"role":"system","content":"You are a on-call assistant for a notification platform. Be Brief."}]

def chat(msg):
    history.append({"role":"user","content":msg})
    resp=client.chat.completions.create(model=MODEL,messages=history)
    reply=resp.choices[0].message.content
    history.append({"role":"assistant","content":reply})
    print(f"[token in :{resp.usage.prompt_tokens}, out: {resp.usage.completion_tokens}]")
    return reply

print(chat("Hey Ayush Here, I'm on call today"))
print(chat("SMS are failing with PROVIDER_TIMEOUT on twilio. First Steps?"))
print(chat("What's my name, and what was the error I mentioned?"))