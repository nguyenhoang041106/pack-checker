"""Is every English sentence translated into Vietnamese, and plausibly so?

These checks look at the shape of a translation. They cannot tell whether it is right.
"""
import re
import unicodedata

from ..model import Finding
from ..textutil import comparable

PLACEHOLDER = re.compile(r"(?i)\b(?:todo|tbd|fixme|xxx+)\b|chưa\s+dịch|dịch\s+sau|\?{3}")
BLANK = re.compile(r"_{2,}|\.{4,}|…{2,}|\(\d+\)\s*_+")
NUMBER = re.compile(r"\d+")
BLANK_NUMBER = re.compile(r"\(\d+\)")
ABBREVIATION = re.compile(r"\b(?:Mr|Mrs|Ms|Dr|St|a\.m|p\.m|e\.g|i\.e)\.", re.I)
SENTENCE_END = re.compile(r"[.!?…]+(?=\s|[\"')\]]|$)")
# Suggestions and question tags are often translated without a 'not'.
NOT_REALLY_NEGATIVE = re.compile(
    r"\bwhy (?:don't|doesn't|not)\b|\bnot until\b|\bno sooner\b|,\s*\w+n't \w+\s*\?", re.I)
ENGLISH_NOT = re.compile(r"\b(?:not|never|no|nobody|nothing|nowhere|none|neither|nor|cannot)\b|"
                         r"n't\b", re.I)
VIETNAMESE_NOT = re.compile(r"\b(?:không|chẳng|chưa|chả|đừng|chớ|cấm|khỏi)\b", re.I)


# Numbers written as words. "one" is left out: "that one" is not a number.
SPELLED = {word: str(n) for n, word in enumerate(
    "two three four five six seven eight nine ten eleven twelve".split(), start=2)}
SPELLED_WORD = re.compile(r"\b(" + "|".join(SPELLED) + r")\b", re.I)
# Here the English number is not the number a translator writes.
INDIRECT_NUMBER = re.compile(r"\b(?:quarter|half|hundred|thousand|million|twenty|thirty|forty|"
                             r"fifty|sixty|seventy|eighty|ninety)\b|\bminutes? (?:past|to)\b", re.I)
CHOICE_LETTER = re.compile(r"\([A-H]\)")


def _sentences(text):
    text = ABBREVIATION.sub(" ", text).strip()
    return len(SENTENCE_END.findall(text))


def looks_vietnamese(text):
    decomposed = unicodedata.normalize("NFD", text)
    return "đ" in text.casefold() or any(unicodedata.combining(c) for c in decomposed)


def _items(test):
    """(question number or None, line, English, translation)."""
    for p in test.passages:
        yield None, p.line, p.text, p.translation
    for q in test.questions:
        # A question that is only options (pronunciation, stress) has no sentence.
        if re.search(r"[A-Za-z]{2}", q.stem):
            yield q.number, q.line, q.stem, q.translation


def check_translations(test):
    items = list(_items(test))
    if items and all(translation is None for *_, translation in items):
        return [Finding("T001", "error", f"Nothing is translated ({len(items)} items). Use "
                        "--no-translations if that is intended.")]
    out = []
    used = {}
    for number, line, english, vietnamese in items:
        def add(code, severity, message):
            what = "" if number is not None else "Passage: "
            out.append(Finding(code, severity, what + message, number, line))

        if vietnamese is None:
            add("T001" if number is not None else "T005", "error", "No translation.")
            continue
        if not re.search(r"\w", vietnamese) or PLACEHOLDER.search(vietnamese):
            add("T002", "error", f"The translation is a placeholder: {vietnamese!r}.")
            continue
        same = comparable(vietnamese) == comparable(english)
        if same or (len(vietnamese.split()) >= 3 and not looks_vietnamese(vietnamese)):
            add("T003", "error", "The translation is not Vietnamese, or was typed without "
                f"Vietnamese marks: {vietnamese[:50]!r}.")
            continue
        if BLANK.search(vietnamese) and BLANK.search(english):
            add("T004", "warning", "The translation still has the blank; translate it with "
                "the answer filled in.")
        english_words = len(re.findall(r"[A-Za-z']+", CHOICE_LETTER.sub(" ", english)))
        syllables = len(vietnamese.split())
        if english_words >= 8 and syllables < 0.5 * english_words:
            add("T006", "warning", f"The translation has {syllables} syllables for "
                f"{english_words} English words; part may be missing.")
        if number is None and _sentences(vietnamese) < _sentences(english) \
                and syllables < 1.2 * english_words:
            add("T009", "warning", f"The translation has {_sentences(vietnamese)} "
                f"sentences for {_sentences(english)} in English; one may be missing.")
        negative = NOT_REALLY_NEGATIVE.sub(" ", english.replace("’", "'"))
        if ENGLISH_NOT.search(negative) and not VIETNAMESE_NOT.search(
                unicodedata.normalize("NFC", vietnamese)):
            add("T010", "warning", "The English says 'not' or 'never', but the translation "
                "has no Vietnamese word for it.")
        here = set(NUMBER.findall(BLANK_NUMBER.sub("", english)))
        there = set(NUMBER.findall(BLANK_NUMBER.sub("", vietnamese)))
        if there and here - there:
            missing = ", ".join(sorted(here - there))
            add("T008", "warning", f"The number {missing} is not in the translation.")
        spelled = {SPELLED[w.lower()] for w in SPELLED_WORD.findall(english)}
        if spelled and there and not here and not spelled & there \
                and not INDIRECT_NUMBER.search(english):
            add("T008", "warning", f"The English says {', '.join(sorted(spelled))}, the "
                f"translation says {', '.join(sorted(there))}.")
        key = comparable(vietnamese)
        if len(key.split()) >= 3:
            if key in used and used[key][1] != comparable(english):
                other = f"question {used[key][0]}" if used[key][0] else "a passage"
                add("T007", "warning", f"Same translation as {other}, but the English "
                    "is different.")
            else:
                used.setdefault(key, (number, comparable(english)))
    return out
