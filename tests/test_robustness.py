"""Damaged or odd input must give an answer quickly, never hang or crash."""
import time
import unittest

from packcheck.engine import check


class Robustness(unittest.TestCase):
    def quick(self, test_text, key_text="1. A\n"):
        start = time.time()
        report = check(test_text, key_text)
        self.assertLess(time.time() - start, 3)
        return report

    def test_a_very_long_word(self):
        self.quick("Grade: 8\n1. x\nA. " + "a" * 100_000 + "\nB. b\n")

    def test_a_very_long_word_in_a_question(self):
        self.quick("Grade: 8\n1. " + "a" * 100_000 + "\nA. a\nB. b\n")

    def test_very_many_words_on_one_line(self):
        self.quick("Grade: 8\n1. " + "B. " * 30_000 + "\nA. a\nB. b\n")

    def test_very_many_options(self):
        report = self.quick("1. x\n" + "A. a\n" * 3000)
        self.assertIn("O004", [f.code for f in report.findings])
        self.assertLess(len(report.findings), 100)


if __name__ == "__main__":
    unittest.main()
