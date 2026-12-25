import unittest

from packcheck.parse import parse_key, parse_test
from tests.helpers import GOOD_TEST, block


class ParseTestFile(unittest.TestCase):
    def test_reads_headers_questions_options_and_translations(self):
        test = parse_test(block(GOOD_TEST))
        self.assertEqual(test.title, "Small good test")
        self.assertEqual(test.grade, 8)
        self.assertEqual([q.number for q in test.questions], [1, 2])
        first = test.questions[0]
        self.assertEqual(first.stem, "My sister ____ milk every morning.")
        self.assertEqual([o.label for o in first.options], list("ABCD"))
        self.assertEqual(first.options[1].text, "drinks")
        self.assertEqual(first.translation, "Em gái tôi uống sữa mỗi buổi sáng.")

    def test_splits_options_written_on_one_line(self):
        second = parse_test(block(GOOD_TEST)).questions[1]
        self.assertEqual([o.text for o in second.options],
                         ["play", "plays", "played", "playing"])

    def test_two_options_per_line(self):
        test = parse_test("Question 1: Pick one.\nA. red\tB. blue\nC. green   D. pink\n")
        self.assertEqual([o.text for o in test.questions[0].options],
                         ["red", "blue", "green", "pink"])

    def test_does_not_split_on_an_initial_inside_an_option(self):
        test = parse_test("1. Who wrote it?\nA. Tom D. Lee\nB. nobody\n")
        self.assertEqual(test.questions[0].options[0].text, "Tom D. Lee")

    def test_stem_and_translation_may_wrap(self):
        test = parse_test(block("""
            1. The bus was late, so
            we ____ home.
            A. walk
            B. walked
            VI: Xe buýt đến muộn nên
            chúng tôi đi bộ về nhà.
        """))
        question = test.questions[0]
        self.assertEqual(question.stem, "The bus was late, so we ____ home.")
        self.assertEqual(question.translation,
                         "Xe buýt đến muộn nên chúng tôi đi bộ về nhà.")

    def test_passage_and_its_translation(self):
        test = parse_test(block("""
            Passage:
            Our town has a small park.

            People walk there at night.
            VI: Thị trấn của chúng tôi có một công viên nhỏ.

            1. Where do people walk?
            A. in the park
            B. at school
        """))
        self.assertEqual(len(test.passages), 1)
        self.assertEqual(test.passages[0].text,
                         "Our town has a small park. People walk there at night.")
        self.assertTrue(test.passages[0].translation.startswith("Thị trấn"))

    def test_loose_text_is_kept_and_reported(self):
        test = parse_test(block("""
            1. Pick one.
            A. red
            B. blue

            The garden behind the house is very quiet.
        """))
        self.assertEqual(test.passages[0].text,
                         "The garden behind the house is very quiet.")
        self.assertIn("P006", [f.code for f in test.problems])

    def test_key_section_inside_the_test_file(self):
        test = parse_test(block("""
            1. Pick one.
            A. red
            B. blue

            ĐÁP ÁN
            1. B
        """))
        self.assertEqual(test.embedded_key.strip(), "1. B")

    def test_decomposed_vietnamese_is_normalised(self):
        decomposed = "1. Hi.\nA. a\nB. b\nVI: Cha\u0300o.\n"
        self.assertEqual(parse_test(decomposed).questions[0].translation, "Chào.")


class ParseKeyFile(unittest.TestCase):
    def entries(self, text):
        return [(e.number, e.letter, e.text, e.note) for e in parse_key(text).entries]

    def test_common_single_entry_forms(self):
        text = "1. B\n2) c\n3: D\nQuestion 4: A\nCâu 5. B\n6-C\n7 A\n"
        self.assertEqual([(n, l) for n, l, _, _ in self.entries(text)],
                         [(1, "B"), (2, "C"), (3, "D"), (4, "A"), (5, "B"), (6, "C"), (7, "A")])

    def test_several_entries_on_one_line(self):
        self.assertEqual([(n, l) for n, l, _, _ in self.entries("1.A 2.B 3.C\n4D, 5A\n")],
                         [(1, "A"), (2, "B"), (3, "C"), (4, "D"), (5, "A")])

    def test_answer_text_and_explanation(self):
        self.assertEqual(self.entries("1. B | drinks | present simple\n2. C (played)\n"),
                         [(1, "B", "drinks", "present simple"), (2, "C", "played", "")])

    def test_written_answer(self):
        self.assertEqual(self.entries("1. a lot of rain\n"), [(1, None, "a lot of rain", "")])

    def test_unreadable_line_is_reported(self):
        key = parse_key("1. B\nsee the other sheet\n")
        self.assertEqual([f.code for f in key.problems], ["K007"])




class SloppyTyping(unittest.TestCase):
    """Ways a test gets typed in a hurry that are still perfectly readable."""

    def test_no_space_after_the_number_or_the_letters(self):
        test = parse_test("1.Scientists ____ new medicines.\n"
                          "A.develop   B.develops  C.developing   D.to develop\n")
        question = test.questions[0]
        self.assertEqual(question.stem, "Scientists ____ new medicines.")
        self.assertEqual([o.text for o in question.options],
                         ["develop", "develops", "developing", "to develop"])

    def test_space_before_the_dot_of_an_option(self):
        test = parse_test("1. Pick.\nA . go\nB . went\n")
        self.assertEqual([o.text for o in test.questions[0].options], ["go", "went"])

    def test_a_decimal_number_does_not_start_a_question(self):
        test = parse_test("1. Read this.\nA. a\nB. b\n\nPassage:\nIt costs\n1.5 million.\n")
        self.assertEqual(len(test.questions), 1)

    def test_an_initial_is_not_an_option_when_options_are_spaced(self):
        test = parse_test("1. Who?\nA. Tom  B. Mr C.Day\n")
        self.assertEqual([o.text for o in test.questions[0].options], ["Tom", "Mr C.Day"])


if __name__ == "__main__":
    unittest.main()
