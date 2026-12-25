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

Next: vocabulary level and translations.
