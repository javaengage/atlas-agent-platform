from os import system
from typing import Literal

from langchain.agents import create_agent
from pydantic import BaseModel, Field

from atlas.config import settings
from atlas.tools.basic import lookup_employee, today

SYSTEM_PROMPT = """You are Atlas, an internal assistance for employees.
Use tools for facts you don't know. If a tool returns an error, explain it plainly.
Never invent people, dates or policies.
"""

class Answer(BaseModel):
    answer: str = Field(description="The reply shown to the user, in markdown")
    sources: list[str] =Field(default_factory=list, description="Tool names or document paths used")
    confidence: Literal["low", "medium", "high"]

def build_assistant():
    return create_agent(
        model=settings.default_model,
        tools=[lookup_employee, today],
        system_prompt=SYSTEM_PROMPT,
        response_format=Answer
    )