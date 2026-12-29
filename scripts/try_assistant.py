from atlas.agents.assistant import build_assistant

agent = build_assistant()
result = agent.invoke(
    {"messages": [
        {"role": "user", "content": "Who is Jane, and what is today's date?'"}
    ]}
)

print(result["structured_response"])