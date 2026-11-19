from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Position:
    line: int
    column: int


@dataclass(frozen=True)
class Span:
    start: Position
    end: Position


@dataclass(frozen=True)
class Token:
    kind: str
    lexeme: str
    span: Span

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class Diagnostic:
    message: str
    span: Span
    code: str = "ANALYSIS"
    severity: str = "error"
    expected: tuple[str, ...] = ()
    found: str | None = None

    def to_dict(self) -> dict:
        value = asdict(self)
        value["expected"] = list(self.expected)
        return value


@dataclass(frozen=True)
class TreeNode:
    name: str
    children: tuple[TreeNode, ...] = ()
    span: Span | None = None
    lexeme: str | None = None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "children": [child.to_dict() for child in self.children],
            **({"span": asdict(self.span)} if self.span else {}),
            **({"lexeme": self.lexeme} if self.lexeme is not None else {}),
        }

