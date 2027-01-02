from langchain.tools import ToolRuntime, tool
from langgraph.store.base import BaseStore

from atlas.context import AtlasContext

INDEX_KEY = "_index"

def _namespace(ctx: AtlasContext) -> tuple[str, ...]:
    return ("notes", ctx.tenant_id, ctx.user_id)

def notes_index(store: BaseStore | None, ctx: AtlasContext) -> str:
    """The index as text. one line per note. Small enough to load into
    every conversation.
    """
    item =  store.get(_namespace(ctx), INDEX_KEY) if store else None
    if item is None:
        return "(no notes yet)"
    return "\n".join(f" - {topic}: {summary}"
                     for topic, summary in item.value["entries"].items())

@tool
def write_note(topic: str, summary:str, text:str, runtime: ToolRuntime[AtlasContext]) -> str:
    """Create a note for one topic: a project, a recurring request, or a lesson learned.

    topic is a short slug like "infra-migration". summary is one line for the index.
    text is the full note in markdown. When updating, rewrite the whole note.
    """
    ns = _namespace(runtime.context)
    runtime.store.put(ns, topic, {"text": text}, index=False)
    index =  runtime.store.get(ns, INDEX_KEY)
    entries =  dict(index.value["entries"]) if index else {}
    entries[topic] = summary
    runtime.store.put(ns, INDEX_KEY, {"entries": entries}, index=False)
    return f"Saved note '{topic}'."

@tool
def read_note(topic: str, runtime: ToolRuntime[AtlasContext]) -> str:
    """Read the full note for a topic listed in the notes index.
    """
    item = runtime.store.get(_namespace(runtime.context), topic)
    if item is None:
        return f"No note called '{topic}'. Check the notes index for the right topic"
    return item.value["text"]
