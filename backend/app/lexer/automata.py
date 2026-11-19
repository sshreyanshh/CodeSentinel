from dataclasses import dataclass


@dataclass(frozen=True)
class DFA:
    """Small deterministic automaton over character classes."""

    transitions: dict[str, dict[str, str]]
    start: str
    accepting: frozenset[str]

    def longest_accepting_prefix(self, source: str, offset: int = 0) -> int:
        state, index, accepted = self.start, offset, offset if self.start in self.accepting else -1
        while index < len(source):
            char = source[index]
            category = _classify_ascii(char)
            next_state = self.transitions.get(state, {}).get(category)
            if next_state is None:
                break
            state, index = next_state, index + 1
            if state in self.accepting:
                accepted = index
        return accepted


def _classify_ascii(char: str) -> str:
    if char.isascii() and char.isalpha() or char == "_":
        return "LETTER"
    if char.isascii() and char.isdigit():
        return "DIGIT"
    return "OTHER"


IDENTIFIER_DFA = DFA(
    {"START": {"LETTER": "IDENTIFIER"}, "IDENTIFIER": {"LETTER": "IDENTIFIER", "DIGIT": "IDENTIFIER"}},
    "START",
    frozenset({"IDENTIFIER"}),
)
INTEGER_DFA = DFA({"START": {"DIGIT": "INTEGER"}, "INTEGER": {"DIGIT": "INTEGER"}}, "START", frozenset({"INTEGER"}))
