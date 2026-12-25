import unittest

from tests.helpers import codes, findings


def paper(letters, options=4):
    """A test with one question per letter of the key."""
    test, key = [], []
    for number, letter in enumerate(letters, start=1):
        test.append(f"{number}. Item {number} ____.")
        test += [f"{label}. w{number}{label}" for label in "ABCDEF"[:options]]
        key.append(f"{number}. {letter}")
    return "\n".join(test), "\n".join(key)


def balance(letters, **kwargs):
    return [c for c in codes(*paper(letters), **kwargs) if c.startswith("B")]


class Distribution(unittest.TestCase):
    def test_even_mixed_key_is_fine(self):
        self.assertEqual(balance("BDACCABDDBCA"), [])

    def test_a_letter_that_takes_too_much(self):
        # 12 questions, even share 3, allowed 1 to 5
        found = findings(*paper("BDBABBCBDBCA"), "B001")
        self.assertEqual(len(found), 1)
        self.assertIn("B is the answer 6 times", found[0].message)

    def test_a_letter_that_is_never_used(self):
        self.assertEqual(balance("BCACCABABCBA"), ["B002"])

    def test_bounds_for_forty_questions(self):
        # even share 10, allowed 6 to 14
        fine = "ABCD" * 6 + "AAAACCCCBBBBDDBD"
        counts = {c: fine.count(c) for c in "ABCD"}
        self.assertTrue(all(6 <= n <= 14 for n in counts.values()), counts)
        self.assertNotIn("B001", balance(fine))

    def test_short_tests_are_not_judged_for_shares(self):
        self.assertEqual(balance("AABAAC"), [])

    def test_four_in_a_row(self):
        found = findings(*paper("BDCCCCABDAAB"), "B003")
        self.assertIn("3 to 6", found[0].message)

    def test_three_in_a_row_is_allowed(self):
        self.assertEqual(balance("BDCCCABDABAD"), [])

    def test_repeating_pattern(self):
        self.assertEqual(balance("ABCDABCDABCD"), ["B004"])
        self.assertEqual(balance("BDBDBDBDACCA"), ["B004"])

    def test_longer_patterns(self):
        self.assertEqual(balance("ABCDCBABCDCB"), ["B004"])  # zigzag
        self.assertEqual(balance("BDACADBDACADCB"), ["B004"])

    def test_tolerance_can_be_changed(self):
        self.assertIn("B001", balance("BDBABBCBDACA", balance_tolerance=0.2))
        self.assertNotIn("B001", balance("BDBABBCBDACA"))


if __name__ == "__main__":
    unittest.main()
