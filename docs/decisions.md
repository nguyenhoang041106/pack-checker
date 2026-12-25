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
