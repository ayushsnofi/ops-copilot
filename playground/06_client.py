from ops_copilot.llm import LLMClient

llm=LLMClient()

# 1. Basic generation
# r=llm.generate(
#     [{"role":"user","content":"Explain p95 latency in one sentence."}],
#     system="Be concise."
# )

# print("TEXT:",r.text)
# print(f"MODEL:{r.model} | in: {r.input_tokens} | out: {r.output_tokens} | {r.latency_ms} ms")

#2. Per-call overrides

# r=llm.generate(
#     [{"role":"user","content":"Classify: 'twilio PROVIDER_TIMEOUT'. One word: network, provider, template or auth."}],
#     temperature=0,max_tokens=5,
# )
# print("\nClassify:",r.text)


#3. Streaming text should appear piece by piece
# print("\nSTREAM: ", end="")

# for piece in llm.stream([{"role":"user","content":"List 3 causes of SMS timeouts, one line each."}]):
#     print(piece, end="",flush=True)
# print()

#4. Multi turn through the client

history=[{"role":"user","content":"I'm Ayush, on call for the notification platform."}]

r=llm.generate(history)
history.append([{
    "role":"assistant","content":r.text,
    "role":"user","content":"What's my name ?",
}])
print("\n MULTI TURN",llm.generate(history))
