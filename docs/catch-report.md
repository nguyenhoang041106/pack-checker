# What the checker catches and misses

Made by `python tools/scoreboard.py --write docs/catch-report.md`.

## Broken tests written with the checks

Written by the same author as the checks, so a high catch rate here only shows that each rule does what it was built for.

### Defects the tool claims to find: 31 of 33 caught, 2 only noted, 0 missed

| Case | What is broken | Result | Codes | Other alarms |
|---|---|---|---|---|
| 01-same-option-twice | Q1 offers 'gets' twice. | caught | O001 | - |
| 02-same-option-new-case | Q2 offers 'went' and 'Went.'. | caught | O001 | - |
| 03-two-ways-to-write-it | Q7 offers 'don't' and 'do not'. | caught | O002 | - |
| 04-must-and-have-to | Q7: 'must' and 'have to' are both offered. | note only | O005 | - |
| 05-start-to-or-ing | Q5 offers both 'to play' and 'playing' after 'started'. | caught | O005 | - |
| 06-empty-option | Q3 option B has no text. | caught | O003 | - |
| 07-letter-used-twice | Q4 has two options lettered B. | caught | O004 | - |
| 08-all-of-the-above | Q10 has 'All of the above'. | caught | O006 | - |
| 09-article-clue | 'an ____' leaves one possible option. | note only | O008 | - |
| 10-question-repeated | Q11 is a copy of Q10. | caught | Q001 | - |
| 11-answer-missing | The key stops before Q12. | caught | K001 | - |
| 12-answer-for-no-question | The key has a Q13. | caught | K002 | - |
| 13-two-answers | Q4 is keyed twice with different letters. | caught | K003 | - |
| 14-letter-not-there | Q6 is keyed E. | caught | K004 | - |
| 15-letter-and-words-disagree | Options were reordered but the key was not. | caught | K005 | - |
| 16-explanation-disagrees | Q8 explanation names another letter. | caught | K006 | - |
| 17-lookalike-letter | Q2 key uses a Cyrillic A. | caught | P005 | - |
| 18-one-letter-too-often | B is the answer 6 times in 12. | caught | B001 | - |
| 19-a-letter-never-used | D is never the answer. | caught | B002 | - |
| 20-four-in-a-row | Four C answers in a row. | caught | B003 | - |
| 21-abcd-cycle | The key runs ABCDABCD. | caught | B004 | - |
| 22-hard-word-in-question | 'commute' is far above grade 8. | caught | V001 | - |
| 23-hard-word-in-option | An option uses 'deteriorating'. | caught | V002 | - |
| 24-hard-word-in-passage | The passage uses 'biodiversity'. | caught | V002 | - |
| 25-spelling-slip | 'libary' for 'library' in the passage. | caught | V002 | - |
| 26-no-translation | Q4 has no translation. | caught | T001 | - |
| 27-passage-not-translated | The passage has no translation. | caught | T005 | - |
| 28-placeholder | Q6 translation says TODO. | caught | T002 | - |
| 29-no-diacritics | Q7 typed without Vietnamese marks. | caught | T003 | - |
| 30-blank-left-in | Q1 translation keeps the blank. | caught | T004 | - |
| 31-half-translated | The passage translation stops after one sentence. | caught | T006 | - |
| 32-pasted-twice | Q12 has Q11's translation. | caught | T007 | - |
| 33-wrong-year | 2019 became 2018 in the translation. | caught | T008 | - |

### Defects it was not built to find: 0 of 8 caught, 0 only noted, 8 missed

| Case | What is broken | Result | Codes | Other alarms |
|---|---|---|---|---|
| 34-wrong-key-letter | Q2 is keyed B ('go') with no answer text. | MISSED | - | - |
| 35-two-right-answers | Q6: 'have lived' and 'have been living' both fit. | MISSED | - | - |
| 36-no-right-answer | Q2 has no correct option. | MISSED | - | - |
| 37-wrong-meaning | Q2 translation says 'will go'. | MISSED | - | - |
| 38-hard-meaning-of-easy-word | 'address' used as a verb meaning to deal with. | MISSED | - | - |
| 39-real-word-typo | 'form' for 'from' in an option. | MISSED | - | - |
| 40-answer-in-the-question | Q9's own wording contains its answer. | MISSED | - | - |
| 41-grammar-above-grade | Inverted conditional is not grade 8 grammar. | MISSED | - | - |
