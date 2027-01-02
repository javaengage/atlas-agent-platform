from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer

# Classes LangGraph may load back from checkpoints.
CHECKPOINT_SERDE = JsonPlusSerializer(
    allowed_msgpack_modules=[("atlas.agents.assistant", "Answer")],
)