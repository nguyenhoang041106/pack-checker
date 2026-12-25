"""Read a test and an answer key from plain text.

One rule matters more than the rest: no line is ever dropped silently. A line is a
header, a heading or instruction, part of a question, part of a passage or translation,
or it is reported.
"""
import re

from .model import Finding, Key, KeyEntry, Option, Passage, Question, Test
from .textutil import LOOKALIKES, clean_line, join

LETTERS = "ABCDEFGH"
_LOOK = "АВСЕНасеΑΒΕΗ"

HEADER = re.compile(r"^(title|grade|lớp|allow)\s*:\s*(.*)$", re.I)
QUESTION = re.compile(
    r"^(?:(?:question|câu)\s*(\d+)\s*[.:)]?|(\d+)\s*[.:)])"
    r"(?:(?:\s+|(?=[^\W\d_]|[\"'(\[_]))(.*))?$", re.I)
OPTION = re.compile(rf"^([A-H{_LOOK}])\s*[.)](?:\s*(.*))?$")
TRANSLATION = re.compile(r"^(?:vi|dịch|tạm dịch|vietnamese)\s*:\s*(.*)$", re.I)
PASSAGE = re.compile(r"^(?:passage|reading|đoạn văn)\s*\d*\s*:\s*(.*)$", re.I)
SECTION = re.compile(r"^(?:[IVX]+\s*[.):]\s|(?:part|section|exercise)\s+\w+\s*(?:[.:)\-]|$))", re.I)
INSTRUCTION = re.compile(
    r"^(?:choose|read|mark|find|circle|fill|complete|rearrange|select|rewrite|put|give|"
    r"match|look|listen|write|make|combine|identify|pick|use)\b.*\b(?:answers?|options?|"
    r"words?|questions?|sentences?|passages?|blanks?|letters?|underlined|stress|"
    r"pronunciation|following|text|signs?|notices?|correct|mistakes?)\b", re.I)
KEY_MARKER = re.compile(r"^(?:answer\s*key|answers|key|đáp\s*án)\s*:?$", re.I)


def split_options(line):
    """'A. go  B. goes' -> [('A', 'go'), ('B', 'goes')].

    A new option starts at the next letter in order, or at any option letter that has a
    tab or two spaces before it. So an initial such as 'Tom D. Lee' stays whole.
    """
    parts = []
    first = OPTION.match(line)
    label, rest, at = first.group(1), first.group(2) or "", 0
    # "A.go  B.went": if the first option has no space after its dot, the next may not.
    tight = line[1:2] in ".)" and line[2:3].strip() != ""
    after = r"(?=\s|$|[^\W\d_](?![.]))" if tight else r"(?=\s|$)"
    while True:
        expected = chr(ord(label.translate(LOOKALIKES)) + 1)
        lookalikes = "".join(c for c in _LOOK if c.translate(LOOKALIKES) == expected)
        pattern = rf"(?:(?<=\s)([{expected}{lookalikes}])|(?<=\t)([A-H])|(?<=  )([A-H]))[.)]{after}"
        found = re.compile(pattern).search(rest, at)
        if not found:
            parts.append((label, rest[at:].strip()))
            return parts
        parts.append((label, rest[at:found.start()].strip()))
        label = found.group(found.lastindex)
        at = found.end()


class _Reader:
    def __init__(self):
        self.test = Test()
        self.question = None
        self.passage = None
        self.open = None  # what a following plain line continues
        self.blank_before = False

    def note(self, code, severity, message, line, question=None):
        self.test.problems.append(Finding(code, severity, message, question, line))

    def close(self):
        self.question = self.passage = self.open = None

    def add_options(self, text, number):
        if self.question is None:
            self.note("P007", "error", f"Option line outside any question: {text!r}", number)
            return
        for label, value in split_options(text):
            latin = label.translate(LOOKALIKES)
            if latin != label:
                self.note("P005", "warning",
                          f"Option letter {latin} is typed with a look-alike letter from "
                          "another alphabet.", number, self.question.number)
            self.question.options.append(Option(latin, value, number))
        self.open = "option"

    def start_question(self, found, number):
        self.close()
        self.question = Question(int(found.group(1) or found.group(2)), number)
        self.test.questions.append(self.question)
        rest = (found.group(3) or "").strip()
        option = OPTION.match(rest)
        if option and option.group(1).translate(LOOKALIKES) == "A":
            self.add_options(rest, number)
            return
        self.question.stem = rest
        self.open = "stem"
        if re.search(r"(?:^|\s)A[.)]\s.*\sB[.)]\s", rest):
            self.note("P010", "warning",
                      "Options on the same line as the question text were not read. Put "
                      "them on their own line.", number, self.question.number)

    def continue_text(self, line, number):
        if self.open == "translation":
            owner = self.passage or self.question
            owner.translation = join(owner.translation or "", line)
        elif self.open == "passage":
            self.passage.text = join(self.passage.text, line)
        elif self.open == "stem":
            self.question.stem = join(self.question.stem, line)
        elif self.open == "option" and not self.blank_before and self.question.options:
            last = self.question.options[-1]
            last.text = join(last.text, line)
            self.note("P009", "info", f"Line joined to option {last.label}: {line!r}",
                      number, self.question.number)
        else:
            self.close()
            self.passage = Passage(number, line)
            self.test.passages.append(self.passage)
            self.open = "passage"
            self.note("P006", "info",
                      "Text outside any question is checked as a passage: "
                      f"{line[:60]!r}", number)

    def read(self, raw, number):
        line = clean_line(raw).strip()
        if not line:
            self.blank_before = True
            if self.open == "translation":
                self.open = "done"
            return
        if not self.test.questions and (header := HEADER.match(line)):
            self.header(header.group(1).lower(), header.group(2).strip(), number)
        elif found := QUESTION.match(line):
            self.start_question(found, number)
        elif found := PASSAGE.match(line):
            self.close()
            self.passage = Passage(number, found.group(1).strip())
            self.test.passages.append(self.passage)
            self.open = "passage"
        elif found := TRANSLATION.match(line):
            owner = self.passage or self.question
            if owner is None:
                self.note("P008", "error", "Translation with nothing before it.", number)
            else:
                if owner.translation is not None:
                    self.note("P008", "warning", "Second translation for the same item.",
                              number, getattr(owner, "number", None))
                owner.translation = join(owner.translation or "", found.group(1).strip())
                self.open = "translation"
        elif SECTION.match(line) or (self.open != "passage" and INSTRUCTION.match(line)):
            self.close()
            self.test.headings.append((number, line))
        elif OPTION.match(line):
            self.add_options(line, number)
        else:
            self.continue_text(line, number)
        self.blank_before = False

    def header(self, name, value, number):
        if name == "title":
            self.test.title = value
        elif name == "allow":
            self.test.allow.update(w.strip().casefold() for w in value.split(",") if w.strip())
        elif digits := re.search(r"\d+", value):
            self.test.grade = int(digits.group())
        else:
            self.note("P011", "warning", f"Grade is not a number: {value!r}", number)


def parse_test(text):
    reader = _Reader()
    lines = text.splitlines()
    for number, raw in enumerate(lines, start=1):
        if KEY_MARKER.match(clean_line(raw).strip()):
            reader.test.embedded_key = "\n".join(lines[number:])
            reader.test.embedded_key_line = number
            break
        reader.read(raw, number)
    _check_numbering(reader)
    return reader.test


def _check_numbering(reader):
    questions = reader.test.questions
    if not questions:
        reader.note("P003", "error", "No questions found. See docs/format.md.", 1)
    seen = set()
    previous = None
    for q in questions:
        if q.number in seen:
            reader.note("P001", "error", f"Question number {q.number} is used twice.",
                        q.line, q.number)
        elif previous is not None and q.number != previous + 1:
            reader.note("P002", "warning",
                        f"Question {q.number} follows question {previous}.", q.line, q.number)
        seen.add(q.number)
        previous = q.number
        if not q.stem and not q.options:
            reader.note("P004", "error", "Question is empty.", q.line, q.number)


# --- answer keys -------------------------------------------------------------------

_PREFIX = r"(?:(?:question|câu)\s*)?"
_SEP = r"\s*[.):\-–]?\s*"
_ENTRY = rf"(?i:{_PREFIX})\d+{_SEP}[A-Ha-h{_LOOK}](?![^\W\d_])"
MANY = re.compile(rf"^(?:{_ENTRY}[\s,;|/]*){{2,}}$")
ONE_OF_MANY = re.compile(rf"(\d+){_SEP}([A-Ha-h{_LOOK}])")
UPPER = re.compile(rf"^(?i:{_PREFIX})(\d+){_SEP}([A-H{_LOOK}])(?![^\W\d_])(.*)$")
LOWER = re.compile(rf"^(?i:{_PREFIX})(\d+){_SEP}([a-h])(?=\s*(?:$|[|(\-–]))(.*)$")
WRITTEN = re.compile(rf"^(?i:{_PREFIX})(\d+)\s*[.):]\s*(\S.*)$")


def _split_rest(rest):
    """What follows the letter: ' | answer text | explanation' or ' (answer text)'."""
    rest = rest.strip()
    if rest.startswith("("):
        inside, closed, after = rest[1:].partition(")")
        if closed:
            return inside.strip(), after.strip(" |-–:.")
    if rest.startswith("|"):
        rest = rest[1:]
    else:
        rest = rest.lstrip("-–:.) ")
        rest = rest.removeprefix("|")
    text, _, note = rest.partition("|")
    return text.strip(), note.strip()


def parse_key(text, first_line=1, source="key"):
    key = Key()

    def add(number, letter, line, answer="", note=""):
        latin = letter.translate(LOOKALIKES) if letter else None
        if letter and latin != letter:
            key.problems.append(Finding(
                "P005", "warning",
                f"Answer letter {latin.upper()} is typed with a look-alike letter from "
                "another alphabet.", number, line, source))
        key.entries.append(KeyEntry(number, line, latin.upper() if latin else None,
                                    answer, note))

    for line_number, raw in enumerate(text.splitlines(), start=first_line):
        line = clean_line(raw).strip()
        if not line or line.startswith("#") or KEY_MARKER.match(line) or HEADER.match(line):
            continue
        if MANY.match(line):
            for number, letter in ONE_OF_MANY.findall(line):
                add(int(number), letter, line_number)
        elif found := UPPER.match(line) or LOWER.match(line):
            answer, note = _split_rest(found.group(3))
            add(int(found.group(1)), found.group(2), line_number, answer, note)
        elif found := WRITTEN.match(line):
            add(int(found.group(1)), None, line_number, found.group(2))
        else:
            key.problems.append(Finding(
                "K007", "error", f"Key line not understood: {line!r}", None,
                line_number, source))
    return key
