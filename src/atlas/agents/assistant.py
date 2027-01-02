from typing import Literal

from langchain.agents import create_agent
from langchain.agents.middleware import (
    HumanInTheLoopMiddleware,
    ModelCallLimitMiddleware,
    ModelFallbackMiddleware,
    PIIMiddleware,
    ToolCallLimitMiddleware,
)
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.store.base import BaseStore
from pydantic import BaseModel, Field

from atlas.config import settings
from atlas.context import AtlasContext
from atlas.middleware.custom import log_usage, tenant_prompt
from atlas.tools.basic import lookup_employee, lookup_team, send_email, today
from atlas.tools.memory import recall, remember
from atlas.tools.notes import read_note, write_note


class Answer(BaseModel):
    answer: str = Field(description="The reply shown to the user, in markdown")
    sources: list[str] =Field(default_factory=list, description="Tool names or document paths used")
    confidence: Literal["low", "medium", "high"]

def build_assistant(checkpointer: BaseCheckpointSaver, store: BaseStore):
    return create_agent(
        model=settings.default_model,
        tools=[lookup_employee, lookup_team, today, send_email,
               remember, recall, write_note, read_note],
        response_format=Answer,
        context_schema=AtlasContext,
        middleware=[
            tenant_prompt,
            PIIMiddleware("credit_card", strategy="block", apply_to_input=True),
            PIIMiddleware("email", strategy="redact", apply_to_input=True),
            ModelCallLimitMiddleware(run_limit=12, exit_behavior="end"),
            ToolCallLimitMiddleware(tool_name="lookup_employee", run_limit=5),
            ModelFallbackMiddleware(settings.fallback_model),
            HumanInTheLoopMiddleware(interrupt_on={"send_email": True}),
            log_usage,
        ],
        checkpointer=checkpointer,
        store=store,
    )