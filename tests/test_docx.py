"""Word files, written here by python-docx (a separate library) and read by packcheck.

Skipped if python-docx is not installed; packcheck itself does not need it.
"""
import tempfile
import unittest
from pathlib import Path

from packcheck.docx import read_docx
from packcheck.engine import check
from packcheck.parse import parse_key, parse_test
from packcheck.reading import Unreadable

try:
    import docx
except ImportError:
    docx = None


@unittest.skipIf(docx is None, "python-docx is not installed")
class WordFiles(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "t.docx"

    def save(self, document):
        document.save(self.path)
        return read_docx(self.path)

    def test_plain_paragraphs(self):
        d = docx.Document()
        for line in ["Grade: 8", "1. She ____ tea.", "A. drink\tB. drinks",
                     "VI: Cô ấy uống trà."]:
            d.add_paragraph(line)
        text, warnings = self.save(d)
        test = parse_test(text)
        self.assertEqual(test.grade, 8)
        self.assertEqual([o.text for o in test.questions[0].options], ["drink", "drinks"])
        self.assertEqual(test.questions[0].translation, "Cô ấy uống trà.")
        self.assertEqual(warnings, [])

    def test_options_in_a_table(self):
        d = docx.Document()
        d.add_paragraph("1. Pick one.")
        table = d.add_table(rows=2, cols=2)
        for cell, text in zip((c for row in table.rows for c in row.cells),
                              ["A. red", "B. blue", "C. green", "D. pink"]):
            cell.text = text
        d.add_paragraph("2. Next.")
        test = parse_test(self.save(d)[0])
        self.assertEqual([o.text for o in test.questions[0].options],
                         ["red", "blue", "green", "pink"])
        self.assertEqual(len(test.questions), 2)

    def test_key_as_a_grid(self):
        d = docx.Document()
        table = d.add_table(rows=4, cols=4)
        rows = [["Question", "1", "2", "3"], ["Answer", "B", "C", "A"],
                ["Question", "4", "5", "6"], ["Answer", "D", "D", "B"]]
        for row, values in zip(table.rows, rows):
            for cell, value in zip(row.cells, values):
                cell.text = value
        key = parse_key(self.save(d)[0])
        self.assertEqual([(e.number, e.letter) for e in key.entries],
                         list(zip(range(1, 7), "BCADDB")))
        self.assertEqual(key.problems, [])

    def test_key_as_two_columns(self):
        d = docx.Document()
        table = d.add_table(rows=3, cols=2)
        for row, values in zip(table.rows, [["Câu", "Đáp án"], ["1", "B"], ["2", "C"]]):
            for cell, value in zip(row.cells, values):
                cell.text = value
        key = parse_key(self.save(d)[0])
        self.assertEqual([(e.number, e.letter) for e in key.entries], [(1, "B"), (2, "C")])
        self.assertEqual(key.problems, [])

    def test_automatic_numbering_from_list_styles(self):
        d = docx.Document()
        d.add_paragraph("She ____ tea.", style="List Number")
        d.add_paragraph("A. drink")
        d.add_paragraph("B. drinks")
        d.add_paragraph("He ____ milk.", style="List Number")
        d.add_paragraph("A. want")
        d.add_paragraph("B. wants")
        test = parse_test(self.save(d)[0])
        self.assertEqual([(q.number, q.stem) for q in test.questions],
                         [(1, "She ____ tea."), (2, "He ____ milk.")])

    def test_line_breaks_inside_a_paragraph(self):
        d = docx.Document()
        run = d.add_paragraph("1. Pick.").add_run()
        run.add_break()
        run.add_text("A. a")
        run.add_break()
        run.add_text("B. b")
        test = parse_test(self.save(d)[0])
        self.assertEqual(len(test.questions[0].options), 2)

    def test_pictures_are_reported_as_not_read(self):
        import base64
        import io
        png = base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhWpemQAAAABJRU5ErkJggg==")
        d = docx.Document()
        d.add_paragraph("1. Look at the sign.")
        d.add_picture(io.BytesIO(png))
        _, warnings = self.save(d)
        self.assertEqual([w.code for w in warnings], ["P012"])

    def test_not_a_word_file(self):
        self.path.write_text("just text", encoding="utf-8")
        with self.assertRaises(Unreadable):
            read_docx(self.path)

    def test_old_doc_format_is_explained(self):
        old = self.path.with_suffix(".doc")
        old.write_bytes(b"\xd0\xcf\x11\xe0")
        from packcheck.reading import load
        with self.assertRaisesRegex(Unreadable, "docx"):
            load(old)


if __name__ == "__main__":
    unittest.main()
