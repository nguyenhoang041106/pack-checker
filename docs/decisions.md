# Decisions

Each entry says what was chosen and why. Dates are 2026.

## 25 Dec: scope and shape

- **Command-line tool in Python, standard library only.** It has to run on a Windows
  laptop with a plain Python install, with no API keys and no paid services.
- **Rules, not a language model.** A rule gives the same answer every run and can be
  explained. The cost is that it cannot judge meaning. The limits are measured with the
  broken-test set and stated openly.
- **The parser never drops a line silently.** A line it cannot place becomes a finding.
  A checker that skips what it does not understand would report "clean" for text it never
  read.
- **Two plain-text input files, a test and a key.** Easy to type, easy to diff, and the
  way tests are usually written. A key may also sit at the end of the test under
  "ANSWER KEY" or "Đáp án".
- **Errors and warnings are separate.** An error is wrong whatever the teacher intended
  (two identical options, a key letter that does not exist). A warning needs a human to
  look (an uneven key, a hard word).
- **No website and no HTML report.** The request ruled out a website. Screenshots in
  `docs/screenshots/` are pictures of real terminal output.
- **No licence file for the code.** Choosing a licence is the owner's decision. The word
  lists keep their own terms (`packcheck/data/NOTICE.md`).

## 25 Dec: vocabulary levels

- **Word list: CEFR-J Vocabulary Profile 1.5 (A1 to B2) and Octanove 1.0 (C1, C2)**, from
  github.com/openlanguageprofiles/olp-en-cefrj, commit d4e45b7. It is openly licensed,
  published by others, and not taken from a textbook.
- **Grade to level: grades 3-5 to A1, 6-9 to A2, 10-12 to B1.** Vietnam's 2018 English
  curriculum (Circular 32/2018/TT-BGDĐT) targets level 1 at the end of primary school,
  level 2 at the end of lower secondary and level 3 at the end of upper secondary.
  Treating levels 1, 2 and 3 as A1, A2 and B1 follows the design of Vietnam's six-level
  framework, which mirrors the CEFR.
- **Weak point of that mapping:** the level is the goal for the END of a stage, so grade 6
  and grade 9 get the same limit. The list is also built for Japanese learners, not from
  the Vietnamese curriculum. A flagged word means "check this", not "wrong".

## 25 Dec: repository and commits

- `nguyenhoang041106/pack-checker` could not be attached (GitHub reported no access, and
  the repository list did not show it), so the project is built locally.
- Author and committer are `Nguyễn Hoàng` with the GitHub noreply address. Commit signing
  is turned off in this repository because the build machine would have signed with a key
  that is not the owner's.

## 25 Dec: answer distribution

- **A letter may be 40% away from an even share** (6 to 14 of 40, 1 to 5 of 12), rounded
  outwards. `--balance-tolerance` changes it. A plain rule was chosen over a statistical
  test because a teacher can check it by counting.
- **Not judged under 12 questions.** A short key is uneven by chance.
- **Four or more of the same letter in a row** is flagged, as is a repeating pattern over
  8 or more answers. A truly random key would sometimes do the first; test writers
  normally avoid it because students notice.

## 25 Dec: ambiguous options

- The tool cannot read for meaning, so "two answers may be right" comes from a short list
  of interchangeable words (modals, relative pronouns, a few synonyms), the infinitive or
  -ing choice after verbs like "start", and `--second-key` (a second person or solver who
  answers without seeing the key). The list is deliberately small: a long synonym list
  would warn on most vocabulary questions.

## 25 Dec: how vocabulary is judged

- **The easiest level of a word counts.** The tool does not know which meaning or part of
  speech a sentence uses, so it takes the lowest one. It will miss a hard meaning of an
  easy word.
- **Word forms are handled by rules and a table of irregular forms**, not by a library, to
  keep the tool dependency-free. The rules were checked against the separate library
  lemminflect: of 10,393 inflected forms of listed words, 76 are not recognised (rare or
  old plurals such as "formulae") and 2 are rated harder than their base word.
- **"goed", "buyed", "childs" and similar are treated as unknown words**, so a slip in a
  sentence shows up.
- **Three levels are corrected:** "sometimes", "foot" and "finger" are B1 in the CEFR-J
  list and are treated as A1. "cannot", "goodbye", "bye", "Mr", "Mrs", "Ms" and "etc" are
  added. Other words that look hard for a Japanese-based list but easy in Vietnam
  ("motorbike", "helmet", "rubbish") are left as published; use `Allow:` or `--allow`.
- **Names are skipped** when a word has a capital in the middle of a sentence, has 's, or
  is written with Vietnamese marks. A name that only ever starts a sentence is listed as
  an unknown word.

## 25 Dec: translations

- **Only shape is checked:** present, not a placeholder, written with Vietnamese marks, no
  blank left, not far too short, not copied from another item, numbers kept. Meaning is
  not checked.
- **Questions with no sentence** (pronunciation and stress items) need no translation.
- **Options need no translation.**

## 25 Dec: what counts as "caught"

- **A case is caught only if an error or a warning names it.** A note is counted
  separately, because a tired reader skips notes.
- **Unknown words:** a lower-case word that is not in the list is a warning (a typo or a
  rare word). A capitalised one at the start of a sentence is a note, because it is
  usually a name. This changed after "biodiversity" passed with only a note.
- **Two sets of broken tests:** one written with the checks, and one written by a separate
  agent that never saw the code. The first shows that the rules work as designed; only the
  second says much about real use.

## 25 Dec: improvements after the core

- **Word files.** Tests are often kept as .docx. They are read with the standard library,
  so nothing has to be installed. PDF is not read: it would need another package and the
  layout is easy to misread.
- **Blind sheet and second key.** The defects rules cannot see (a wrong key, two right
  answers, no right answer) are exactly what a second solver finds. The sheet leaves out
  translations because they are written with the answers filled in.

## 25 Dec: changes made after the first blind run

The first run on the separate set is in `blind-run-1.md`: 27 of 36 flagged, and 8 of 10
fault-free tests raised an error or warning, all from the word-level checks. Everything
below was changed after seeing those results, so later numbers on that set are not blind.

- **Letter groups such as (-ed) and (oo) are not checked as words.**
- **A word listed only inside a phrase** ("according to", "ought to") takes the phrase's
  level.
- **Two easy nouns written as one** ("bedtime") is a note. Cost: a missing space between
  two such words is also only a note.
- **An unknown word used only as a wrong option, beside another form of the same word,**
  is a note: word-form questions offer forms that do not exist. Cost: a typo in such an
  option is only a note.
- **`--word-margin` was added, and its default stays 0.** With 1, the blind set's
  fault-free alarms drop from 6 to 2 of 10, but one planted hard word becomes only a
  note. The default stays strict because a missed word goes to students, while an extra
  line costs the teacher a few seconds.
- **Longer key patterns** (period up to 6, such as ABCDCB) are reported when they run for
  12 or more answers. In 100,000 random keys of 40 answers, some pattern was reported in
  3.0% (2.3% with the old rule).
- **Two translation checks were added:** a passage with fewer sentences and few words in
  Vietnamese, and an English "not" or "never" with no Vietnamese negative word.

Still missed on that set, and left so: two correct answers that need the meaning of the
sentence or the passage, a key that contradicts the passage, two odd sounds in a
pronunciation item, and a letters-only key that points at the wrong form. All need
understanding or pronunciation data. The second-solver option is the way to find them.

## 25 Dec: damaged input

- **Very long lines made two patterns take over a minute.** Random input testing found
  this. Each pattern now looks only a short way back or at one word at a time.
- **More than 8 options on one question** is reported once, and the options are not
  compared pair by pair.

## 25 Dec: the second set of unseen tests

The independent reviewer was told to write its own broken tests before reading the code.
It was stopped before it could report, so there is no review from it; its tests were left
behind and are in `samples/review/`. The first run on them is in `blind-run-2.md`: 23 of
29 flagged, and all 8 fault-free tests raised something (one fairly: a repeating key).
Changed in response:

- **Numbers and letters may be typed without a space** ("1.Scientists", "A.go"). For
  options this applies only when the first option is typed that way, so that an initial
  such as "C.Day" stays whole.
- **Brackets or underscores inside a word** (h[ea]d) are removed before words are read.
- **Ordinal numbers are A1.** The list left some out and rated "fifth" B1.
- **Vietnamese words quoted in English text are not reported.** Cost: a typo that adds an
  accent to an English word is missed.
- **Number words:** "seven" and "7" count as the same option, and a spelled English number
  that differs from the digits in the translation is reported.
- **An answer mark left in the test** (*, a tick, "(correct)") is a new error, O009.
- **The second-solver sheet keeps instructions and passage order.** It had dropped the
  instructions, which made pronunciation items unanswerable.

Left alone: a lost blank, a paraphrased translation from another question, two right
answers and a wrong bare letter (need meaning), and words the list rates above the grade.

## 25 Dec: publishing

- The repository now exists (it could not be reached during the build) and the owner
  approved the push.
- **A test workflow was added** so that Windows and the oldest supported Python are tried
  on every push; neither had been tried during the build.
- **No web page is deployed.** The request ruled out a website.
- **Python 3.9 failed** on import: type hints such as `int | None` need 3.10 unless
  evaluation is postponed. Fixed in `model.py`.
