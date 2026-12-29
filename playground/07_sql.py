from ops_copilot.llm import LLMClient
from ops_copilot.prompts.sql import SYSTEM,build_message

llm=LLMClient()

for q in ["Which channel had the most failures?",
          "Show daily SMS volume for the last 7 days",
          "What's the weather today?"]:
    print(q,"\n ->",llm.generate(build_message(q),system=SYSTEM,temperature=0).text, "\n")