import uuid

from langfuse.langchain import CallbackHandler

from atlas.agents.assistant import build_assistant

def main() -> None:
    agent = build_assistant()
    session_id = str(uuid.uuid4())

    while True:
        question = input("\nyou > ").strip()
        if question in {"exit", "quit"}:
            break
        config = {
            "callbacks": [CallbackHandler()],
            "metadata": {"langfuse_session_id": session_id, "langfuse_user_id": "dev"},
        }
        inputs = {"messages": [{"role": "user", "content": question}]}

        for step in agent.stream(inputs, config, stream_mode="updates"):
            for node, update in step.items():
                if update and "structured_response" in update and update["structured_response"] is not None:
                    ans =  update["structured_response"]
                    # print(f"update --- {update}")
                    # print(f"ans --- {ans}")
                    print(f"\natlas > {ans.answer}")
                    print(f"  sources={ans.sources} confidence={ans.confidence}")
                else:
                    print(f"   .   {node}")