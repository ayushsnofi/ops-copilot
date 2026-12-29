from ops_copilot.llm import LLMClient
from ops_copilot.prompts.sql import SYSTEM

llm=LLMClient()
r = llm.generate([{"role": "user", "content":
    "Which tenant has template render error? If you would answer CANNOT_ANSWER, explain why instead."}],
    system=SYSTEM, temperature=0)
print(r.text)
