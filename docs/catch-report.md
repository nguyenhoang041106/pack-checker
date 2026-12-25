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
| 18-one-letter-too-often | B is the answer 6 times in 12. | caught | B001 | B004 Q1 |
| 19-a-letter-never-used | D is never the answer. | caught | B002 | B004 Q1 |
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
| 31-half-translated | The passage translation stops after one sentence. | caught | T006 | T009 QNone |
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

## Broken tests written without seeing the tool

Written by a separate agent that was given only the file format and a one sentence description of the tool.

**These numbers are no longer blind.** The checker was changed after its first run on this set, so they are higher than what to expect on a new test. The first run, on unchanged code, is kept in [blind-run-1.md](blind-run-1.md).

### All broken cases: 30 of 36 caught, 0 only noted, 6 missed

With `--word-margin 1` (words one level above the grade become notes): 29 of 36 caught, 1 only noted, 6 missed; 2 of 10 clean tests raise an error or warning.

| Category | Result |
|---|---|
| options | 6 of 6 caught, 0 only noted, 0 missed |
| ambiguous | 2 of 6 caught, 0 only noted, 4 missed |
| key | 4 of 6 caught, 0 only noted, 2 missed |
| distribution | 6 of 6 caught, 0 only noted, 0 missed |
| vocabulary | 6 of 6 caught, 0 only noted, 0 missed |
| translation | 6 of 6 caught, 0 only noted, 0 missed |

| Case | What is broken | Result | Codes | Other alarms |
|---|---|---|---|---|
| 01 | Question 1 lists the distractor 'go' twice (two identical options). | caught | O001 | - |
| 02 | In question 1 both 'likes' and 'enjoys' correctly complete 'She ____ reading books'. | caught | O005 | - |
| 03 | The key for question 3 gives letter A but the answer text 'has lived', which is option C (letter and text disagree). | caught | K005 | - |
| 04 | Seven of the twelve keyed answers are B. | caught | B001 | V001 Q6 |
| 05 | Question 2 uses 'reluctant', far above grade 6. | caught | V001 | - |
| 06 | Question 3 has no Vietnamese translation. | caught | T001 | - |
| 07 | Question 2 has 'although' and 'Although' as two separate options (same word, only capitalisation differs). | caught | O001 | V001 Q5 |
| 08 | In question 2 both 'who' and 'that' are correct relative pronouns. | caught | O005 | - |
| 09 | The key has no answer for question 4. | caught | K001 | V001 Q4, V001 Q4 |
| 10 | Option D is never the keyed answer in twelve four-option questions. | caught | B002 | V001 Q1, V001 Q2, V001 Q5, V001 Q5, V001 Q6, V001 Q7, V001 Q9, V001 Q9, V001 Q9 |
| 11 | Question 1 offers 'meticulous' as an option, far above grade 7. | caught | V001 | V001 Q2, V001 Q2, V001 Q3, V001 Q5 |
| 12 | The Vietnamese translation of question 2 is typed without diacritics. | caught | T003 | V001 Q1, V001 Q1, V001 Q1, V001 Q3, V001 Q5 |
| 13 | In question 3 the options 'doesn't have to' and 'does not have to' are the same answer written two ways. | caught | O002 | - |
| 14 | In question 3 both 'going' and 'that we go' correctly follow 'suggested'. | MISSED | - | V001 Q2 |
| 15 | Question 4 is keyed to 'watch' although the correct form is 'watches' (wrong letter). | MISSED | - | V001 Q6, V001 Q6, V001 Q6 |
| 16 | Questions 4 to 7 are all keyed C (four identical letters in a row). | caught | B003 | - |
| 17 | The reading passage uses 'ubiquitous', far above grade 8. | caught | V001, V002 | - |
| 18 | The Vietnamese translation of question 4 still contains the blank instead of the answer. | caught | T004 | - |
| 19 | Question 2 labels two options 'B' and has no option C. | caught | O004 | V001 Q3, V001 Q4 |
| 20 | In question 2 both 'when' and 'as soon as' correctly complete the sentence. | MISSED | - | V002 Q1 |
| 21 | The key numbers two lines '4' (the second should be '5'), so question 4 has two answers and question 5 has none. | caught | K001 | K003 Q4 |
| 22 | The twelve keyed answers repeat the pattern A B C D three times. | caught | B004 | V001 Q3, V001 Q6 |
| 23 | Question 3 uses 'exacerbate', far above grade 9. | caught | V002 | V001 Q1, V001 Q5, V001 Q5, V001 Q5 |
| 24 | Question 3 carries the translation of question 2 (copy-paste error). | caught | T007 | - |
| 25 | Option C of question 4 is empty. | caught | O003 | - |
| 26 | Question 2 has two options supported by the passage: the members clean the park and plant young trees. | MISSED | - | - |
| 27 | The key gives 'E' for question 3, which has only options A to D. | caught | K004 | - |
| 28 | Six of the twelve keyed answers are C while A, B and D appear only twice each. | caught | B001 | V001 Q1, V001 Q11 |
| 29 | Question 4 uses 'consequently', above grade 6. | caught | V001 | - |
| 30 | The passage translation leaves out its third sentence (about the library closing on Monday). | caught | T009 | - |
| 31 | In question 3 'organise' and 'organize' are the same word in British and American spelling. | caught | O002 | V001 Q1, V001 Q4 |
| 32 | In question 2 both 'meat' /i:/ and 'great' /ei/ differ from the /e/ words, so there are two odd ones out. | MISSED | - | - |
| 33 | Question 2 is keyed 'By bus', but the passage says Hoa walks to school. | MISSED | - | - |
| 34 | The keyed letters follow a zigzag pattern A B C D C B A B C D C B. | caught | B004 | - |
| 35 | Question 2 offers 'obfuscate' as an option, far above grade 10. | caught | V002 | V001 Q5, V001 Q5 |
| 36 | The translation of question 3 drops the negation, saying visitors must take photos instead of must not. | caught | T010 | - |

### Clean tests: 6 of 10 raised an error or warning

| Case | Alarms |
|---|---|
| 01 | V001 Q6, V001 Q6 |
| 02 | V001 Q1, V001 Q2, V001 Q5 |
| 03 | V001 Q2, V001 Q3 |
| 04 | - |
| 05 | - |
| 06 | - |
| 07 | V001 Q2, V001 Q3, V001 Q4, V002 Q4 |
| 08 | V001 Q5 |
| 09 | - |
| 10 | V001 Q1, V001 Q2, V001 Q5, V001 Q5, V001 Q5, V001 Q6, V001 Q6 |

## Broken tests written by the reviewer

Written by a second separate agent, which was told to write them before reading the code. It was stopped before it could report. These are not blind either once the checker has been changed in response; the first run is in [blind-run-2.md](blind-run-2.md).

### All broken cases: 23 of 29 caught, 0 only noted, 6 missed

| Case | What is broken | Result | Codes | Other alarms |
|---|---|---|---|---|
| b01_dup_case_punct | Q2 options B 'Visited.' and C 'visited' are the same answer | caught | O001 | - |
| b02_dup_contraction | Q7 options 'is not' and "isn't" are the same thing | caught | O002 | - |
| b03_two_correct | Q3 has two correct answers (banana and apple) | MISSED | - | - |
| b04_dup_digit_word | Q8 options 'seven o'clock' and '7 o'clock' are the same | MISSED | - | - |
| b05_key_letter_vs_text | Key Q5 says letter B but its text 'for' is option C | caught | K005 | - |
| b06_key_missing | Key has no answer for Q6 | caught | K001 | - |
| b07_key_twice | Key lists Q7 twice with different answers | caught | K003 | - |
| b08_key_letter_E | Key Q4 says E but options are A-D | caught | K004 | - |
| b09_key_wrong_letter_only | Bare-letter key: Q2 says B (visits), correct is C (visited) | MISSED | - | - |
| b10_key_extra | Key has an answer 9 but the test has 8 questions | caught | K002 | - |
| b11_dist_mostly_B | 11 of 16 answers are B | caught | B001, B002 | - |
| b12_dist_no_D | D is never the answer in 16 questions | caught | B002 | - |
| b13_dist_long_run | Answers Q6-Q11 are all C (run of 6) | caught | B003 | - |
| b14_vocab_stem | Grade 6: 'meticulous' in a question stem | caught | V001 | - |
| b15_vocab_option | Grade 6: 'procrastinate' as a distractor | caught | V002 | - |
| b16_vocab_passage | Grade 6: 'biodiversity' etc. in a passage | caught | V001, V002 | - |
| b17_vi_missing_q | Q5 has no translation | caught | T001 | - |
| b18_vi_missing_passage | Passage has no translation | caught | T005 | - |
| b19_vi_is_english | Q6 VI line is just the English copied | caught | T003 | - |
| b20_vi_wrong_question | Q4 VI is the translation of a different question (re-typed from Q2) | MISSED | - | - |
| b21_vi_wrong_number | Q5 VI says 5 years, English says three | MISSED | - | - |
| b22_vi_empty | Q8 has 'VI:' with nothing after it | caught | T002 | - |
| b23_vi_no_diacritics | Q7 VI typed without diacritics (Unikey off) | caught | T003 | - |
| b24_dup_number | Two questions numbered 4 (second should be 5) | caught | K005, P001 | K002 Q5, P002 Q6 |
| b25_two_B_letters | Q3 option letters A B B D | caught | O004 | - |
| b26_option_no_dot | Q4 'D taller' missing the dot, so D is merged into C; key says D | caught | K004, O004 | - |
| b27_option_missing | Q8 has only 3 options, the others have 4 | caught | O004 | - |
| b28_blank_missing | Q8 lost its blank | MISSED | - | - |
| b29_answer_marked | Tutor left a * on the correct option in the student copy (Q2) | caught | K005 | - |

### Clean tests: 8 of 8 raised an error or warning (6 with `--word-margin 1`)

| Case | Alarms |
|---|---|
| g1_cau_style_inline_key | V001 Q12 |
| g2_crlf_bom_paren | V001 Q1, V001 Q1, V001 Q1, V001 Q1, V001 Q4, V001 Q6, V001 Q9, V001 Q10, V001 Q10 |
| g3_exam_pron_stress_error | V002 Q2, V002 Q2, V002 Q2, V002 Q3, V002 Q3, V002 Q3, T006 Q8, O005 Q10 |
| g4_reading_passage | V002 Q4, V001 Q10, V001 Q10, V001 Q10 |
| g5_dialogue_numbers | V001 Q4, V002 Q4, V002 Q4, V001 Q5, V002 Q7, V002 Q10 |
| g6_cloze_numberline | V001 QNone, V001 Q11, V001 Q11, V001 Q11 |
| g7_sloppy_spacing | P007 QNone, K002 Q1, K004 Q2, O004 Q2, V001 Q2, V001 Q2, V001 Q4, V001 Q5, V001 Q5, V001 Q5, V001 Q8, V001 Q12 |
| g8_house_parts | B004 Q1, V002 Q2, V002 Q8 |
