"""Problems with the choices of a question, and questions that repeat each other."""
import re
from collections import Counter
from itertools import combinations

from ..model import Finding
from ..textutil import comparable

# British and American spellings of common school words.
SPELLING = {
    "colour": "color", "favourite": "favorite", "neighbour": "neighbor", "flavour": "flavor",
    "behaviour": "behavior", "labour": "labor", "honour": "honor", "harbour": "harbor",
    "humour": "humor", "centre": "center", "theatre": "theater", "metre": "meter",
    "litre": "liter", "fibre": "fiber", "travelling": "traveling", "travelled": "traveled",
    "traveller": "traveler", "cancelled": "canceled", "modelling": "modeling",
    "organise": "organize", "organisation": "organization", "realise": "realize",
    "recognise": "recognize", "apologise": "apologize", "analyse": "analyze",
    "programme": "program", "learnt": "learned", "dreamt": "dreamed", "burnt": "burned",
    "spelt": "spelled", "smelt": "smelled", "spoilt": "spoiled", "leapt": "leaped",
    "grey": "gray", "defence": "defense", "offence": "offense", "licence": "license",
    "practise": "practice", "cheque": "check", "catalogue": "catalog", "dialogue": "dialog",
    "jewellery": "jewelry", "pyjamas": "pajamas", "tyre": "tire", "plough": "plow",
    "mum": "mom", "okay": "ok", "towards": "toward", "amongst": "among", "whilst": "while",
}

# Words that can often replace each other in a school sentence. A pair here is a reason
# to look again, not proof that both answers are right.
INTERCHANGEABLE = [
    {"will", "shall"}, {"must", "have to", "has to"}, {"may", "might", "could"},
    {"who", "that"}, {"which", "that"}, {"because", "as", "since"},
    {"although", "though", "even though"}, {"big", "large"}, {"begin", "start"},
    {"begins", "starts"}, {"began", "started"}, {"quick", "fast"}, {"quickly", "fast"},
    {"finish", "complete"}, {"finished", "completed"}, {"maybe", "perhaps"},
    {"shut", "close"}, {"like", "love", "enjoy"}, {"likes", "loves", "enjoys"},
    {"speak", "talk"}, {"some", "several"}, {"many", "a lot of", "lots of"},
    {"much", "a lot of", "lots of"}, {"however", "nevertheless"},
    {"so", "therefore"}, {"too", "as well"}, {"such as", "like"},
]
TAKES_BOTH = {"start", "starts", "started", "begin", "begins", "began", "begun",
              "continue", "continues", "continued", "like", "likes", "liked", "love",
              "loves", "loved", "hate", "hates", "hated", "prefer", "prefers", "preferred"}

CONTRACTIONS = [
    (r"\bwon't\b", "will not"), (r"\bcan't\b", "can not"), (r"\bshan't\b", "shall not"),
    (r"\bcannot\b", "can not"), (r"n't\b", " not"), (r"'re\b", " are"), (r"'m\b", " am"),
    (r"'ve\b", " have"), (r"'ll\b", " will"),
]
CATCH_ALL = re.compile(
    r"^(?:(?:all|none|both|neither)\s+of\s+(?:the\s+)?(?:above|these|them)|"
    r"(?:both\s+)?[a-d]\s*(?:and|&|or)\s*[a-d](?:\s+are\s+(?:correct|right))?|"
    r"all\s+(?:are\s+)?(?:correct|right)|no\s+correct\s+answer|cả\s+.+)$", re.I)
BLANK = re.compile(r"_{2,}|\.{4,}|…{2,}")
MOST_OPTIONS = 8
NUMBERS = {word: str(n) for n, word in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve".split())}
MARKED = re.compile(r"^[*✓✔√]|[*✓✔√]$|\(\s*(?:correct|đúng|đáp án)\s*\)", re.I)


def same_form(text):
    """Reduce spellings and contractions that mean exactly the same words."""
    text = comparable(text)
    for pattern, full in CONTRACTIONS:
        text = re.sub(pattern, full, text)
    words = (SPELLING.get(word, word) for word in text.split())
    return " ".join(NUMBERS.get(word, word) for word in words)


def _swappable(first, second):
    """True if the two options differ only by words that can replace each other."""
    a, b = same_form(first), same_form(second)
    for group in INTERCHANGEABLE:
        if a in group and b in group:
            return True
    words_a, words_b = a.split(), b.split()
    if len(words_a) == len(words_b) > 1:
        differing = [(x, y) for x, y in zip(words_a, words_b) if x != y]
        if len(differing) == 1:
            x, y = differing[0]
            return any(x in group and y in group for group in INTERCHANGEABLE)
    return False


def _infinitive_and_ing(first, second):
    for infinitive, ing in ((first, second), (second, first)):
        found = re.fullmatch(r"to (\w+)", comparable(infinitive))
        if found:
            verb = found.group(1)
            stems = {verb + "ing", verb.removesuffix("e") + "ing", verb + verb[-1] + "ing"}
            if comparable(ing) in stems:
                return True
    return False


def _word_before_blank(stem):
    found = re.search(r"(?<![A-Za-z'])([A-Za-z']+)\s*(?:_{2,}|\.{4,}|…{2,})", stem)
    return found.group(1).casefold() if found else ""


def check_options(test, key_letters):
    out = []
    usual = Counter(len(q.options) for q in test.questions if q.options)
    usual = usual.most_common(1)[0][0] if usual else 0
    for question in test.questions:
        if question.options:
            _check_question(question, key_letters.get(question.number), usual, out)
    _check_repeats(test, out)
    return out


def _check_question(q, keyed, usual, out):
    def add(code, severity, message, line=None):
        out.append(Finding(code, severity, message, q.number, line or q.line))

    labels = [o.label for o in q.options]
    expected = [chr(ord("A") + i) for i in range(len(labels))]
    if len(labels) == 1:
        add("O004", "error", "Only one option.")
    elif labels != expected:
        add("O004", "error", f"Option letters are {', '.join(labels)}; expected "
            f"{', '.join(expected)}.")
    elif len(labels) < usual:
        add("O004", "warning", f"{len(labels)} options, but most questions have {usual}.")

    if len(labels) > MOST_OPTIONS:
        # Almost certainly lines from somewhere else; comparing every pair would be noise.
        add("O004", "error", f"{len(labels)} options. Is a question number missing?")
        return

    for option in q.options:
        if not comparable(option.text):
            add("O003", "error", f"Option {option.label} is empty.", option.line)
        elif CATCH_ALL.match(comparable(option.text)):
            add("O006", "warning", f"Option {option.label} is {option.text!r}. It breaks "
                "if the options are shuffled and can give the answer away.", option.line)

    marked = [o for o in q.options if MARKED.search(o.text.strip())]
    if marked and len(marked) <= len(q.options) / 2:
        for option in marked:
            add("O009", "error", f"Option {option.label} is marked as the answer in the "
                f"test itself: {option.text!r}.", option.line)

    filled = [o for o in q.options if comparable(o.text)]
    takes_both = _word_before_blank(q.stem) in TAKES_BOTH
    for first, second in combinations(filled, 2):
        pair = f"{first.label} and {second.label}"
        both = f"{first.text!r} and {second.text!r}"
        if comparable(first.text) == comparable(second.text):
            add("O001", "error", f"Options {pair} are the same: {first.text!r}.",
                second.line)
        elif same_form(first.text) == same_form(second.text):
            add("O002", "warning", f"Options {pair} are the same words written two ways: "
                f"{both}.", second.line)
        elif _swappable(first.text, second.text) or (
                takes_both and _infinitive_and_ing(first.text, second.text)):
            if keyed in (first.label, second.label):
                add("O005", "warning", f"Options {pair} ({both}) may both be correct.",
                    second.line)
            else:
                add("O005", "info", f"Options {pair} ({both}) mean about the same, so a "
                    "student can rule out both.", second.line)

    right = q.option(keyed) if keyed else None
    others = [o for o in filled if o is not right]
    if right and others:
        mean = sum(len(o.text) for o in others) / len(others)
        if len(right.text) >= 1.8 * mean and len(right.text) - mean >= 12:
            add("O007", "info", f"The keyed option {right.label} is much longer than the "
                "others, which gives it away.", right.line)
        _check_article(q, right, filled, add)


def _check_article(q, right, options, add):
    found = re.search(r"\b(a|an)\s*(?:_{2,}|\.{4,}|…{2,})", q.stem, re.I)
    if not found:
        return
    article = found.group(1).lower()

    def fits(option):
        # Spelling stands in for sound, so 'hour' and 'university' can fool this.
        return (comparable(option.text)[:1] in "aeiou") == (article == "an")

    ruled_out = [o.label for o in options if not fits(o)]
    if fits(right) and ruled_out:
        add("O008", "info", f"'{article}' before the blank rules out option "
            f"{', '.join(ruled_out)}. Write 'a(n)' or change those options.")


def _check_repeats(test, out):
    seen = {}
    for q in test.questions:
        stem = comparable(BLANK.sub("____", q.stem))
        options = tuple(sorted(comparable(o.text) for o in q.options))
        if not stem and not options:
            continue
        if (stem, options) in seen:
            out.append(Finding("Q001", "error", "Same question and options as question "
                               f"{seen[stem, options]}.", q.number, q.line))
            continue
        seen[stem, options] = q.number
        if len(stem.split()) >= 4:
            if stem in seen:
                out.append(Finding("Q001", "warning", "Same question text as question "
                                   f"{seen[stem]}.", q.number, q.line))
            else:
                seen[stem] = q.number
