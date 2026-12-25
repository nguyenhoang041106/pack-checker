import unittest

from tests.helpers import codes, findings


def items(*pairs):
    """pairs of (English sentence, translation or None)."""
    test, key = [], []
    for number, (english, vietnamese) in enumerate(pairs, start=1):
        test += [f"{number}. {english}", f"A. a{number}", f"B. b{number}"]
        if vietnamese is not None:
            test.append(f"VI: {vietnamese}")
        key.append(f"{number}. {'AB'[number % 2]}")
    return "\n".join(test), "\n".join(key)


def translation_codes(*pairs, **kwargs):
    return [c for c in codes(*items(*pairs), **kwargs) if c.startswith("T")]


DOG = ("My dog ____ in the garden.", "Con chó của tôi ____ trong vườn.")


class Translations(unittest.TestCase):
    def test_complete_translation_is_fine(self):
        self.assertEqual(translation_codes(("My dog is small.", "Con chó của tôi nhỏ.")), [])

    def test_missing(self):
        found = findings(*items(("My dog is small.", "Con chó của tôi nhỏ."),
                                ("My cat is big.", None)), "T001")
        self.assertEqual([(f.question, f.severity) for f in found], [(2, "error")])

    def test_placeholder_or_empty(self):
        for text in ["", "...", "TODO", "???", "chưa dịch", "(dịch sau)"]:
            with self.subTest(text=text):
                self.assertEqual(translation_codes(("My dog is small.", text)), ["T002"])

    def test_english_left_in_place(self):
        self.assertEqual(translation_codes(("My dog is small.", "My dog is small.")), ["T003"])
        self.assertEqual(translation_codes(("My dog is small.", "The dog is little.")),
                         ["T003"])

    def test_typed_without_vietnamese_marks(self):
        self.assertEqual(translation_codes(("My dog is small.", "Con cho cua toi nho.")),
                         ["T003"])

    def test_blank_still_in_the_translation(self):
        self.assertEqual(translation_codes(DOG), ["T004"])

    def test_passage_without_translation(self):
        test = "Passage:\nOur town has a park.\n1. Pick.\nA. a\nB. b\nVI: Chọn đi.\n"
        self.assertEqual([c for c in codes(test, "1. A\n") if c.startswith("T")], ["T005"])

    def test_far_too_short(self):
        long = "My grandfather usually walks in the small park near our house every evening."
        self.assertEqual(translation_codes((long, "Ông tôi đi bộ.")), ["T006"])

    def test_a_sentence_of_the_passage_left_out(self):
        passage = ("Passage:\nWe have a new library. It opens at eight. It is closed on Monday.\n"
                   "VI: Chúng tôi có một thư viện mới. Thư viện mở cửa lúc tám giờ sáng.\n"
                   "1. Pick.\nA. a\nB. b\nVI: Chọn đi.\n")
        self.assertIn("T009", codes(passage, "1. A\n"))
        whole = passage.replace("tám giờ sáng.", "tám giờ sáng. Thứ Hai thư viện đóng cửa.")
        self.assertNotIn("T009", codes(whole, "1. A\n"))

    def test_negation_lost(self):
        self.assertEqual(translation_codes(("You must not take photos.",
                                            "Bạn phải chụp ảnh ở đây.")), ["T010"])
        self.assertEqual(translation_codes(("You mustn't take photos.",
                                            "Bạn không được chụp ảnh.")), [])
        self.assertEqual(translation_codes(("I have never seen snow.",
                                            "Tôi chưa bao giờ thấy tuyết.")), [])

    def test_a_number_spelled_in_english_and_changed_in_vietnamese(self):
        self.assertEqual(translation_codes(("I stayed for three years.",
                                            "Tôi đã ở đó 5 năm.")), ["T008"])
        self.assertEqual(translation_codes(("We meet at seven on Monday.",
                                            "Chúng tôi gặp nhau lúc 7 giờ thứ 2.")), [])
        self.assertEqual(translation_codes(("Come at a quarter to eight.",
                                            "Hãy đến lúc 7 giờ 45.")), [])

    def test_error_finding_letters_are_not_english_words(self):
        self.assertEqual(translation_codes((
            "My father [is] (A) interested [on] (B) [growing] (C) [roses] (D).",
            "Bố tôi thích trồng hồng.")), [])

    def test_copied_onto_two_questions(self):
        found = findings(*items(("My dog is small.", "Con chó của tôi nhỏ."),
                                ("My cat is big.", "Con chó của tôi nhỏ.")), "T007")
        self.assertEqual([f.question for f in found], [2])

    def test_number_that_changed(self):
        self.assertEqual(translation_codes(("The shop opens at 7.", "Cửa hàng mở lúc 8 giờ.")),
                         ["T008"])
        self.assertEqual(translation_codes(("The shop opens at 7.", "Cửa hàng mở lúc 7 giờ.")),
                         [])
        self.assertEqual(translation_codes(("We have 2 cats.", "Chúng tôi có hai con mèo.")),
                         [])

    def test_questions_without_a_sentence_need_none(self):
        test = "Question 1.\nA. books\nB. cats\n"
        self.assertEqual([c for c in codes(test, "1. A\n") if c.startswith("T")], [])

    def test_can_be_switched_off(self):
        self.assertEqual(translation_codes(("My dog is small.", None), translations=False), [])

    def test_paper_with_no_translation_at_all_is_one_finding(self):
        self.assertEqual(translation_codes(("My dog is small.", None),
                                           ("My cat is big.", None)), ["T001"])


if __name__ == "__main__":
    unittest.main()
