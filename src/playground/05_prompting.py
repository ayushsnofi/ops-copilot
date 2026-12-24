import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client=OpenAI(base_url=os.environ["LLM_BASE_URL"],api_key=os.environ["LLM_API_KEY"])
MODEL=os.environ["LLM_MODEL"]

# runbook=open("../../docs/runbooks/sms-provider-timeout.md").read()

# bad=[{"role":"user","content":f"summarize this \n{runbook}"}]

# good=[
#     {"role":"system","content":"You are a senior SRE writing for an on-call engineer at 3am."},
#     {"role":"user","content":f"""Summarize the runbook below.

# Rules:
#     - Exactly 3 bullet points, each under 15 words
#     - Bullet 1: how to confirm. Bullet 2: first fix. Bullet 3: when to escalate
#     - Use only information from the runbook. If something is missing, write ""not in runbook"

#     <runbook>
#     {runbook}
#     </runbook>"""}
# ]

# for label,msg in [("BAD",bad),("GOOD",good)]:
#     r=client.chat.completions.create(model=MODEL,temperature=0.0,messages=msg)
#     print(f"\n==={label}=== \n==={r.choices[0].message.content}")


# zero vs few shot classification

incident=[
    "Tenant 7 promo emails show {{first_name}} literally",
    "OTP SMS not arriving for 20 minutes, twilio slow",
    "Push notifications rejected: token not registered",
]

zero_shot="Classify the incident  as one of: provider_outage, template_error, invalid_token. Reply with the label only."

few_shot = zero_shot + """

Examples:
Incident: "Email body show raw {{order_id}} placeholder" -> template_error
Incident: "All sms via twilio timing out since 10:45" -> provider_outage
Incident: "FCM says device_token expired" -> invalid_token"""

for label,sys_promt in [("ZERO SHOT",zero_shot),("FEW SHOT",few_shot)]:
    print(f"\n==={label}===\n")
    for inc in incident:
        r=client.chat.completions.create(
            model=MODEL,temperature=0,
            messages=[{"role":"system","content":sys_promt},
                      {"role":"user","content":inc}
                      ]
        )
        print(f"{r.choices[0].message.content.strip():20} <- {inc}")