"""How hard is an English word? Levels come from the CEFR-J and Octanove word lists."""
import csv
from functools import lru_cache
from pathlib import Path

LEVELS = ("A1", "A2", "B1", "B2", "C1", "C2")
DATA = Path(__file__).parent / "data"
FILES = ("cefrj-vocabulary-profile-1.5.csv", "octanove-vocabulary-profile-c1c2-1.0.csv")

# Basic words the published lists leave out, and three the CEFR-J list rates B1.
# See docs/decisions.md.
SUPPLEMENT = {"cannot": "A1", "goodbye": "A1", "bye": "A1", "mr": "A1", "mrs": "A1",
              "ms": "A1", "etc": "A2", "foot": "A1", "finger": "A1",
              "sometimes": "A1"}

# Ordinal numbers: the lists rate some of them B1 and leave others out.
SUPPLEMENT.update(dict.fromkeys("""first second third fourth fifth sixth seventh eighth ninth
tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth
nineteenth twentieth thirtieth fortieth fiftieth hundredth""".split(), "A1"))

# base form: irregular forms
_IRREGULAR = """
be am is are was were been being|have has had having|do does did done doing|
go goes went gone|say said|get got gotten|make made|know knew known|think thought|
take took taken|see saw seen|come came|give gave given|find found|tell told|
become became|leave left|feel felt|put|bring brought|begin began begun|keep kept|
hold held|write wrote written|stand stood|hear heard|let|mean meant|set|meet met|
run ran|pay paid|sit sat|speak spoke spoken|lie lay lain lying|lay laid|lead led|
read|grow grew grown|lose lost|fall fell fallen|send sent|build built|
understand understood|draw drew drawn|break broke broken|spend spent|cut|rise rose risen|
drive drove driven|buy bought|wear wore worn|choose chose chosen|seek sought|
throw threw thrown|catch caught|deal dealt|win won|forget forgot forgotten|hang hung|
strike struck|bear bore born borne|eat ate eaten|drink drank drunk|swim swam swum|
sing sang sung|ring rang rung|sink sank sunk|fly flew flown|blow blew blown|
ride rode ridden|hide hid hidden|bite bit bitten|shake shook shaken|steal stole stolen|
freeze froze frozen|wake woke woken|fight fought|sleep slept|sweep swept|weep wept|
teach taught|sell sold|shoot shot|shine shone|show shown|sew sewn|swing swung|
dig dug|stick stuck|sting stung|bend bent|lend lent|lose lost|light lit|slide slid|
feed fed|bleed bled|flee fled|speed sped|bind bound|wind wound|grind ground|
tear tore torn|swear swore sworn|shrink shrank shrunk|spring sprang sprung|
dream dreamt|learn learnt|burn burnt|spell spelt|smell smelt|spoil spoilt|leap leapt|
kneel knelt|leap leapt|creep crept|overcome overcame|forgive forgave forgiven|
mistake mistook mistaken|hurt|hit|cost|shut|quit|bet|spread|cast|burst|
child children|man men|woman women|person people|foot feet|tooth teeth|goose geese|
mouse mice|louse lice|ox oxen|leaf leaves|life lives|criterion criteria|
phenomenon phenomena|cactus cacti|
arise arose arisen|beat beaten|bid bade bidden|breed bred|forbid forbade forbad forbidden|
foresee foresaw foreseen|withdraw withdrew withdrawn|lean leant|babysit babysat|bend bent|
crisis crises|analysis analyses|emphasis emphases|curriculum curricula|index indices|
panic panicked panicking|nucleus nuclei|focus foci|maximum maxima|minimum minima|formula formulae|
good better best|well better best|bad worse worst|far farther farthest further furthest|
little less least|many more most|much more most|old elder eldest
"""
IRREGULAR = {}
for _group in _IRREGULAR.replace("\n", "").split("|"):
    _base, *_forms = _group.split()
    for _form in _forms:
        IRREGULAR.setdefault(_form, set()).add(_base)

# Verbs that never take -ed, so that "goed" or "buyed" is reported instead of accepted.
_STRONG = """go buy eat come take see make give run swim write drink teach catch think bring
find know grow throw fall feel keep leave sleep meet sit stand tell say get break speak
drive ride sing begin choose wear win send spend build hold hear lose sell""".split()
WRONG_FORMS = {form for verb in _STRONG
               for form in (verb + "ed", verb + "d" if verb.endswith("e") else verb + "ed",
                            verb + verb[-1] + "ed")} | {"childs", "tooths"}


def candidates(word):
    """(possible base form, part of speech it must be, or None) for one surface form."""
    out = [(word, None)]
    out += [(base, None) for base in IRREGULAR.get(word, ())]
    for prefix in ("mis", "over", "under", "re", "out", "un", "up"):
        rest = word.removeprefix(prefix)
        if rest != word:
            out += [(prefix + base, None) for base in IRREGULAR.get(rest, ())]
    if word.endswith("men"):
        out.append((word[:-3] + "man", None))  # fishermen
    if word.endswith("children"):
        out.append((word[:-3], None))  # grandchildren

    def stems(cut, pos):
        stem = word[:-cut]
        if len(stem) < 2:
            return
        out.append((stem, pos))
        out.append((stem + "e", pos))
        if stem[-1] == stem[-2]:
            out.append((stem[:-1], pos))  # stopped -> stop
        if stem.endswith("i"):
            out.append((stem[:-1] + "y", pos))  # studied -> study

    if word.endswith("s"):
        out.append((word[:-1], None))
        if word.endswith("es"):
            out.append((word[:-2], None))
        if word.endswith("ies"):
            out.append((word[:-3] + "y", None))
        if word.endswith("ves"):
            out += [(word[:-3] + "f", None), (word[:-3] + "fe", None)]
    if word.endswith("ed"):
        stems(2, "verb")
    if word.endswith("ing"):
        stems(3, "verb")
        if word.endswith("ying"):
            out.append((word[:-4] + "ie", "verb"))
    if word.endswith("er"):
        stems(2, "adj")
    if word.endswith("est"):
        stems(3, "adj")
    if word.endswith("ly"):
        out.append((word[:-2], "adj"))
        if word.endswith("ily"):
            out.append((word[:-3] + "y", "adj"))
        if word.endswith("ally"):
            out.append((word[:-4], "adj"))
        if word.endswith(("bly", "ply", "tly")):
            out.append((word[:-1] + "e", "adj"))  # possibly -> possible
    return out


class Lexicon:
    def __init__(self, entries):
        """entries: iterable of (headword, part of speech, level)."""
        self.words = {}  # word -> {part of speech: easiest level index}
        for headword, pos, level in entries:
            if level not in LEVELS:
                continue
            rank = LEVELS.index(level)
            for spelling in headword.split("/"):
                by_pos = self.words.setdefault(spelling.strip().casefold(), {})
                by_pos[pos] = min(rank, by_pos.get(pos, rank))

        # 'according' and 'ought' are listed only inside 'according to' and 'ought to'.
        phrases = [(w, levels) for w, levels in self.words.items() if " " in w]
        alone = set(self.words)
        for phrase, levels in phrases:
            for part in phrase.split():
                if part not in alone:
                    by_pos = self.words.setdefault(part, {})
                    for pos, rank in levels.items():
                        by_pos[pos] = min(rank, by_pos.get(pos, rank))

    def compound(self, word):
        """True for a word made of two easy nouns, such as 'bedtime'."""
        def noun(part):
            return self.words.get(part, {}).get("noun", len(LEVELS)) <= LEVELS.index("A2")
        return any(noun(word[:i]) and noun(word[i:]) for i in range(3, len(word) - 2))

    def level(self, word):
        """The easiest level of the word or of a form it can come from, or None."""
        word = word.casefold()
        if word in WRONG_FORMS and word not in self.words:
            return None
        ranks = []
        for base, needed in candidates(word):
            by_pos = self.words.get(base)
            if not by_pos:
                continue
            if needed == "verb":
                allowed = [r for p, r in by_pos.items() if "verb" in p and p != "adverb"
                           or p in ("modal auxiliary",)]
            elif needed == "adj":
                allowed = [r for p, r in by_pos.items() if p in ("adjective", "adverb")]
            else:
                allowed = list(by_pos.values())
            ranks += allowed
        return LEVELS[min(ranks)] if ranks else None


@lru_cache(maxsize=1)
def default_lexicon():
    entries = []
    for name in FILES:
        with open(DATA / name, encoding="utf-8-sig", newline="") as handle:
            entries += [(row["headword"], row["pos"], row["CEFR"])
                        for row in csv.DictReader(handle)]
    entries += [(word, "other", level) for word, level in SUPPLEMENT.items()]
    return Lexicon(entries)
