import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client=OpenAI(base_url=os.environ["LLM_BASE_URL"],api_key=os.environ["LLM_API_KEY"])
MODEL=os.environ["LLM_MODEL"]

TASKS={
    "factual":"Classify this error into one word (network,provider,auth,template):"
    "'twilio returned PROVIDER_TIMEOUT after 30s.'",
    "creative":"Write a one line Slack message telling tenants SMS is delayed"
}

for name, prompt in TASKS.items():
    for temp in [0.0,0.7,1.5]:
        outputs=[]
        for _ in range(3):
            r=client.chat.completions.create(
                model=MODEL,temperature=temp,max_tokens=60,
                messages=[{"role":"user","content":prompt}],
            )
            outputs.append(r.choices[0].message.content)
        print(f"\n[{name} | temp={temp}] distinct={len(set(outputs))}")
        for o in outputs:
            print("  - ",o)