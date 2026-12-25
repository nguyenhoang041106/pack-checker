# Progress

## Milestone 1: reading the test and checking the key (25 Dec 2026)

Done and tested:
- Reads a plain-text test (headers, questions, options on one or more lines, passages,
  translations) and a key in the common forms. No line is dropped silently.
- Key checks: missing, extra, repeated or conflicting entries, letter that is not an
  option, answer text or explanation that disagrees with the letter, second-solver
  comparison.
- Command line with text, Markdown and JSON output; exit codes 0, 1, 2.

## Milestone 2: options and answer distribution (25 Dec 2026)

Done and tested:
- Identical options, the same words written two ways, empty options, wrong option
  letters, pairs that may both be correct, "all of the above", a much longer keyed
  option, an article that gives the answer away, repeated questions.
- Keyed letters: too many or too few of one letter, long runs, repeating patterns.

## Milestone 3: vocabulary and translations (25 Dec 2026)

Done and tested:
- Words above the grade (grades 6-9 limit A2, 10-12 limit B1), words the list does not
  know, allowed words from the test header or a file.
- Translations missing, placeholder, not Vietnamese, with the blank left in, far too
  short, copied between questions, or with a changed number.
- Word forms checked against the separate library lemminflect (see docs/decisions.md).

## Milestone 4: broken tests and what they show (25 Dec 2026)

Done and tested:
- `samples/broken/`: the good sample with one thing broken in each copy, including 8
  defects the tool cannot see. `tools/scoreboard.py` reports caught and missed.
- Result on this set: 31 of 33 claimed defects flagged, 2 only noted; 0 of 8 others.

## Milestone 5: Word files and a second solver (25 Dec 2026)

Done and tested:
- `.docx` input with the standard library: paragraphs, tables (including a key drawn as
  a grid), automatic list numbers. Pictures, text boxes, symbols and footnotes are
  reported as not read. Checked against files made by python-docx and by LibreOffice.
- `--blind-sheet` prints the test with no key and no translations, for a second solver;
  `--second-key` compares their answers. `--show-text` shows what was read.


## Milestone 6: the blind set and what it showed (25 Dec 2026)

Done and tested:
- 36 broken and 10 fault-free tests written by a separate agent. First run, unchanged
  code: 27 of 36 flagged, 8 of 10 fault-free tests raised a false alarm.
- Fixed false alarms from pronunciation items, listed phrases, compounds and word-form
  options; added longer key patterns, a missing-sentence check and a lost-negation check.
  Same set afterwards (no longer blind): 30 of 36, 6 of 10, or 2 of 10 with
  `--word-margin 1`.
- Fixed two cases where a very long line made the tool appear to hang.

## Milestone 7: documents, demo and a second set of unseen tests (25 Dec 2026)

Done and tested:
- README, `docs/how-it-works.md`, a small demo test, screenshots of real output.
- A separate reviewer wrote 29 broken and 8 fault-free tests, then was stopped before
  reporting. First run on them: 23 of 29 flagged; 8 of 8 fault-free tests raised something.
- Fixed from those runs: typing without spaces, marked parts of words, ordinals, numbers
  written two ways, answer marks left in the test, the second-solver sheet.
- Same set afterwards (not blind): 25 of 29, 8 of 8 (5 with `--word-margin 1`).

Not done at this milestone: the independent code review did not finish.

## Milestone 8: published (25 Dec 2026)

- The repository was created by the owner and the history pushed to `main`.
- Added a test workflow for Linux and Windows on Python 3.9 and 3.13.
- Fixed: the tool did not start on Python 3.9, although 3.9 was stated as supported.

Open: independent code review; a trial on a real test.
