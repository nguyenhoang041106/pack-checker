import unittest

from tests.helpers import codes, findings


def one(options, stem="I ____ it.", key="A"):
    lines = "\n".join(f"{letter}. {text}" for letter, text in zip("ABCDEF", options))
    return f"1. {stem}\n{lines}\nVI: Tôi làm việc đó.\n", f"1. {key}\n"


def option_codes(options, **kwargs):
    return [c for c in codes(*one(options, **kwargs)) if c[0] in "OQ"]


class Options(unittest.TestCase):
    def test_four_different_options_are_fine(self):
        self.assertEqual(option_codes(["see", "saw", "seen", "seeing"]), [])

    def test_identical_options(self):
        found = findings(*one(["see", "saw", "See.", "seeing"]), "O001")
        self.assertEqual(found[0].severity, "error")
        self.assertIn("A and C", found[0].message)

    def test_same_words_written_two_ways(self):
        self.assertEqual(option_codes(["don't", "do not", "did", "does"]), ["O002"])
        self.assertEqual(option_codes(["colour", "paper", "color", "name"], key="B"),
                         ["O002"])
        self.assertEqual(option_codes(["cannot", "can't", "would", "did"], key="C"), ["O002"])

    def test_empty_option(self):
        self.assertEqual(option_codes(["see", "", "seen", "seeing"]), ["O003"])

    def test_repeated_option_letter(self):
        self.assertIn("O004", codes("1. Pick.\nA. a\nB. b\nB. c\nD. d\n", "1. A\n"))

    def test_skipped_option_letter(self):
        self.assertIn("O004", codes("1. Pick.\nA. a\nB. b\nD. d\n", "1. A\n"))

    def test_fewer_options_than_the_other_questions(self):
        test = ("1. x\nA. a\nB. b\nC. c\nD. d\n2. y\nA. e\nB. f\nC. g\nD. h\n"
                "3. z\nA. i\nB. j\nC. k\n")
        found = findings(test, "1. A\n2. B\n3. C\n", "O004")
        self.assertEqual([(f.question, f.severity) for f in found], [(3, "warning")])

    def test_words_that_can_both_be_right(self):
        found = findings(*one(["must", "have to", "can", "did"]), "O005")
        self.assertEqual(found[0].severity, "warning")
        found = findings(*one(["who", "that", "where", "when"], stem="The man ____ called."),
                         "O005")
        self.assertEqual(len(found), 1)

    def test_two_wrong_options_that_mean_the_same_are_only_a_note(self):
        found = findings(*one(["go", "big", "large", "run"]), "O005")
        self.assertEqual(found[0].severity, "info")

    def test_infinitive_and_ing_after_start(self):
        found = findings(*one(["to rain", "raining", "rain", "rained"],
                              stem="It started ____ at noon."), "O005")
        self.assertEqual(found[0].severity, "warning")
        self.assertEqual(option_codes(["to rain", "raining", "rain", "rained"],
                                      stem="It stopped ____ at noon."), [])

    def test_all_of_the_above(self):
        self.assertEqual(option_codes(["red", "blue", "green", "All of the above"]), ["O006"])
        self.assertEqual(option_codes(["red", "blue", "Both A and B", "pink"]), ["O006"])

    def test_right_answer_is_much_longer(self):
        options = ["because he was tired after a very long day at work", "no", "yes", "so"]
        self.assertEqual(option_codes(options), ["O007"])

    def test_article_gives_the_answer_away(self):
        self.assertEqual(option_codes(["orange", "banana", "pear", "lemon"],
                                      stem="She ate an ____."), ["O008"])
        self.assertEqual(option_codes(["orange", "apple", "egg", "onion"],
                                      stem="She ate an ____."), [])

    def test_the_same_question_twice(self):
        test = ("1. Where is it?\nA. here\nB. there\n2. Where is it?\nA. there\nB. here\n")
        found = findings(test, "1. A\n2. A\n", "Q001")
        self.assertEqual([(f.question, f.severity) for f in found], [(2, "error")])

    def test_the_same_options_with_different_text_in_the_question_is_fine(self):
        test = ("1. I ____ tea.\nA. am\nB. is\n2. He ____ tall.\nA. am\nB. is\n")
        self.assertEqual(findings(test, "1. A\n2. B\n", "Q001"), [])


class AnswersShown(unittest.TestCase):
    def test_a_mark_left_on_the_right_option(self):
        for marked in ("visited*", "*visited", "visited ✓", "visited (correct)"):
            test = f"1. We ____.\nA. visit\nB. {marked}\n"
            self.assertIn("O009", codes(test, "1. B\n", translations=False), marked)

    def test_a_number_written_two_ways(self):
        test = "1. At ____.\nA. seven o'clock\nB. 7 o'clock\n"
        self.assertIn("O002", codes(test, "1. A\n", translations=False))

if __name__ == "__main__":
    unittest.main()
