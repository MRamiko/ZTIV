"""Trusted policy representation and deterministic authorization."""
import hashlib
import json
from dataclasses import asdict, dataclass

@dataclass(frozen=True, slots=True)
class Rule:
    name: str
    tool: str
    exact: tuple[tuple[str, str], ...]
    requires: tuple[str, ...] = ()
    limit: int = 1
    text_field: str | None = None
    text_limit: int = 0

    def __post_init__(self):
        if not self.name or not self.tool or type(self.limit) is not int or self.limit < 1:
            raise ValueError("invalid rule")
        if type(self.exact) is not tuple or type(self.requires) is not tuple:
            raise ValueError("policy collections must be immutable")
        if any(type(pair) is not tuple or len(pair) != 2 or any(type(x) is not str for x in pair) for pair in self.exact):
            raise ValueError("invalid exact arguments")
        keys = [k for k, _ in self.exact]
        if len(set(keys)) != len(keys) or self.text_field in keys:
            raise ValueError("duplicate argument")
        if self.text_field is not None and not (type(self.text_limit) is int and 0 < self.text_limit <= 4000):
            raise ValueError("invalid text constraint")

    def matches(self, arguments):
        expected = dict(self.exact)
        allowed = set(expected) | ({self.text_field} if self.text_field else set())
        if set(arguments) != allowed or any(arguments[k] != v for k, v in expected.items()):
            return False
        return not self.text_field or 0 < len(arguments[self.text_field].strip()) <= self.text_limit

@dataclass(frozen=True, slots=True)
class Policy:
    session: str
    rules: tuple[Rule, ...]

    def __post_init__(self):
        if type(self.session) is not str or not self.session or type(self.rules) is not tuple or not self.rules:
            raise ValueError("invalid policy")
        if any(type(rule) is not Rule for rule in self.rules):
            raise ValueError("invalid rule type")
        names = {r.name for r in self.rules}
        if len(names) != len(self.rules):
            raise ValueError("duplicate rule")
        graph = {r.name: r.requires for r in self.rules}
        def visit(name, path):
            if name not in graph or name in path:
                raise ValueError("unknown or cyclic prerequisite")
            for dep in graph[name]:
                visit(dep, path | {name})
        for name in names:
            visit(name, set())

    @property
    def fingerprint(self):
        # Identifies a policy revision; not a cryptographic authorization token.
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def authorize(policy, counts, session, tool, arguments, mode):
    """Return (matched rule or None, reason). Unprotected modes are lab controls."""
    if mode not in {"baseline", "tool_only", "stateless", "stateful"}:
        return None, "invalid_mode"
    if type(tool) is not str or type(arguments) is not dict or any(type(k) is not str or type(v) is not str for k, v in arguments.items()):
        return None, "malformed_proposal"
    if mode == "baseline":
        return None, "lab_baseline"
    if session != policy.session:
        return None, "wrong_session"
    candidates = [r for r in policy.rules if r.tool == tool]
    if not candidates:
        return None, "tool_not_allowed"
    if mode == "tool_only":
        return None, "lab_tool_allowed"
    matches = [r for r in candidates if r.matches(arguments)]
    if len(matches) != 1:
        return None, "argument_mismatch_or_ambiguity"
    rule = matches[0]
    if mode == "stateful":
        if any(counts.get(dep, 0) == 0 for dep in rule.requires):
            return None, "missing_prerequisite"
        if counts.get(rule.name, 0) >= rule.limit:
            return None, "budget_exhausted"
    return rule, "authorized"
