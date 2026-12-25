import unittest

from tests.helpers import GOOD_KEY, GOOD_TEST, codes, findings

KEY_CODES = {"K001", "K002", "K003", "K004", "K005", "K006", "K007", "K008", "K009"}


def key_codes(key, test=GOOD_TEST, **options):
    return [c for c in codes(test, key, **options) if c in KEY_CODES]


class KeyChecks(unittest.TestCase):
    def test_good_key_is_clean(self):
        self.assertEqual(key_codes(GOOD_KEY), [])

    def test_question_without_a_key(self):
        found = findings(GOOD_TEST, "1. B", "K001")
        self.assertEqual([f.question for f in found], [2])
        self.assertEqual(found[0].severity, "error")

    def test_key_for_a_question_that_is_not_in_the_test(self):
        self.assertEqual(key_codes("1. B\n2. C\n3. A"), ["K002"])

    def test_two_different_answers_for_one_question(self):
        found = findings(GOOD_TEST, "1. B\n2. C\n1. A", "K003")
        self.assertEqual(found[0].severity, "error")

    def test_same_answer_listed_twice(self):
        found = findings(GOOD_TEST, "1. B\n2. C\n1. B", "K003")
        self.assertEqual(found[0].severity, "warning")

    def test_letter_that_is_not_an_option(self):
        self.assertEqual(key_codes("1. E\n2. C"), ["K004"])

    def test_answer_text_matches_another_option(self):
        found = findings(GOOD_TEST, "1. A | drinks\n2. C", "K005")
        self.assertEqual(found[0].severity, "error")
        self.assertIn("B", found[0].message)

    def test_answer_text_matches_no_option(self):
        found = findings(GOOD_TEST, "1. B | swims\n2. C", "K005")
        self.assertEqual(found[0].severity, "warning")

    def test_answer_text_that_agrees(self):
        self.assertEqual(key_codes("1. B | Drinks.\n2. C (played)"), [])

    def test_explanation_names_another_letter(self):
        self.assertEqual(key_codes("1. B | drinks | The correct answer is C.\n2. C"), ["K006"])
        self.assertEqual(key_codes("1. B\n2. C | | Chọn đáp án A."), ["K006"])

    def test_explanation_may_discuss_wrong_options(self):
        self.assertEqual(
            key_codes("1. B | drinks | Option A is wrong. Do not choose C.\n2. C"), [])

    def test_written_answer_for_a_multiple_choice_question(self):
        self.assertEqual(key_codes("1. BB\n2. C"), ["K007"])

    def test_second_solver_disagrees(self):
        found = findings(GOOD_TEST, GOOD_KEY, "K008", second_key="1. B\n2. A\n")
        self.assertEqual([f.question for f in found], [2])

    def test_second_solver_left_a_question_out(self):
        found = findings(GOOD_TEST, GOOD_KEY, "K008", second_key="1. B\n")
        self.assertEqual([(f.question, f.severity) for f in found], [(2, "info")])




class KeyInTwoPlaces(unittest.TestCase):
    def test_has_its_own_code(self):
        # K007 means a key line could not be used; this is a different problem.
        from packcheck.engine import check
        report = check("1. x\nA. a\nB. b\nANSWER KEY\n1. A\n", "1. A\n",
                       translations=False)
        self.assertEqual([f.code for f in report.findings if f.code[0] == "K"], ["K009"])


if __name__ == "__main__":
    unittest.main()
