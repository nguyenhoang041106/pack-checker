"""Small text helpers used by the parser and the checks."""
import re
import unicodedata

# Letters from other alphabets that look exactly like Latin answer letters. They arrive
# by copy and paste, and a reader cannot see the difference.
LOOKALIKES = str.maketrans({
    "А": "A", "В": "B", "С": "C", "Е": "E", "Н": "H",  # Cyrillic
    "а": "a", "с": "c", "е": "e",
    "Α": "A", "Β": "B", "Ε": "E", "Η": "H",  # Greek
})

QUOTES = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "´": "'", "`": "'"})


def clean_line(line):
    """Normalise a line without changing what a reader would see."""
    line = unicodedata.normalize("NFC", line)
    return line.replace("\ufeff", "").replace("\u00a0", " ").replace("\u200b", "").rstrip()


def comparable(text):
    """Form used to decide whether two pieces of text are the same answer."""
    text = unicodedata.normalize("NFKC", text).translate(QUOTES).casefold()
    text = " ".join(text.split())
    text = text.strip(" .,;:!?\"'()[]")
    # "a , b" and "a, b" are the same answer
    return re.sub(r"\s+([,;:.!?])", r"\1", text)


def join(first, more):
    return f"{first} {more}".strip()
