# How it works

## In one paragraph

You give the tool two text files: the test and the key. It first turns them into a list
of questions, options, passages, translations and answers. Then a handful of small,
separate checks look at that list, and each one reports what it finds with a code, a
question number and a line number. Nothing is sent anywhere and nothing is guessed by a
language model: every message comes from a rule you can read.

## The path of a test

1. **Read the file** (`reading.py`, `docx.py`). Plain text, or a Word file, which is a
   zip archive of XML.
2. **Parse it** (`parse.py`). Line by line: is this a question, an option line, a
   translation, a passage, a heading? A line that fits nothing is reported, never
   silently dropped.
3. **Run the checks** (`checks/`).
4. **Print the report** (`report.py`) as text, Markdown or JSON.

## The checks

| Codes | Looks at | How |
|---|---|---|
| P | The layout | Numbering gaps, stray option lines, unread Word content, look-alike letters |
| K | The key | Every question has one answer, the letter exists, the answer text and explanation agree with the letter |
| O, Q | Options and repeats | Identical text; the same words or numbers written two ways; a short list of interchangeable words; an answer mark left in the test |
| B | Spread of answers | Counts per letter, runs of four, repeating patterns |
| V | Vocabulary | Each word is reduced to its dictionary form and looked up in a list with a CEFR level |
| T | Translations | Present, written with Vietnamese marks, not far shorter, numbers and "not" kept |

The first letter of a code tells you the family. `--ignore V002` switches one code off.

**Errors** are wrong whatever you meant. **Warnings** need your eyes. **Notes** are hints.

## Vocabulary levels

The word lists give each word a level from A1 to C2. Vietnam's school curriculum aims at
level 1, 2 and 3 by the end of primary, lower secondary and upper secondary, taken here
as A1, A2 and B1. So grade 8 may use A1 and A2 words. To find "studies" the tool tries
"study"; irregular forms such as "went" come from a table.

## What is not read in Word files

Text in pictures or text boxes, inserted symbols and footnotes. The tool says so when it
finds them. Old `.doc` files and PDF are refused: save them as `.docx`.

## Limits

- It does not understand sentences. A wrong key, two right answers, no right answer, a
  wrong translation or a wrong grammar level pass unnoticed unless a second solver or a
  reader catches them.
- "May both be correct" covers only a short list of word pairs.
- A word is judged at its easiest level, whatever meaning the sentence uses.
- The word list was made for learners in Japan. Some words taught early in Vietnam
  count as hard, and the other way round.
- The grade-to-level mapping gives grade 6 and grade 9 the same limit.
- Translation checks look at shape. They cannot say a translation is good.

## Questions an interviewer may ask

The answers are short on purpose. Read the code behind each one before using it, so that
follow-up questions can be answered too.

**Why rules and not a language model?**
The same input gives the same output, each message can be traced to one rule, and it
costs nothing to run. A model could judge meaning, but it can also be confidently wrong,
and then the checker needs its own checker.

**How do you know it works?**
Two ways. Unit tests show each rule does what it was written to do. A second set of
broken tests was written by a separate agent that had not seen the code; its first run is
saved unchanged (27 of 36 flagged, 8 of 10 clean tests with a false alarm). Another
agent wrote a second set later: 23 of 29 flagged, and every one of 8 clean tests raised
something, one of them fairly. Both sets are small and machine-written, so they are a
rough indication and not a measured accuracy.

**Why report that figure instead of the better one?**
Once the code has been changed because of a test, that test can no longer show how the
code behaves on something new.

**What was the hardest part?**
The balance between missing a fault and crying wolf. A vocabulary list from another
country flags words that are normal here. Lowering the sensitivity hides real faults, so
the strict setting is the default and `--word-margin` and `--allow` are the ways to relax
it.

**What happens with a file it cannot understand?**
It stops with a message and exit code 2 if the file cannot be read, and reports each line
it cannot place. It does not call unread text clean.

**What did outside tests find that your own did not?**
Ordinary sloppy typing: "1.Scientists" with no space was not read as a question, and
"h[ea]d" was read as two words. Tests written by the author of a parser tend to be typed
the way the parser expects.

**Was there a serious bug?**
Random input showed that one very long line kept the program busy for more than a minute:
a text pattern was retrying from every character. Making each pattern look at one word,
or a short stretch, fixed it, and there is a test with a time limit.

**What would you do next?**
Use it on real tests for some weeks and collect the false alarms; add a list of words
taught at each grade from the Vietnamese syllabus, if a suitably licensed one exists; and
only then consider an optional model-based second solver.

**Where could someone be misled?**
By reading "0 errors" as "the test is correct". The report ends with a line saying that
it is not.
