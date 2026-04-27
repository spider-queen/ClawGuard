from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, Iterable, Mapping, Optional


class RiskLevel(str, Enum):
    SAFE = "safe"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass(frozen=True)
class ToolPolicy:
    risk: RiskLevel = RiskLevel.SAFE
    requires_approval: bool = False
    dry_run_supported: bool = False
    rate_limit_per_min: int = 0
    deny_in_autonomous: bool = False

    def as_dict(self) -> Dict[str, Any]:
        return {
            "risk": self.risk.value,
            "requires_approval": self.requires_approval,
            "dry_run_supported": self.dry_run_supported,
            "rate_limit_per_min": self.rate_limit_per_min,
            "deny_in_autonomous": self.deny_in_autonomous,
        }


DEFAULT_TOOL_POLICY = ToolPolicy()


def attach_tool_policy(tool_obj: Any, policy: ToolPolicy) -> Any:
    """Attach ClawGuard policy metadata without changing LangChain behavior."""
    try:
        setattr(tool_obj, "clawguard_policy", policy)
    except Exception:
        object.__setattr__(tool_obj, "clawguard_policy", policy)

    metadata = dict(getattr(tool_obj, "metadata", None) or {})
    metadata["clawguard_policy"] = policy.as_dict()
    try:
        tool_obj.metadata = metadata
    except Exception:
        setattr(tool_obj, "metadata", metadata)
    return tool_obj


def get_tool_policy(tool_obj: Any) -> ToolPolicy:
    policy = getattr(tool_obj, "clawguard_policy", None)
    if isinstance(policy, ToolPolicy):
        return policy

    metadata = getattr(tool_obj, "metadata", None) or {}
    raw_policy = metadata.get("clawguard_policy") if isinstance(metadata, Mapping) else None
    if isinstance(raw_policy, Mapping):
        return ToolPolicy(
            risk=RiskLevel(raw_policy.get("risk", RiskLevel.SAFE.value)),
            requires_approval=bool(raw_policy.get("requires_approval", False)),
            dry_run_supported=bool(raw_policy.get("dry_run_supported", False)),
            rate_limit_per_min=int(raw_policy.get("rate_limit_per_min", 0) or 0),
            deny_in_autonomous=bool(raw_policy.get("deny_in_autonomous", False)),
        )

    return DEFAULT_TOOL_POLICY


def build_policy_index(tools: Iterable[Any]) -> Dict[str, ToolPolicy]:
    return {
        getattr(tool_obj, "name", ""): get_tool_policy(tool_obj)
        for tool_obj in tools
        if getattr(tool_obj, "name", None)
    }


def get_policy_for_tool_name(
    tool_name: str,
    policy_index: Mapping[str, ToolPolicy],
    default: Optional[ToolPolicy] = None,
) -> ToolPolicy:
    return policy_index.get(tool_name, default or DEFAULT_TOOL_POLICY)
