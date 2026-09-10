import tempfile
import unittest
from pathlib import Path

from jsonfmt.core import JsonFormatError, load_json, render, write_with_backup


class RenderTest(unittest.TestCase):
    def test_default_indent(self):
        self.assertEqual(render({"a": 1}), '{\n  "a": 1\n}\n')

    def test_zero_indent_is_compact(self):
        self.assertEqual(render({"a": 1}, indent=0), '{\n"a": 1\n}\n')

    def test_sort_keys_orders_alphabetically(self):
        text = render({"b": 1, "a": 2}, sort_keys=True)
        self.assertLess(text.index('"a"'), text.index('"b"'))

    def test_negative_indent_rejected(self):
        with self.assertRaises(JsonFormatError):
            render({}, indent=-1)

    def test_unicode_stays_readable(self):
        self.assertIn("café", render({"k": "café"}))


class LoadJsonTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_round_trip(self):
        path = self.root / "config.json"
        path.write_text('{"b": 1, "a": [2, 3]}', encoding="utf-8")
        self.assertEqual(load_json(path), {"b": 1, "a": [2, 3]})

    def test_invalid_json_names_the_file(self):
        path = self.root / "broken.json"
        path.write_text('{"a": }', encoding="utf-8")
        with self.assertRaises(JsonFormatError) as ctx:
            load_json(path)
        self.assertIn("broken.json", str(ctx.exception))

    def test_missing_file_is_reported(self):
        with self.assertRaises(JsonFormatError):
            load_json(self.root / "nope.json")


class WriteWithBackupTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_backup_keeps_original_bytes(self):
        path = self.root / "config.json"
        path.write_text('{"a":1}', encoding="utf-8")
        backup = write_with_backup(path, '{\n  "a": 1\n}\n')
        self.assertEqual(backup.name, "config.json.bak")
        self.assertEqual(backup.read_text(encoding="utf-8"), '{"a":1}')
        self.assertEqual(path.read_text(encoding="utf-8"), '{\n  "a": 1\n}\n')

    def test_custom_suffix(self):
        path = self.root / "config.json"
        path.write_text("{}", encoding="utf-8")
        backup = write_with_backup(path, "{}\n", suffix=".orig")
        self.assertEqual(backup.name, "config.json.orig")
