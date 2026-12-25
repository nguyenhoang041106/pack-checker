import unittest

from packcheck.lexicon import default_lexicon
from tests.helpers import codes, findings


def paper(sentence, grade=8, extra=""):
    test = (f"Grade: {grade}\n{extra}1. {sentence}\nA. yes\nB. no\nVI: Câu này có bản dịch "
            "tiếng Việt đầy đủ cho cả câu dài.\n")
    return test, "1. A\n"


def flagged(sentence, **kwargs):
    """Words reported as above the grade."""
    return [f.message.split("'")[1] for f in findings(*paper(sentence, **kwargs), "V001")]


def unknown(sentence, **kwargs):
    return [f.message.split("'")[1] for f in findings(*paper(sentence, **kwargs), "V002")]


class Lexicon(unittest.TestCase):
    def level(self, word):
        return default_lexicon().level(word)

    def test_reads_the_published_list(self):
        self.assertEqual(self.level("breakfast"), "A1")
        self.assertEqual(self.level("sustainable"), "C1")
        self.assertEqual(self.level("colour"), "A1")
        self.assertEqual(self.level("advisor"), "B1")
        self.assertIsNone(self.level("flibbertigibbet"))

    def test_words_the_list_rates_oddly_are_corrected(self):
        for word in ["sometimes", "foot", "feet", "finger"]:
            with self.subTest(word=word):
                self.assertEqual(self.level(word), "A1")

    def test_takes_the_easiest_level_of_a_word(self):
        self.assertEqual(self.level("much"), "A1")  # adverb B1, determiner A1

    def test_regular_endings(self):
        for form, base in [("watches", "watch"), ("studies", "study"), ("stopped", "stop"),
                           ("living", "live"), ("swimming", "swim"), ("lying", "lie"),
                           ("bigger", "big"), ("happiest", "happy"), ("knives", "knife"),
                           ("tries", "try"), ("agreed", "agree")]:
            with self.subTest(form=form):
                self.assertEqual(self.level(form), self.level(base))

    def test_irregular_forms(self):
        for form in ["went", "gone", "bought", "taught", "children", "men", "women",
                     "feet", "teeth", "better", "worst", "wrote", "written", "swam", "flew",
                     "goes", "does", "has", "been", "were"]:
            with self.subTest(form=form):
                self.assertIn(self.level(form), ("A1", "A2"))

    def test_forms_found_by_the_lemminflect_comparison(self):
        for form, base in [("fishermen", "fisherman"), ("gentlemen", "gentleman"),
                           ("grandchildren", "grandchild"), ("beaten", "beat"),
                           ("misunderstood", "misunderstand"), ("forbidden", "forbid"),
                           ("withdrawn", "withdraw"), ("arisen", "arise"),
                           ("crises", "crisis"), ("misled", "mislead"),
                           ("babysat", "babysit"), ("curricula", "curriculum")]:
            with self.subTest(form=form):
                self.assertIsNotNone(self.level(base))
                self.assertIsNotNone(self.level(form))
                self.assertLessEqual(self.level(form), self.level(base))

    def test_wrong_regular_forms_are_not_words(self):
        for form in ["goed", "buyed", "eated", "writed", "runned", "teached", "childs"]:
            with self.subTest(form=form):
                self.assertIsNone(self.level(form))
        self.assertIsNotNone(self.level("seed"))  # a real word, not see + d
        self.assertIsNotNone(self.level("panicked"))
        self.assertIsNotNone(self.level("nuclei"))


class VocabularyCheck(unittest.TestCase):
    def test_word_above_the_grade(self):
        self.assertEqual(flagged("They want a sustainable city."), ["sustainable"])

    def test_the_limit_follows_the_grade(self):
        sentence = "He is reluctant to help."  # reluctant is B2
        self.assertEqual(flagged(sentence, grade=12), ["reluctant"])
        self.assertEqual(flagged("They abandon the house.", grade=8), ["abandon"])  # B1
        self.assertEqual(flagged("They abandon the house.", grade=10), [])

    def test_contractions_possessives_numbers_and_names(self):
        sentence = "Lan's brother isn't at home; he's in Vietnam and we'll call at 7.30."
        self.assertEqual(flagged(sentence) + unknown(sentence), [])

    def test_unknown_word_may_be_a_typo(self):
        self.assertEqual(unknown("She likes her brekfast."), ["brekfast"])

    def test_unknown_word_in_lower_case_is_a_warning_but_a_possible_name_is_a_note(self):
        severity = lambda s: [f.severity for f in findings(*paper(s), "V002")]
        self.assertEqual(severity("We study biodiversity."), ["warning"])
        self.assertEqual(severity("Quyen sings."), ["info"])

    def test_letter_groups_in_pronunciation_items_are_not_words(self):
        test = ("Grade: 9\n1. The ending (-ed) or the letters (oo):\nA. looked\nB. washed\n")
        self.assertEqual([c for c in codes(test, "1. A\n") if c in ("V001", "V002")], [])

    def test_words_that_only_appear_inside_a_listed_phrase(self):
        sentence = "According to him, we ought to go."
        self.assertEqual(unknown(sentence, grade=12), [])

    def test_made_up_word_forms_among_the_options_are_only_notes(self):
        test = ("Grade: 12\n1. They are ____.\nA. careful\nB. carefulness\n"
                "C. carefy\nD. careless\n")
        found = findings(test, "1. A\n", "V002")
        self.assertEqual({f.severity for f in found}, {"info"})

    def test_a_word_made_of_two_easy_words_is_only_a_note(self):
        found = findings(*paper("It is bedtime."), "V002")
        self.assertEqual([f.severity for f in found], ["info"])

    def test_one_level_above_can_be_made_a_note(self):
        severity = lambda margin, s: [f.severity for f in findings(*paper(s), "V001",
                                                                   word_margin=margin)]
        self.assertEqual(severity(0, "They abandon it."), ["warning"])  # B1, limit A2
        self.assertEqual(severity(1, "They abandon it."), ["info"])
        self.assertEqual(severity(1, "He is reluctant."), ["warning"])  # B2

    def test_brackets_that_mark_part_of_a_word(self):
        for marked in ("h[ea]d", "br(ea)d", "[ch]emistry", "play[ed]", "ch_ea_p"):
            test = f"Grade: 10\n1. Choose.\nA. {marked}\nB. tea\n"
            self.assertEqual([c for c in codes(test, "1. A\n") if c in ("V001", "V002")], [],
                             marked)

    def test_ordinal_numbers_are_basic(self):
        self.assertEqual(flagged("It is the fourth, fifth, sixth or twelfth month.", grade=6), [])
        self.assertEqual(unknown("It is the fourth, sixth, twentieth day.", grade=6), [])

    def test_a_vietnamese_word_quoted_in_english_text(self):
        self.assertEqual(unknown("My room is on tầng two, của Lan."), [])

    def test_hyphenated_word(self):
        self.assertEqual(flagged("It is a well-known park.") +
                         unknown("It is a well-known park."), [])

    def test_allowed_words(self):
        self.assertEqual(flagged("They want a sustainable city.",
                                 extra="Allow: sustainable\n"), [])
        report = findings(*paper("They want a sustainable city."), "V001",
                          allow={"Sustainable"})
        self.assertEqual(report, [])

    def test_allowing_a_word_allows_its_forms(self):
        self.assertEqual(flagged("We recycled it.", grade=4, extra="Allow: recycle\n"), [])

    def test_each_word_is_reported_once_with_every_question(self):
        test = ("Grade: 6\n1. A sustainable farm.\nA. yes\nB. no\n"
                "2. Sustainable food.\nA. up\nB. down\n")
        found = findings(test, "1. A\n2. B\n", "V001")
        self.assertEqual(len(found), 1)
        self.assertIn("questions 1, 2", found[0].message)

    def test_passages_and_options_are_read(self):
        test = ("Grade: 8\nPassage:\nThe air is clean.\n"
                "1. Pick.\nA. meticulous\nB. bad\n")
        self.assertEqual(len(findings(test, "1. B\n", "V001")), 1)

    def test_instructions_are_not_judged(self):
        test = ("Grade: 6\nI. Mark the letter to indicate the pronunciation of each "
                "underlined part.\n1. Pick.\nA. red\nB. bed\n")
        self.assertEqual(findings(test, "1. A\n", "V001"), [])

    def test_no_grade_is_said_out_loud(self):
        self.assertIn("V000", codes("1. A meticulous plan.\nA. a\nB. b\n", "1. A\n"))

    def test_grade_from_the_command_line_wins(self):
        self.assertEqual(findings(*paper("They abandon it.", grade=8), "V001", grade=11),
                         [])


if __name__ == "__main__":
    unittest.main()
