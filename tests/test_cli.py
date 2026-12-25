import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.helpers import GOOD_KEY, GOOD_TEST, block

ROOT = Path(__file__).resolve().parent.parent


class CommandLine(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def file(self, name, text, encoding="utf-8"):
        path = self.folder / name
        path.write_text(text, encoding=encoding)
        return str(path)

    def run_tool(self, *args, **env):
        return subprocess.run(
            [sys.executable, "-m", "packcheck", *args], capture_output=True, text=True,
            encoding="utf-8", cwd=ROOT, env={**os.environ, **env})

    def good(self):
        return self.file("t.txt", block(GOOD_TEST)), self.file("k.txt", block(GOOD_KEY))

    def test_clean_test_exits_0(self):
        done = self.run_tool(*self.good())
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("0 errors, 0 warnings", done.stdout)

    def test_errors_exit_1_and_name_the_question(self):
        test, _ = self.good()
        done = self.run_tool(test, self.file("bad.txt", "1. B\n"))
        self.assertEqual(done.returncode, 1)
        self.assertRegex(done.stdout, r"Q2\s+K001")

    def test_warnings_exit_0_unless_strict(self):
        test, _ = self.good()
        key = self.file("twice.txt", "1. B\n2. C\n2. C\n")
        self.assertEqual(self.run_tool(test, key).returncode, 0)
        self.assertEqual(self.run_tool(test, key, "--strict").returncode, 1)

    def test_ignore_a_code(self):
        test, _ = self.good()
        done = self.run_tool(test, self.file("bad.txt", "1. B\n"), "--ignore", "k001")
        self.assertEqual(done.returncode, 0)

    def test_json_output(self):
        test, _ = self.good()
        done = self.run_tool(test, self.file("bad.txt", "1. B\n"), "--format", "json")
        data = json.loads(done.stdout)
        self.assertEqual(data["summary"]["errors"], 1)
        self.assertEqual(data["findings"][0]["code"], "K001")
        self.assertEqual(data["findings"][0]["question"], 2)

    def test_markdown_output(self):
        test, _ = self.good()
        done = self.run_tool(test, self.file("bad.txt", "1. B\n"), "--format", "md")
        self.assertIn("| error | K001 | 2 |", done.stdout)

    def test_key_inside_the_test_file(self):
        path = self.file("one.txt", block(GOOD_TEST) + "\nANSWER KEY\n1. B\n2. C\n")
        done = self.run_tool(path)
        self.assertEqual(done.returncode, 0, done.stdout)

    def test_no_key_at_all_exits_2(self):
        test, _ = self.good()
        done = self.run_tool(test)
        self.assertEqual(done.returncode, 2)
        self.assertIn("No answer key", done.stderr)

    def test_missing_file_exits_2_without_a_traceback(self):
        done = self.run_tool("nothing.txt", "nowhere.txt")
        self.assertEqual(done.returncode, 2)
        self.assertNotIn("Traceback", done.stderr)

    def test_unreadable_encoding_exits_2_without_a_traceback(self):
        path = self.folder / "bad.txt"
        path.write_bytes(b"1. Ti\xeang\nA. a\nB. b\n")
        done = self.run_tool(str(path), self.file("k.txt", "1. A\n"))
        self.assertEqual(done.returncode, 2)
        self.assertIn("UTF-8", done.stderr)

    def test_reads_files_saved_by_notepad_as_unicode(self):
        test = self.file("t.txt", block(GOOD_TEST), "utf-16")
        key = self.file("k.txt", block(GOOD_KEY), "utf-8-sig")
        self.assertEqual(self.run_tool(test, key).returncode, 0)

    def test_vietnamese_prints_on_a_non_utf8_console(self):
        test = self.file("t.txt", "1. Hi ____.\nA. bạn\nB. tôi\nVI: Chào bạn.\n")
        key = self.file("k.txt", "1. A | tạm biệt\n")
        done = self.run_tool(test, key, "--strict", PYTHONIOENCODING="cp1252")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("tạm biệt", done.stdout)
        self.assertNotIn("Traceback", done.stderr)

    def test_lines_fit_a_narrow_terminal(self):
        test, _ = self.good()
        done = self.run_tool(test, self.file("bad.txt", "1. E\n"), "--width", "40")
        self.assertTrue(all(len(line) <= 40 for line in done.stdout.splitlines()),
                        done.stdout)

    def test_blind_sheet_needs_no_key_and_hides_it(self):
        path = self.file("one.txt", block(GOOD_TEST) + "\nANSWER KEY\n1. B\n2. C\n")
        done = self.run_tool(path, "--blind-sheet")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("ANSWER KEY", done.stdout)
        self.assertNotIn("sữa", done.stdout)

    def test_show_text_numbers_the_lines(self):
        test, _ = self.good()
        done = self.run_tool(test, "--show-text")
        self.assertIn("   1  Title: Small good test", done.stdout)

    def test_second_key_file(self):
        test, key = self.good()
        done = self.run_tool(test, key, "--second-key", self.file("s.txt", "1. B\n2. A\n"))
        self.assertIn("K008", done.stdout)

    def test_word_margin(self):
        test = self.file("t.txt", "Grade: 8\n1. They abandon it.\nA. yes\nB. no\n")
        key = self.file("k.txt", "1. A\n")
        strict = self.run_tool(test, key, "--no-translations", "--strict")
        easy = self.run_tool(test, key, "--no-translations", "--strict", "--word-margin", "1")
        self.assertEqual((strict.returncode, easy.returncode), (1, 0), easy.stdout)

    def test_allow_file(self):
        test = self.file("t.txt", "Grade: 6\n1. A meticulous cat.\nA. a\nB. b\nVI: Một con mèo kỹ tính.\n")
        key = self.file("k.txt", "1. A\n")
        self.assertIn("meticulous", self.run_tool(test, key).stdout)
        allow = self.file("allow.txt", "meticulous, sustainable\n")
        self.assertNotIn("meticulous", self.run_tool(test, key, "--allow", allow).stdout)


if __name__ == "__main__":
    unittest.main()
