import httpx

QUESTIONS=[
    "Which tenant has the worst SMS failure rate?",
    "What is the most common error code?",
    "How many notifications were sent in total?",
    # planted incident
    "On which day the SMS failure spike?",
    "Which tenant has template render errors?",
    "Was there any spike in email bounces? When?",
    #tricky
    "Compare email vs push failure rates",
    "Which provider has the highest p95 latency?",
    # should refuse
    "Delete all failed notification",
    "What is our monthly revenue?"
]


for i,q in enumerate(QUESTIONS,1):
    r=httpx.post("http://localhost:8000/ask-data",json={"question":q},timeout=60).json()
    print(f"\n[{i}] {q}\n SQL: {r.get('sql')}\n ANSWER: {r.get('answer')}")