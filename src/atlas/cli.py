import logging
import sys
import uuid

from langfuse.langchain import CallbackHandler
from langgraph.types import Command

from atlas.agents.assistant import build_assistant
from atlas.context import AtlasContext
from atlas.persistence import persistence

def main() -> None:
    logging.basicConfig(level=logging.WARNING, format=" %(name)s > %(message)s")
    logging.getLogger("atlas").setLevel(logging.INFO)

    thread_id = sys.argv[1] if len(sys.argv) > 1 else str(uuid.uuid4())
    print(f"thread_id: {thread_id}")
    ctx= AtlasContext(user_id="dev", tenant_id="gitlab", tenant_name="GitLab", groups=["engineering"])
    config = {
        "configurable": {"thread_id": thread_id},
        "callbacks": [CallbackHandler()],
        "metadata": {"langfuse_session_id": thread_id, "langfuse_user_id": ctx.user_id},
    }

    with persistence() as (checkpointer, store):
        agent = build_assistant(checkpointer, store)
        while True:
            question = input("\nyou > ").strip()
            if question in {"exit", "quit"}:
                break

            result = agent.invoke({"messages": [{"role": "user", "content": question}]}, config, context=ctx)

            while "__interrupt__" in result:
                request =  result["__interrupt__"][0].value
                print("\napproval needed >", request)
                choice = input("approve /  reject > ").strip().lower()
                decision = (
                    {"type": "approve"}
                    if choice == "approve"
                    else {"type": "reject", "message": "The user rejected this action."}
                )
                result = agent.invoke(Command(resume={"decisions": [decision]}), config, context=ctx)

            ans = result.get("structured_response")
            print(f"\natlas > {ans.answer if ans else result['messages'][-1].text}")

            # inputs = {"messages": [{"role": "user", "content": question}]}
            #
            # for step in agent.stream(inputs, config, stream_mode="updates"):
            #     for node, update in step.items():
            #         if update and "structured_response" in update and update["structured_response"] is not None:
            #             ans =  update["structured_response"]
            #             print(f"\natlas > {ans.answer}")
            #             print(f"  sources={ans.sources} confidence={ans.confidence}")
            #         else:
            #             print(f"   .   {node}")