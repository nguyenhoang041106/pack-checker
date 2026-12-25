# First run of the reviewer's tests

Checker at commit 75e5463, 25 December 2026, before any change made for these tests. Kept unchanged.

One "fault-free" test (g8) does have a repeating key, ACDB three times, so its B004 is a fair
finding and not a false alarm.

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
