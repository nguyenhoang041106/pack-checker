"""Does the key agree with the test, and with itself?"""
import re

from ..model import Finding
from ..textutil import comparable

# A phrase that CLAIMS a letter is the right one. Mentioning a wrong option is normal in
# an explanation and must not be reported.
CLAIMS = [
    re.compile(r"(?:answer is|answer:|correct (?:answer|option|choice) is|key is|"
               r"\bchoose|\bchọn(?: đáp án| phương án)?|đáp án(?: đúng)?(?: là|:)?)"
               r"\s*\(?([A-H])\b(?!['’])", re.I),
    re.compile(r"\b([A-H])\)?\s+is\s+(?:the\s+)?(?:correct|right)\b"),
]
NEGATION = re.compile(r"(?:\bnot|n't|\bnever|\bkhông|\bđừng)\s*$", re.I)


def claimed_letters(text):
    letters = []
    for pattern in CLAIMS:
        for found in pattern.finditer(text):
            letter = found.group(1)
            # "choose a word" is the article, not option A
            if letter == "a":
                continue
            if not NEGATION.search(text[:found.start()]):
                letters.append(letter.upper())
    return letters


def check_key(test, key):
    out = []

    def add(code, severity, message, number, line=None, source="key"):
        out.append(Finding(code, severity, message, number, line, source))

    by_number = {}
    for entry in key.entries:
        by_number.setdefault(entry.number, []).append(entry)

    numbers = {q.number for q in test.questions}
    for number, entries in by_number.items():
        if number not in numbers:
            add("K002", "error", f"The key has an answer for question {number}, which is "
                "not in the test.", number, entries[0].line)
        first = entries[0]
        for extra in entries[1:]:
            if (extra.letter, extra.text if not extra.letter else "") == (
                    first.letter, first.text if not first.letter else ""):
                add("K003", "warning", "The key lists this question twice.", number, extra.line)
            else:
                add("K003", "error", "The key gives two different answers: "
                    f"{first.letter or first.text} (line {first.line}) and "
                    f"{extra.letter or extra.text}.", number, extra.line)

    for question in test.questions:
        entries = by_number.get(question.number)
        if not entries:
            add("K001", "error", "No answer in the key.", question.number,
                question.line, "test")
            continue
        _check_entry(question, entries[0], add)
    return out


def _check_entry(question, entry, add):
    number = question.number
    if not question.options:
        if entry.letter and not entry.text:
            add("K004", "error", f"The key says {entry.letter}, but the question has no "
                "options.", number, entry.line)
        return
    if entry.letter is None:
        add("K007", "error", f"The key answer {entry.text!r} is not an option letter.",
            number, entry.line)
        return
    chosen = question.option(entry.letter)
    if chosen is None:
        labels = ", ".join(o.label for o in question.options)
        add("K004", "error", f"The key says {entry.letter}, but the options are {labels}.",
            number, entry.line)
        return
    if entry.text:
        wanted, keyed = comparable(entry.text), comparable(chosen.text)
        matches = [o.label for o in question.options if comparable(o.text) == wanted]
        if entry.letter not in matches:
            if matches:
                add("K005", "error", f"The key says {entry.letter}, but its answer text "
                    f"{entry.text!r} is option {matches[0]}.", number, entry.line)
            elif not (keyed and keyed in wanted):
                add("K005", "warning", f"The key's answer text {entry.text!r} does not "
                    f"match option {entry.letter} ({chosen.text!r}).", number, entry.line)
    for letter in claimed_letters(f"{entry.text} | {entry.note}"):
        if letter != entry.letter:
            add("K006", "error", f"The key says {entry.letter}, but the explanation says "
                f"{letter} is the answer.", number, entry.line)
            break


def check_second_key(test, key, second):
    """Compare the key with answers from someone who solved the test without seeing it."""
    out = []
    mine = {}
    for entry in key.entries:
        mine.setdefault(entry.number, entry.letter)
    theirs = {}
    for entry in second.entries:
        theirs.setdefault(entry.number, entry)
    for question in test.questions:
        keyed = mine.get(question.number)
        if not question.options or not keyed:
            continue
        entry = theirs.get(question.number)
        if entry is None or entry.letter is None:
            out.append(Finding("K008", "info", "The second solver gave no letter.",
                               question.number, question.line, "test"))
        elif entry.letter != keyed:
            out.append(Finding(
                "K008", "warning", f"The second solver chose {entry.letter}, the key says "
                f"{keyed}. One of them is wrong, or two options are correct.",
                question.number, entry.line, "second"))
    return out
