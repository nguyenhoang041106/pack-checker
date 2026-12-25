# pack-checker

Checks an English test and its answer key before they go to a student: repeated or
possibly double-correct options, mistakes in the key, an uneven or patterned key, words
above the target grade, and missing Vietnamese translations.

A command-line tool. Python 3.9 or newer, standard library only, no network, no API key.

**It reads the shape of a test, not its meaning.** It cannot tell that a keyed answer is
simply wrong. A clean result does not mean the test is right.

## Try it

From this folder, on Windows, macOS or Linux (use `py` or `python3` if `python` is not
found):

```
python -m packcheck samples/demo/test.txt samples/demo/key.txt
```

```
packcheck: test.txt
grade 8, 12 questions
Keyed answers: A 3, B 3, C 3, D 3

ERRORS (3)
  Q1   O001  Options A and B are the same: 'gets'. (test.txt line 8)
  Q2   K005  The key says B, but its answer text 'went' is option A. (key.txt
             line 2)
  Q8   T001  No translation. (test.txt line 35)

WARNINGS (2)
  Q7   O005  Options A and B ('must' and 'have to') may both be correct.
             (test.txt line 32)
  Q9   V001  'magnificent' is B1, above grade 8 (limit A2): question 9.

Result: 3 errors, 2 warnings, 0 notes
Rules only: a clean result does not mean the answers are right.
```

To have a `packcheck` command: `pip install .`

## Everyday use

| Want | Command |
|---|---|
| Check a Word file and its key | `python -m packcheck test.docx key.txt` |
| Key typed at the end of the test | `python -m packcheck test.txt` |
| Do not report words taught in class | add `--allow words.txt` |
| Only flag words two or more levels up | add `--word-margin 1` |
| English-only test | add `--no-translations` |
| Save a report | add `--format md > report.md` |
| Catch wrong or double answers | see below |

**The second solver.** Rules cannot see a wrong key, two right answers or no right
answer. Another person can:

```
python -m packcheck test.txt key.txt --blind-sheet > sheet.txt
# they fill in the letters at the bottom of sheet.txt and save those lines as solved.txt
python -m packcheck test.txt key.txt --second-key solved.txt
```

Every disagreement with your key is listed.

## How well it works

See [docs/catch-report.md](docs/catch-report.md). On 36 broken tests written by a
separate agent that had not seen the code, the first run flagged 27 and missed 9, and
raised a false alarm on 8 of 10 fault-free tests. After fixes made in response, the same
set gives 30 flagged and 6 of 10 false alarms, but those later figures are not blind.
Most false alarms are words one level above the grade.

## More

- [docs/format.md](docs/format.md): how to type a test and a key
- [docs/how-it-works.md](docs/how-it-works.md): how it works, limits, likely questions
- [docs/decisions.md](docs/decisions.md): what was chosen and why
- [PROGRESS.md](PROGRESS.md): milestones

Word lists and their licences: [packcheck/data/NOTICE.md](packcheck/data/NOTICE.md).

## Tests

```
python -m unittest
python tools/scoreboard.py
```
