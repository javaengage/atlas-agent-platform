import uuid

from langchain.tools import ToolRuntime, tool

from atlas.context import AtlasContext

def _namespace(runtime: ToolRuntime[AtlasContext]):
    ctx = runtime.context
    return ("memories", ctx.tenant_id, ctx.user_id)

@tool
def remember(fact: str, runtime: ToolRuntime[AtlasContext]) -> str:
    """Save a durable fact about the user: preferences, role. ongoing projects.

    Only call this for things worth remembering across conversations.
    """
    runtime.store.put(_namespace(runtime), str(uuid.uuid4()), {"fact": fact})
    return "Saved"

@tool
def recall(query: str, runtime: ToolRuntime[AtlasContext]) -> list[str]:
    """Search what you remember about the user. Call this at the start of a
    conversation.
    """
    items = runtime.store.search(_namespace(runtime), query=query, limit=5)
    return [item.value["fact"] for item in items]

