"""Synthetic configurations only. No game, mod or network required."""

import contextlib
import io
from pathlib import Path
import tempfile
import unittest

from modules import reduced_bloom as bloom


class ReducedBloomTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "private-source.conf"
        self.output = Path(tmp.name) / "private-preset.conf"
        self.source.write_bytes(b"rtx.bloom.intensity = 0.06\n")

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = bloom.main([str(self.source), *map(str, args)])
        messages = out.getvalue() + err.getvalue()
        self.assertNotIn("private-", messages)
        self.assertNotIn(str(self.source.parent), messages)
        return code, messages

    def test_preview_warns_when_enable_is_implicit(self):
        before = self.source.read_bytes()
        code, messages = self.run_cli()
        self.assertEqual(code, 0)
        self.assertIn("Dry run", messages)
        self.assertIn("0.06 -> 0.03", messages)
        self.assertIn("Check that bloom is enabled in game", messages)
        self.assertEqual(self.source.read_bytes(), before)
        self.assertEqual(list(self.source.parent.iterdir()), [self.source])

    def test_only_the_decimal_changes(self):
        data = (
            b"\xef\xbb\xbf# rtx.bloom.intensity = 0.09\r\n"
            b"rtx.bloom.enable = True\n"
            b"\trtx.bloom.intensity\t = 0.09  # private-note\r\n"
            b"rtx.other = 0.09 # caf\xc3\xa9"
        )
        self.source.write_bytes(data)
        code, messages = self.run_cli("--output", self.output)
        self.assertEqual(code, 0)
        self.assertNotIn("Check that bloom", messages)
        self.assertEqual(self.output.read_bytes(), data.replace(b"= 0.09  ", b"= 0.045  "))
        self.assertEqual(self.source.read_bytes(), data)

    def test_exact_decimal_halving(self):
        data = b"rtx.bloom.intensity=0.123456789012345678901234567891"
        result = bloom.reduced_bloom(data)[0]
        self.assertEqual(result, b"rtx.bloom.intensity=0.0617283945061728394506172839455")

    def test_refuses_unsafe_or_ambiguous_inputs(self):
        valid = self.source.read_bytes()
        invalid = [
            b"", b"# " + valid, valid * 2, valid + b"RTX.BLOOM.INTENSITY=1",
            valid + b"rtx.bloom.enable=False", valid + b"rtx.bloom.enable=maybe",
            valid + b"rtx.bloom.enable=True\n" * 2, valid + b"rtx.bloom.enable : True",
            b"[private-app]\n" + valid, b"\xff" + valid, valid + b"\0",
            valid + b"#" * bloom.MAX_BYTES,
        ]
        for value in (b"0.0", b"-1", b"NaN", b"Inf", b"1e5", b"1 2", b"private-key", b"9" * 33):
            invalid.append(b"rtx.bloom.intensity=" + value)
        for i, data in enumerate(invalid):
            with self.subTest(case=i):
                self.source.write_bytes(data)
                self.assertEqual(self.run_cli("--output", self.output)[0], 1)
                self.assertFalse(self.output.exists())
                self.assertEqual(self.source.read_bytes(), data)

    def test_never_overwrites_source_or_existing_output(self):
        self.output.write_bytes(b"private-data")
        for path in (self.source, self.output):
            before = path.read_bytes()
            self.assertEqual(self.run_cli("--output", path)[0], 1)
            self.assertEqual(path.read_bytes(), before)

    def test_io_errors_hide_paths(self):
        self.assertEqual(self.run_cli("--output", self.output / "private-file")[0], 1)
        self.source.unlink()
        self.assertEqual(self.run_cli()[0], 1)
