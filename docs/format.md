# How to write a test and its key

Plain text saved as UTF-8 (Word files work too, see the end). `samples/` has complete
examples.

## The test

```
Title: Weekend plans (practice 1)
Grade: 8
Allow: helmet, motorbike

I. Choose the best answer to complete each sentence.

1. My grandmother usually ____ up at five o'clock.
A. get      B. gets      C. got      D. getting
VI: Bà tôi thường thức dậy lúc năm giờ.

Passage:
Our school has a small garden behind the library.
VI: Trường chúng tôi có một khu vườn nhỏ phía sau thư viện.

2. Where is the garden?
A. behind the library
B. near the river
VI: Khu vườn ở đâu?
```

| Line | Meaning |
|---|---|
| `Title:`, `Grade:`, `Allow:` | Headers, before the first question. `Lớp:` works like `Grade:`. |
| `1.`, `1)`, `1:`, `Question 1:`, `Câu 1:` | A new question. |
| `A.` or `A)` at the start of a line | Options. Several may share a line; put two spaces or a tab between them if the letters are out of order. |
| `VI:`, `Dịch:`, `Tạm dịch:`, `Vietnamese:` | The translation of the question or passage above. It may run on to the next line. |
| `Passage:`, `Reading:`, `Đoạn văn:` | A reading text. |
| `I.`, `Part 1`, `Exercise 2`, or an instruction such as "Choose the best answer" | A heading. Its words are not checked. |
| `ANSWER KEY` or `Đáp án` | Everything after it is the key (then no key file is needed). |

Any other line continues the line above it, or is checked as a passage and reported, so
that nothing is skipped without telling you.

## The key

One answer per line, or several on one line:

```
1. B
2. C | went | "yesterday" asks for the past simple
3. D (any)
4A 5C 6B
```

The part after the first `|` is the answer text. Write it: the tool then catches a letter
that does not match its words, which is the usual result of reordering options. The part
after the second `|` is an explanation.

## Word files (.docx)

Type the test in Word in the same layout. Numbering and option letters must be typed as
text, or be Word's ordinary automatic lists. See docs/how-it-works.md for what is not
read.
