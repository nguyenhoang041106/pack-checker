"""The sheet given to a second solver must not contain anything that reveals answers."""
import unittest

from packcheck.blind import blind_sheet
from packcheck.parse import parse_key, parse_test
from tests.helpers import block

TEST = block("""
    Title: Sheet
    Grade: 8

    Passage:
    Nam has a red bike.
    VI: Nam có một chiếc xe đạp màu đỏ.

    1. Nam's bike is ____.
    A. red
    B. blue
    VI: Xe đạp của Nam màu đỏ.

    ANSWER KEY
    1. A | red
""")


class BlindSheet(unittest.TestCase):
    def test_holds_the_questions_and_nothing_that_answers_them(self):
        sheet = blind_sheet(parse_test(TEST))
        self.assertIn("Nam's bike is ____.", sheet)
        self.assertIn("A. red", sheet)
        self.assertIn("Nam has a red bike.", sheet)
        self.assertNotIn("VI:", sheet)
        self.assertNotIn("màu đỏ", sheet)
        self.assertNotIn("ANSWER KEY", sheet)
        self.assertNotIn("1. A", sheet)

    def test_the_filled_sheet_reads_back_as_answers(self):
        sheet = blind_sheet(parse_test(TEST))
        answers = sheet.split("Your answers")[1].split("\n", 1)[1]
        filled = answers.replace("1. ", "1. B")
        entries = parse_key(filled).entries
        self.assertEqual([(e.number, e.letter) for e in entries], [(1, "B")])


if __name__ == "__main__":
    unittest.main()
