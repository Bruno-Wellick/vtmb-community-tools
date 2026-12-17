"""Small synthetic fixtures. Running the tests requires no game or network."""
import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import report


class ReportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, *files):
        output, errors = io.StringIO(), io.StringIO()
        with patch("sys.argv", ["report.py", *map(str, files)]):
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                code = report.main()
        self.assertNotIn(str(self.root), output.getvalue() + errors.getvalue())
        return code, output.getvalue(), errors.getvalue()

    def test_zip64_by_extension(self):
        path = self.root / "sample.zip"
        with patch.object(zipfile, "ZIP64_LIMIT", 40):
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("private/", b"")
                archive.writestr("private/a.DDS", b"x" * 100)
                archive.writestr("private/b.dds", b"x" * 100)
                archive.writestr("private/empty", b"")
                archive.writestr("private/empty2", b"")
        with patch.object(zipfile.ZipFile, "open", side_effect=AssertionError("read payload")):
            code, out, err = self.cli(path)
        self.assertEqual((code, err), (0, ""))
        self.assertIn("Logical size 200 bytes | Files 4", out)
        self.assertIn("CRC32 and size | 1", out)
        self.assertNotIn("private", out)
        self.assertRegex(out, r"\.dds\s+200 bytes")

    def test_csv_rate_and_percentiles(self):
        path = self.root / "base.csv"
        path.write_text("\ufeffApplication;MsBetweenPresents\n" + "example;16,00\n" * 98 +
                        "example;25\nexample;40\nexample;NaN\nexample;0\n", encoding="utf-8")
        code, out, _ = self.cli(path)
        self.assertEqual(code, 0)
        self.assertIn("61.2 presents/s", out)
        self.assertIn("P95 16.00 ms | P99 25.00 ms", out)
        self.assertIn("Ignored samples 2", out)

    def test_mixed_chains(self):
        path = self.root / "mixed.csv"
        path.write_text("SwapChainAddress,MsBetweenPresents\n" + "1,20\n" * 100 + "2,20\n")
        self.assertEqual(self.cli(path)[0], 1)

    def test_invalid_input_and_short_runs(self):
        for name, body in [("bad.zip", "abc"), ("short.csv", "MsBetweenPresents\n10\n"),
                           ("other.csv", "ABC\n"), ("other.txt", "")]:
            with self.subTest(name=name):
                path = self.root / name
                path.write_text(body)
                self.assertEqual(self.cli(path)[0], 1)

    def test_english_cli_help_and_errors(self):
        help_text = io.StringIO()
        with patch("sys.argv", ["report.py", "--help"]):
            with contextlib.redirect_stdout(help_text), self.assertRaises(SystemExit) as exit_info:
                report.main()
        self.assertEqual(exit_info.exception.code, 0)
        self.assertIn("one CSV per run", help_text.getvalue())
        path = self.root / "private.csv"
        path.write_text("Header\n10\n", encoding="utf-8")
        code, _, errors = self.cli(path)
        self.assertEqual(code, 1)
        self.assertIn("Missing MsBetweenPresents column", errors)
        self.assertNotIn(path.name, errors)

    def test_bad_file_does_not_hide_next(self):
        path = self.root / "run.csv"
        path.write_text("MsBetweenPresents\n" + "20\n" * 100)
        code, out, _ = self.cli(self.root / "missing.zip", path)
        self.assertEqual(code, 1)
        self.assertIn("50.0 presents/s", out)
