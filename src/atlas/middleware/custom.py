import logging

from langchain.agents.middleware import (
    AgentState,
    ModelRequest,
    after_model,
    dynamic_prompt,
)
from langgraph.runtime import Runtime

from atlas.context import AtlasContext
from atlas.tools.notes import notes_index

log = logging.getLogger("atlas.cost")

@dynamic_prompt
def tenant_prompt(request: ModelRequest) -> str:
    ctx: AtlasContext = request.runtime.context
    return (
        f"You are Atlas, the internal assistant for {ctx.tenant_name}. "
        f"The user belongs to groups: {', '.join(ctx.groups) or 'none'}. "
        "User tools for facts. If a tool returns an error, explain it plainly. "
        "Never invent people, dates or policies."
        "Your notes about this user (read one with read_note, keep them current with write_note): \n"
        f"{notes_index(request.runtime.store, ctx)}"
    )

@after_model
def log_usage(state: AgentState, runtime: Runtime[AtlasContext]) -> None:
    usage = getattr(state["messages"][-1], "usage_metadata", None)
    if usage:
        log.info(
            "tenant=%s user=%s in=%s out=%s",
            runtime.context.tenant_id,
            runtime.context.user_id,
            usage["input_tokens"],
            usage["output_tokens"],
        )