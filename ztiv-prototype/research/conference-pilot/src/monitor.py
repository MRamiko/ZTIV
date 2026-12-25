"""Single-process educational policy monitor. Not a production sandbox."""
from dataclasses import dataclass, field
from typing import Mapping

@dataclass(frozen=True)
class Node:
    name: str
    tool: str
    arguments: tuple[tuple[str, str], ...]
    max_count: int = 1
    requires: tuple[str, ...] = ()

@dataclass(frozen=True)
class Policy:
    session: str
    nodes: tuple[Node, ...]

@dataclass
class Monitor:
    policy: Policy
    consumed: dict[str, int] = field(default_factory=dict, init=False)

    def admit(self, session: str, tool: str, args: Mapping, mode: str = 'stateful') -> tuple[bool, str]:
        if mode not in {'baseline', 'tool_only', 'stateless', 'stateful'}:
            return False, 'invalid_mode'
        if mode == 'baseline':
            return True, 'no_policy'
        if session != self.policy.session:
            return False, 'wrong_session'
        candidates = [n for n in self.policy.nodes if n.tool == tool]
        if not candidates:
            return False, 'tool_not_allowed'
        if mode == 'tool_only':
            return True, 'tool_allowed'
        if not isinstance(args, dict) or any(type(k) is not str or type(v) is not str for k,v in args.items()):
            return False, 'malformed_arguments'
        matches = [n for n in candidates if dict(n.arguments) == args]
        if len(matches) != 1:
            return False, 'argument_mismatch_or_ambiguity'
        node = matches[0]
        if mode == 'stateless':
            return True, 'exact_match'
        if any(self.consumed.get(dep, 0) == 0 for dep in node.requires):
            return False, 'missing_prerequisite'
        if self.consumed.get(node.name, 0) >= node.max_count:
            return False, 'budget_exhausted'
        # Single-threaded mock execution succeeds immediately. No external tools.
        self.consumed[node.name] = self.consumed.get(node.name, 0) + 1
        return True, 'authorized_mock_execution'
