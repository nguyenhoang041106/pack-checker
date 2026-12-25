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

Next: the blind evaluation set, then an independent review.
