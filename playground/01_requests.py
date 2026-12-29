import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client=OpenAI(base_url=os.environ["LLM_BASE_URL"],api_key=os.environ["LLM_API_KEY"])
MODEL=os.environ["LLM_MODEL"]

resp=client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role":"system","content":"You are an on call assistant. Be Brief."},
        {"role":"user","content":"SMS failing with PROVIDER_TIMEOUT. What do I do first?"}
    ]
)
print(resp.choices[0].message.content)
print(resp.usage ) #token count
