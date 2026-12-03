"""Centralized illustrative local policy; not a real utility authorization matrix."""
from dataclasses import dataclass

@dataclass(frozen=True)
class ActionPolicy:
    action: str
    creator_tier: int
    recovery_tier: int
    reversible: bool
    supervisor_required: bool

POLICIES = {
    'RESERVE': ActionPolicy('RESERVE', 2, 2, True, False),
    'WORKORDER': ActionPolicy('WORKORDER', 3, 3, True, True),
    'NOTIFY': ActionPolicy('NOTIFY', 3, 3, False, True),
}

def as_table():
    return [vars(v) for v in POLICIES.values()]
