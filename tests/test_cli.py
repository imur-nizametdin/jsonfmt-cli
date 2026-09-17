import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from jsonfmt.cli import main


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_stdout_when_not_in_place(self):
        path = self.write("config.json", '{"b":1,"a":2}')
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(main([str(path), "--sort"]), 0)
        self.assertEqual(out.getvalue(), '{\n  "a": 2,\n  "b": 1\n}\n')
        self.assertEqual(path.read_text(encoding="utf-8"), '{"b":1,"a":2}')

    def test_in_place_creates_backup(self):
        path = self.write("config.json", '{"b":1,"a":2}')
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main([str(path), "--sort", "--in-place"]), 0)
        self.assertTrue((self.root / "config.json.bak").exists())
        self.assertIn('"a": 2', path.read_text(encoding="utf-8"))

    def test_check_flags_unformatted_file(self):
        path = self.write("config.json", '{"a":1}')
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(main([str(path), "--check"]), 1)
        self.assertIn("not formatted", err.getvalue())

    def test_check_accepts_formatted_file(self):
        path = self.write("config.json", '{\n  "a": 1\n}\n')
        self.assertEqual(main([str(path), "--check"]), 0)

    def test_invalid_json_returns_one(self):
        path = self.write("broken.json", '{"a": }')
        with redirect_stderr(io.StringIO()):
            self.assertEqual(main([str(path)]), 1)

    def test_in_place_with_check_is_usage_error(self):
        path = self.root / "config.json"
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main([str(path), "--in-place", "--check"])
