import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client=OpenAI(base_url=os.environ["LLM_BASE_URL"],api_key=os.environ["LLM_API_KEY"])
MODEL=os.environ["LLM_MODEL"]

stream=client.chat.completions.create(
    model=MODEL,stream=True,
    messages=[{"role":"system","content":"YOU are a on-call assiatant be helpful and brief."},{"role":"user","content":"Write a 5 step sms outage runbook."}]
)

for chunk in stream:
    print(chunk.choices[0].delta.content or "",end="",flush=True)
print()