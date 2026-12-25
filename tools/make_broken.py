"""Write samples/broken/: the good sample with exactly one thing broken in each copy.

Each case names the code that should report it, or None for a defect the tool is not able
to see. Those are kept on purpose, to show the limits.

    python tools/make_broken.py
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEST = (ROOT / "samples" / "grade8-good.txt").read_text(encoding="utf-8")
KEY = (ROOT / "samples" / "grade8-good.key.txt").read_text(encoding="utf-8")
OUT = ROOT / "samples" / "broken"


def swap(text, old, new):
    assert text.count(old) == 1, (old, text.count(old))
    return text.replace(old, new)


def in_test(old, new):
    return lambda test, key: (swap(test, old, new), key)


def in_key(old, new):
    return lambda test, key: (test, swap(key, old, new))


def both(*changes):
    def apply(test, key):
        for change in changes:
            test, key = change(test, key)
        return test, key
    return apply


def letters(wanted):
    """Reorder options so that question n is answered by wanted[n-1]; key stays right."""
    def apply(test, key):
        lines = key.strip().splitlines()
        out = []
        for line, letter in zip(lines, wanted):
            number, rest = line.split(". ", 1)
            old, _, tail = rest.partition(" | ")
            test = _exchange(test, int(number), old, letter)
            out.append(f"{number}. {letter} | {tail}")
        return test, "\n".join(out) + "\n"
    return apply


def _exchange(test, number, first, second):
    """Swap the texts of two options of one question."""
    import re
    if first == second:
        return test
    start = test.index(f"\n{number}. ") + 1
    end = test.index("\nVI:", start)
    block = test[start:end]
    found = dict()
    pattern = r"(?<![\w.])([A-D])\. (.*?)(?=\s{2,}[A-D]\. |\n|$)"
    for match in re.finditer(pattern, block):
        found[match.group(1)] = match.group(2).rstrip()
    assert set(found) == set("ABCD"), (number, found)
    texts = {first: found[second], second: found[first]}
    block = re.sub(pattern, lambda m: f"{m.group(1)}. {texts.get(m.group(1), m.group(2))}",
                   block)
    return test[:start] + block + test[end:]


Q1 = "A. get      B. gets      C. got      D. getting"
Q7 = "A. can      B. should    C. would    D. did"

# (folder, what is broken, expected code or None, question or None, change)
CASES = [
    # options
    ("01-same-option-twice", "Q1 offers 'gets' twice.", "O001", 1,
     in_test("D. getting", "D. gets")),
    ("02-same-option-new-case", "Q2 offers 'went' and 'Went.'.", "O001", 2,
     in_test("D. going", "D. Went.")),
    ("03-two-ways-to-write-it", "Q7 offers 'don't' and 'do not'.", "O002", 7,
     in_test(Q7, "A. don't    B. should    C. do not   D. did")),
    ("04-must-and-have-to", "Q7: 'must' and 'have to' are both offered.", "O005", 7,
     in_test(Q7, "A. must     B. should    C. would    D. have to")),
    ("05-start-to-or-ing", "Q5 offers both 'to play' and 'playing' after 'started'.", "O005", 5,
     both(in_test("Somebody ____ the piano", "Somebody started ____ the piano"),
          in_test("A. play     B. plays     C. played   D. is playing",
                  "A. play     B. to play   C. played   D. playing"),
          in_key("5. D | is playing", "5. D | playing"))),
    ("06-empty-option", "Q3 option B has no text.", "O003", 3, in_test("B. a         C", "B.           C")),
    ("07-letter-used-twice", "Q4 has two options lettered B.", "O004", 4,
     in_test("C. cheaper  D. the cheap", "C. cheaper  B. the cheap")),
    ("08-all-of-the-above", "Q10 has 'All of the above'.", "O006", 10,
     in_test("D. at weekends", "D. All of the above")),
    ("09-article-clue", "'an ____' leaves one possible option.", "O008", 9,
     both(in_test("9. Where is the garden?", "9. The garden is next to an ____."),
          in_test("A. behind the library      B. next to the gate",
                  "A. office                  B. gate"),
          in_test("C. in front of the office  D. near the river",
                  "C. library                 D. river"),
          in_test("VI: Khu vườn ở đâu?", "VI: Khu vườn nằm cạnh một văn phòng."),
          in_key("9. A | behind the library", "9. A | office"))),
    ("10-question-repeated", "Q11 is a copy of Q10.", "Q001", 11,
     both(in_test("11. What is the garden like in spring?\nA. It is empty.          B. It is very noisy.\nC. It is full of flowers.   D. It is closed.\nVI: Vào mùa xuân, khu vườn trông như thế nào?",
                  "11. When do students water the vegetables?\nA. every Monday    B. every Friday\nC. every morning   D. at weekends\nVI: Học sinh tưới rau vào khi nào?"),
          in_key("11. C | It is full of flowers.", "11. B | every Friday"))),
    # key
    ("11-answer-missing", "The key stops before Q12.", "K001", 12,
     in_key("12. D | some teachers\n", "")),
    ("12-answer-for-no-question", "The key has a Q13.", "K002", 13,
     in_key("12. D | some teachers\n", "12. D | some teachers\n13. A\n")),
    ("13-two-answers", "Q4 is keyed twice with different letters.", "K003", 4,
     in_key("4. C | cheaper | Comparative with \"than\".\n",
            "4. C | cheaper | Comparative with \"than\".\n4. B\n")),
    ("14-letter-not-there", "Q6 is keyed E.", "K004", 6, in_key("6. A |", "6. E |")),
    ("15-letter-and-words-disagree", "Options were reordered but the key was not.", "K005", 1,
     in_test(Q1, "A. gets     B. get       C. got      D. getting")),
    ("16-explanation-disagrees", "Q8 explanation names another letter.", "K006", 8,
     in_key("First conditional.", "First conditional, so the answer is B.")),
    ("17-lookalike-letter", "Q2 key uses a Cyrillic A.", "P005", 2,
     in_key("2. A |", "2. \u0410 |")),
    # distribution
    ("18-one-letter-too-often", "B is the answer 6 times in 12.", "B001", None,
     letters("BABCBDBABCBD")),
    ("19-a-letter-never-used", "D is never the answer.", "B002", None, letters("BACBCABACBCA")),
    ("20-four-in-a-row", "Four C answers in a row.", "B003", 3, letters("BACCCCABDADB")),
    ("21-abcd-cycle", "The key runs ABCDABCD.", "B004", None, letters("ABCDABCDABCD")),
    # vocabulary
    ("22-hard-word-in-question", "'commute' is far above grade 8.", "V001", 1,
     in_test("My grandmother usually ____ up", "My grandmother, before her commute, usually ____ up")),
    ("23-hard-word-in-option", "An option uses 'deteriorating'.", "V002", 11,
     in_test("A. It is empty.", "A. It is deteriorating.")),
    ("24-hard-word-in-passage", "The passage uses 'biodiversity'.", "V002", None,
     in_test("full of flowers, and some", "full of flowers and biodiversity, and some")),
    ("25-spelling-slip", "'libary' for 'library' in the passage.", "V002", None,
     in_test("behind the library. Every", "behind the libary. Every")),
    # translations
    ("26-no-translation", "Q4 has no translation.", "T001", 4,
     in_test("VI: Cái túi này rẻ hơn cái kia.\n", "")),
    ("27-passage-not-translated", "The passage has no translation.", "T005", None,
     in_test("VI: Trường chúng tôi có một khu vườn nhỏ phía sau thư viện. Thứ Sáu hằng tuần, học sinh\ntưới rau và nhặt rác. Vào mùa xuân, khu vườn đầy hoa, và một số thầy cô ăn trưa ở đó.\n", "")),
    ("28-placeholder", "Q6 translation says TODO.", "T002", 6,
     in_test("VI: Tôi đã sống ở ngôi làng này từ năm 2019.", "VI: TODO")),
    ("29-no-diacritics", "Q7 typed without Vietnamese marks.", "T003", 7,
     in_test("VI: Bạn nên đội mũ bảo hiểm khi đi xe máy.", "VI: Ban nen doi mu bao hiem khi di xe may.")),
    ("30-blank-left-in", "Q1 translation keeps the blank.", "T004", 1,
     in_test("thường thức dậy lúc", "thường ____ lúc")),
    ("31-half-translated", "The passage translation stops after one sentence.", "T006", None,
     in_test(" Thứ Sáu hằng tuần, học sinh\ntưới rau và nhặt rác. Vào mùa xuân, khu vườn đầy hoa, và một số thầy cô ăn trưa ở đó.", "")),
    ("32-pasted-twice", "Q12 has Q11's translation.", "T007", 12,
     in_test("VI: Đôi khi ai ăn trưa trong vườn?", "VI: Vào mùa xuân, khu vườn trông như thế nào?")),
    ("33-wrong-year", "2019 became 2018 in the translation.", "T008", 6,
     in_test("từ năm 2019", "từ năm 2018")),
    # outside what the tool can see
    ("34-wrong-key-letter", "Q2 is keyed B ('go') with no answer text.", None, 2,
     in_key("2. A | went | \"yesterday\" asks for the past simple.", "2. B")),
    ("35-two-right-answers", "Q6: 'have lived' and 'have been living' both fit.", None, 6,
     both(in_test("I have lived in this village ____ 2019.", "I ____ in this village since 2019."),
          in_test("A. since    B. for       C. from     D. in",
                  "A. have lived  B. have been living  C. live  D. living"),
          in_test("Tôi đã sống ở ngôi làng này từ năm 2019.", "Tôi sống ở ngôi làng này từ năm 2019."),
          in_key("6. A | since", "6. A | have lived"))),
    ("36-no-right-answer", "Q2 has no correct option.", None, 2,
     both(in_test("A. went     B. go ", "A. gone     B. go "), in_key("2. A | went", "2. A | gone"))),
    ("37-wrong-meaning", "Q2 translation says 'will go'.", None, 2,
     in_test("Sáng hôm qua chúng tôi đã đi chợ.", "Sáng mai chúng tôi sẽ đi chợ.")),
    ("38-hard-meaning-of-easy-word", "'address' used as a verb meaning to deal with.", None, 8,
     both(in_test("we ____ at home.", "we ____ at home to address it."),
          in_test("chúng tôi sẽ ở nhà.", "chúng tôi sẽ ở nhà để giải quyết việc đó."))),
    ("39-real-word-typo", "'form' for 'from' in an option.", None, 6,
     in_test("C. from     D. in", "C. form     D. in")),
    ("40-answer-in-the-question", "Q9's own wording contains its answer.", None, 9,
     in_test("9. Where is the garden?", "9. Where is the garden behind the library?")),
    ("41-grammar-above-grade", "Inverted conditional is not grade 8 grammar.", None, 8,
     in_test("If it rains tomorrow, we ____ at home.", "Should it rain tomorrow, we ____ at home.")),
]


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    for folder, defect, code, question, change in CASES:
        test, key = change(TEST, KEY)
        assert (test, key) != (TEST, KEY), folder
        target = OUT / folder
        target.mkdir(parents=True)
        (target / "test.txt").write_text(test, encoding="utf-8", newline="\n")
        (target / "key.txt").write_text(key, encoding="utf-8", newline="\n")
        truth = {"defect": defect, "code": code, "question": question}
        (target / "expected.json").write_text(
            json.dumps(truth, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8", newline="\n")
    print(f"wrote {len(CASES)} cases to {OUT}")


if __name__ == "__main__":
    main()
