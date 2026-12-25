"""Is the right answer spread across the letters, with no pattern to guess from?"""
import math
from collections import Counter

from ..model import Finding

MIN_FOR_SHARES = 12
LONGEST_RUN = 3
MIN_CYCLE_SPAN = 8
# A block with a repeated letter, such as ABCDCB, turns up by chance more easily, so it
# has to run for longer before it is reported.
MIN_UNEVEN_SPAN = 12


def answers(test, key_letters):
    """(question number, keyed letter) in test order, for multiple-choice questions."""
    out = []
    for q in test.questions:
        letter = key_letters.get(q.number)
        if q.options and letter and q.option(letter):
            out.append((q.number, letter))
    return out


def distribution(test, key_letters):
    return dict(sorted(Counter(letter for _, letter in answers(test, key_letters)).items()))


def bounds(total, choices, tolerance):
    """Fewest and most times a letter may be the answer."""
    even = total / choices
    # round() first: 3 * (1 + 0.4) is 4.199999999999999 in binary
    return (math.floor(round(even * (1 - tolerance), 9)),
            math.ceil(round(even * (1 + tolerance), 9)))


def check_balance(test, key_letters, tolerance=0.4):
    out = []
    keyed = answers(test, key_letters)
    if not keyed:
        return out
    sizes = Counter(len(q.options) for q in test.questions if q.options)
    choices = sizes.most_common(1)[0][0]

    def add(code, message, question=None):
        out.append(Finding(code, "warning", message, question, None, "key"))

    if len(keyed) >= MIN_FOR_SHARES and choices > 1:
        low, high = bounds(len(keyed), choices, tolerance)
        counts = Counter(letter for _, letter in keyed)
        for letter in (chr(ord("A") + i) for i in range(choices)):
            n = counts[letter]
            usual = f"Expected {low} to {high} of {len(keyed)}."
            if n > high:
                add("B001", f"{letter} is the answer {n} times. {usual}")
            elif n < max(low, 1):
                add("B002", f"{letter} is the answer {n} times. {usual}")

    letters = "".join(letter for _, letter in keyed)
    numbers = [number for number, _ in keyed]
    start = 0
    for i in range(1, len(letters) + 1):
        if i == len(letters) or letters[i] != letters[start]:
            if i - start > LONGEST_RUN:
                add("B003", f"{letters[start]} is the answer {i - start} times in a row, "
                    f"questions {numbers[start]} to {numbers[i - 1]}.", numbers[start])
            start = i

    for period in (2, 3, 4, 5, 6):
        found = _cycle(letters, period)
        if found:
            first, end = found
            add("B004", f"The key repeats the pattern {letters[first:first + period]} from "
                f"question {numbers[first]} to {numbers[end - 1]}.", numbers[first])
            break
    return out


def _cycle(letters, period):
    """First stretch of at least MIN_CYCLE_SPAN letters repeating every `period`."""
    start = 0
    for i in range(period, len(letters) + 1):
        if i == len(letters) or letters[i] != letters[i - period]:
            block = letters[start:start + period]
            # AAAA and ABAB inside a period-4 search are reported by the smaller rules
            repeats = any(block == block[:p] * (period // p)
                          for p in range(1, period) if period % p == 0)
            even = len(set(block)) == len(block) and period <= 4
            needed = max(MIN_CYCLE_SPAN if even else MIN_UNEVEN_SPAN, 2 * period)
            if i - start >= needed and not repeats:
                return start, i
            start = i - period + 1
    return None
