"""The things the checker passes around."""
from __future__ import annotations

from dataclasses import dataclass, field

SEVERITIES = ("error", "warning", "info")


@dataclass
class Finding:
    code: str
    severity: str
    message: str
    question: int | None = None
    line: int | None = None
    source: str = "test"  # which file the line number belongs to: test, key or second


@dataclass
class Option:
    label: str
    text: str
    line: int


@dataclass
class Question:
    number: int
    line: int
    stem: str = ""
    options: list[Option] = field(default_factory=list)
    translation: str | None = None

    def option(self, label):
        return next((o for o in self.options if o.label == label), None)


@dataclass
class Passage:
    line: int
    text: str = ""
    translation: str | None = None


@dataclass
class Test:
    title: str = ""
    grade: int | None = None
    allow: set[str] = field(default_factory=set)
    questions: list[Question] = field(default_factory=list)
    passages: list[Passage] = field(default_factory=list)
    headings: list[tuple[int, str]] = field(default_factory=list)  # (line, instruction)
    problems: list[Finding] = field(default_factory=list)
    embedded_key: str = ""
    embedded_key_line: int = 0


@dataclass
class KeyEntry:
    number: int
    line: int
    letter: str | None = None
    text: str = ""
    note: str = ""


@dataclass
class Key:
    entries: list[KeyEntry] = field(default_factory=list)
    problems: list[Finding] = field(default_factory=list)
