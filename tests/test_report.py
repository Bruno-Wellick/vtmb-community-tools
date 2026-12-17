"""Small synthetic fixtures. Running the tests requires no game or network."""
import contextlib
import io
from pathlib import Path
import re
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
        self.assertNotIn("Remaining", out)

    def test_zip_remaining_formats_use_compressed_bytes(self):
        path = self.root / "formats.zip"
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("private/", b"")
            archive.writestr("private/no_extension", b"x" * 100)
            archive.writestr("private/a.DDS", b"x" * 50)
            archive.writestr("private/b.dds", b"x" * 60)
            for ext, size in zip(("wav", "vtf", "vmt", "mdl", "txt", "bin"), range(90, 30, -10)):
                archive.writestr("private/file." + ext, b"y" * size)
            archive.writestr("private/large.dat", b"z" * 4096, zipfile.ZIP_DEFLATED)
            packed = sum(item.compress_size for item in archive.infolist())
            remaining = 40 + archive.getinfo("private/large.dat").compress_size

        code, out, err = self.cli(path)
        self.assertEqual((code, err), (0, ""))
        rows = re.findall(r"^(\S+)\s+([\d,]+) bytes\s+([\d.]+)%$", out, re.MULTILINE)
        self.assertEqual([name for name, _, _ in rows],
                         [".dds", "other", ".wav", ".vtf", ".vmt", ".mdl", ".txt", "Remaining"])
        sizes = [int(size.replace(",", "")) for _, size, _ in rows]
        self.assertEqual(sizes, [110, 100, 90, 80, 70, 60, 50, remaining])
        self.assertEqual(sum(sizes), packed)
        self.assertEqual(rows[-1][2], f"{remaining * 100 / packed:.2f}")
        self.assertNotIn("private", out)

    def test_zip_seven_formats_rounds_half_up_without_remainder(self):
        path = self.root / "small.zip"
        with zipfile.ZipFile(path, "w") as archive:
            for i, size in enumerate([26, 1, 1, 1, 1, 1, 1]):
                archive.writestr(f"file.t{i}", b"x" * size)
        code, out, err = self.cli(path)
        self.assertEqual((code, err), (0, ""))
        self.assertNotIn("Remaining", out)
        self.assertEqual(out.count("3.13%"), 6)

    def test_zip_zero_payload_still_lists_remaining_formats(self):
        path = self.root / "empty_files.zip"
        with zipfile.ZipFile(path, "w") as archive:
            for i in range(9):
                archive.writestr(f"empty.t{i}", b"")
        code, out, err = self.cli(path)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out.count(" 0.00%"), 8)
        self.assertRegex(out, r"Remaining\s+0 bytes\s+0\.00%")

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

    def test_bad_file_does_not_hide_next(self):
        path = self.root / "run.csv"
        path.write_text("MsBetweenPresents\n" + "20\n" * 100)
        code, out, _ = self.cli(self.root / "missing.zip", path)
        self.assertEqual(code, 1)
        self.assertIn("50.0 presents/s", out)
