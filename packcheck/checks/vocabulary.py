"""Words that are harder than the target grade, and words the list does not know."""
import re

from ..lexicon import LEVELS, candidates, default_lexicon
from ..model import Finding
from ..textutil import QUOTES

# Vietnam's 2018 curriculum: level 1 by grade 5, level 2 by grade 9, level 3 by grade 12.
GRADE_LIMITS = {**dict.fromkeys(range(1, 6), "A1"), **dict.fromkeys(range(6, 10), "A2"),
                **dict.fromkeys(range(10, 13), "B1")}

WORD = re.compile(r"[^\W\d_]+(?:['\-][^\W\d_]+)*")
# Phonetic writing, abbreviations, and the letter groups of pronunciation items: (-ed), (oo).
NOT_WORDS = re.compile(r"/[^/\s]{1,20}/|\b(?:[ap]\.m\.|e\.g\.|i\.e\.)|"
                       r"[\[(]-?[a-z]{1,4}[\])]|(?<!\w)-[a-z]{1,4}\b", re.I)
TOKEN = re.compile(r"\S+")
# Brackets or underscores that mark the sounded part of a word: h[ea]d, (ch)emistry.
INSIDE_A_WORD = re.compile(
    r"(?<=[A-Za-z])(?:[\[(]([A-Za-z]{1,4})[\])]|_([A-Za-z]{1,4})_)|"
    r"(?:[\[(]([A-Za-z]{1,4})[\])]|_([A-Za-z]{1,4})_)(?=[A-Za-z])")
NOT_A_WORD_TOKEN = re.compile(r"\d|@|https?://|www\.", re.I)
# What can come just before the first word of a sentence. Only a short stretch before each
# word is searched, so that a very long line does not take minutes.
LOOK_BACK = 40
AFTER_STOP = r"(?:[.!?:;]|\s[-–]\s)[\s\"'(\[_]*$"
SENTENCE_START = re.compile(r"(?:^[\s\"'(\[_]*$|" + AFTER_STOP + ")")
LATER_SENTENCE_START = re.compile(AFTER_STOP)
SPECIAL = {"won't": ["will"], "can't": ["can"], "shan't": ["shall"], "ain't": []}


def words_in(text):
    """(word, is it a possible proper noun, is it at the start of a sentence)."""
    text = TOKEN.sub(lambda t: " " if NOT_A_WORD_TOKEN.search(t.group()) else t.group(),
                     text.translate(QUOTES))
    text = INSIDE_A_WORD.sub(lambda m: next(g for g in m.groups() if g), text)
    text = NOT_WORDS.sub(" ", text)
    for found in WORD.finditer(text):
        word = found.group()
        at = found.start()
        pattern = SENTENCE_START if at <= LOOK_BACK else LATER_SENTENCE_START
        start = bool(pattern.search(text[max(0, at - LOOK_BACK):at]))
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


def _wrong_form_distractors(test, key_letters):
    """Words offered only as wrong options beside other forms of the same word."""
    out = set()
    for q in test.questions:
        texts = [o.text.casefold() for o in q.options]
        for i, option in enumerate(q.options):
            word = texts[i]
            if option.label != key_letters.get(q.number) and len(word) >= 4 and any(
                    j != i and other[:4] == word[:4] for j, other in enumerate(texts)):
                out.add(word)
    return out


def check_vocabulary(test, allow=(), lexicon=None, key_letters=None, word_margin=0):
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
        if level is None and not word.isascii():
            continue  # a Vietnamese word quoted in the English
        seen.setdefault(word, [level, set()])[1].add(where)
        if not capital:
            lower_case.add(word)

    distractors = _wrong_form_distractors(test, key_letters or {})
    for word, (level, places) in seen.items():
        first = min((n for n in places if n is not None), default=None)
        if level is None:
            possible_name = word not in lower_case
            guess = "a name, a typo or a rare word" if possible_name else "a typo or a rare word"
            severity = "info" if possible_name else "warning"
            if not possible_name and word in distractors:
                severity, guess = "info", "perhaps a deliberately wrong word form"
            elif not possible_name and lexicon.compound(word):
                severity, guess = "info", "it looks like two words written as one"
            out.append(Finding("V002", severity, f"'{word}' is not in the word list "
                               f"({guess}): {_where(places)}.", first))
        elif limit and LEVELS.index(level) > LEVELS.index(limit):
            above = LEVELS.index(level) - LEVELS.index(limit)
            severity = "info" if above <= word_margin else "warning"
            out.append(Finding("V001", severity, f"'{word}' is {level}, above grade "
                               f"{test.grade} (limit {limit}): {_where(places)}.", first))
    return out
