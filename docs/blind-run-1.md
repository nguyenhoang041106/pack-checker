# First blind run, before any tuning

Checker at commit d0e31de, 25 December 2026. Kept unchanged: later changes were made after seeing these results.

## Broken tests written without seeing the tool

Written by a separate agent that was given only the file format and a one sentence description of the tool.

### All broken cases: 27 of 36 caught, 0 only noted, 9 missed

| Category | Result |
|---|---|
| options | 6 of 6 caught, 0 only noted, 0 missed |
| ambiguous | 2 of 6 caught, 0 only noted, 4 missed |
| key | 4 of 6 caught, 0 only noted, 2 missed |
| distribution | 5 of 6 caught, 0 only noted, 1 missed |
| vocabulary | 6 of 6 caught, 0 only noted, 0 missed |
| translation | 4 of 6 caught, 0 only noted, 2 missed |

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
| 09 | The key has no answer for question 4. | caught | K001 | V001 Q4, V001 Q4, V002 Q4 |
| 10 | Option D is never the keyed answer in twelve four-option questions. | caught | B002 | V001 Q1, V002 Q1, V001 Q2, V001 Q5, V001 Q5, V001 Q6, V001 Q7, V001 Q9, V001 Q9, V001 Q9 |
| 11 | Question 1 offers 'meticulous' as an option, far above grade 7. | caught | V001 | V001 Q2, V001 Q2, V001 Q3, V001 Q5 |
| 12 | The Vietnamese translation of question 2 is typed without diacritics. | caught | T003 | V001 Q1, V001 Q1, V001 Q1, V001 Q3, V001 Q5 |
| 13 | In question 3 the options 'doesn't have to' and 'does not have to' are the same answer written two ways. | caught | O002 | V002 Q2 |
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
| 30 | The passage translation leaves out its third sentence (about the library closing on Monday). | MISSED | - | - |
| 31 | In question 3 'organise' and 'organize' are the same word in British and American spelling. | caught | O002 | V001 Q1, V001 Q4 |
| 32 | In question 2 both 'meat' /i:/ and 'great' /ei/ differ from the /e/ words, so there are two odd ones out. | MISSED | - | V002 Q1, V002 Q2, V002 Q3 |
| 33 | Question 2 is keyed 'By bus', but the passage says Hoa walks to school. | MISSED | - | - |
| 34 | The keyed letters follow a zigzag pattern A B C D C B A B C D C B. | MISSED | - | - |
| 35 | Question 2 offers 'obfuscate' as an option, far above grade 10. | caught | V002 | V001 Q5, V001 Q5, V002 Q5 |
| 36 | The translation of question 3 drops the negation, saying visitors must take photos instead of must not. | MISSED | - | V002 Q5 |

### Clean tests: 8 of 10 raised an error or warning

| Case | Alarms |
|---|---|
| 01 | V001 Q6, V001 Q6 |
| 02 | V001 Q1, V001 Q2, V001 Q5 |
| 03 | V001 Q2, V001 Q3 |
| 04 | V002 Q1, V002 Q3, V002 Q6, V001 Q8 |
| 05 | V002 Q12 |
| 06 | - |
| 07 | V001 Q2, V001 Q3, V001 Q4, V002 Q4 |
| 08 | V001 Q5 |
| 09 | - |
| 10 | V001 Q1, V002 Q1, V002 Q1, V001 Q2, V002 Q4, V002 Q4, V001 Q5, V001 Q5, V001 Q5, V002 Q5, V001 Q6, V001 Q6 |
