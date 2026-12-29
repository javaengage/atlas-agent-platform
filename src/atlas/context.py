from dataclasses import dataclass, field

@dataclass(frozen=True)
class AtlasContext:
    user_id: str
    tenant_id: str
    tenant_name: str
    groups: list[str] = field(default_factory=list)
    role: str = "member" # "member" or "admin"