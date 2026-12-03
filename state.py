from dataclasses import dataclass, field

@dataclass
class ConversationState:
    messages: list[dict[str, str]] = field(default_factory=list)
