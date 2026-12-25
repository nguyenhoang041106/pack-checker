"""Words that are harder than the target grade, and words the list does not know."""
import re

from ..lexicon import LEVELS, candidates, default_lexicon
from ..model import Finding
from ..textutil import QUOTES

# Vietnam's 2018 curriculum: level 1 by grade 5, level 2 by grade 9, level 3 by grade 12.
GRADE_LIMITS = {**dict.fromkeys(range(1, 6), "A1"), **dict.fromkeys(range(6, 10), "A2"),
                **dict.fromkeys(range(10, 13), "B1")}

WORD = re.compile(r"[^\W\d_]+(?:['\-][^\W\d_]+)*")
NOT_WORDS = re.compile(r"(?:https?://|www\.)\S+|\S+@\S+|/[^/\s]{1,20}/|\S*\d\S*|"
                       r"\b(?:[ap]\.m\.|e\.g\.|i\.e\.)", re.I)
SENTENCE_START = re.compile(r"(?:^|[.!?:;]|\s[-–]\s)[\s\"'(\[_]*$")
SPECIAL = {"won't": ["will"], "can't": ["can"], "shan't": ["shall"], "ain't": []}


def words_in(text):
    """(word, is it a possible proper noun, is it at the start of a sentence)."""
    text = NOT_WORDS.sub(" ", text.translate(QUOTES))
    for found in WORD.finditer(text):
        word = found.group()
        start = bool(SENTENCE_START.search(text[:found.start()]))
        capital = word[0].isupper() and not word.isupper() and word != "I"
        lower = word.casefold()
        possessive = lower.endswith("'s")
        if lower in SPECIAL:
            parts = SPECIAL[lower]
        elif lower.endswith("n't"):
            parts = [lower[:-3]]
        else:
            parts = [re.sub(r"'(?:s|re|m|ve|ll|d)$", "", lower)]
        for part in parts:
            yield part, capital, start, possessive


def _texts(test):
    """(where, text) for everything a student reads in English."""
    for passage in test.passages:
        yield None, passage.text
    for q in test.questions:
        yield q.number, q.stem
        for option in q.options:
            yield q.number, option.text


def _where(numbers):
    questions = sorted(n for n in numbers if n is not None)
    parts = ["a passage"] if None in numbers else []
    if questions:
        noun = "question" if len(questions) == 1 else "questions"
        shown = ", ".join(map(str, questions[:8])) + (", ..." if len(questions) > 8 else "")
        parts.append(f"{noun} {shown}")
    return " and ".join(parts)


def check_vocabulary(test, allow=(), lexicon=None):
    lexicon = lexicon or default_lexicon()
    allowed = {w.casefold() for w in allow} | test.allow
    out = []
    limit = GRADE_LIMITS.get(test.grade)
    if test.grade is None:
        out.append(Finding("V000", "info", "No grade given, so word levels were not checked."
                           " Add 'Grade: 8' to the test or use --grade."))
    elif limit is None:
        out.append(Finding("V000", "warning", f"No word limit for grade {test.grade}; "
                           "use a grade from 1 to 12."))

    occurrences = [(where, *item) for where, text in _texts(test)
                   for item in words_in(text)]
    # A capital in the middle of a sentence, or a possessive, marks a name.
    names = {word for _, word, capital, start, possessive in occurrences
             if capital and (not start or possessive)}

    seen = {}  # word -> [level or None, set of places]
    lower_case = set()  # words seen without a capital, so not a name
    for where, word, capital, start, possessive in occurrences:
        if capital and (not start or possessive or word in names):
            continue
        if not word or len(word) == 1 and word not in "ai":
            continue
        if capital and not word.isascii():
            continue  # a Vietnamese name such as Huế
        if any(base in allowed for base, _ in candidates(word)):
            continue
        level = lexicon.level(word)
        parts = word.split("-")
        if level is None and len(parts) > 1:
            levels = [lexicon.level(p) for p in parts]
            if all(levels):
                level = max(levels, key=LEVELS.index)
        seen.setdefault(word, [level, set()])[1].add(where)
        if not capital:
            lower_case.add(word)

    for word, (level, places) in seen.items():
        first = min((n for n in places if n is not None), default=None)
        if level is None:
            possible_name = word not in lower_case
            guess = "a name, a typo or a rare word" if possible_name else "a typo or a rare word"
            out.append(Finding("V002", "info" if possible_name else "warning",
                               f"'{word}' is not in the word list ({guess}): "
                               f"{_where(places)}.", first))
        elif limit and LEVELS.index(level) > LEVELS.index(limit):
            out.append(Finding("V001", "warning", f"'{word}' is {level}, above grade "
                               f"{test.grade} (limit {limit}): {_where(places)}.", first))
    return out
