"""Synthetic lights and temporary demo projects only. No game or Toolkit required."""

import contextlib
from copy import deepcopy
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from modules.ocean_house import build_layer, compose, example_scene
from tools import ocean_house


class SyntheticLightingTests(unittest.TestCase):
    def test_only_stair_edge_changes_even_when_lights_are_reordered(self):
        scene = example_scene()
        scene["lights"].reverse()
        original = deepcopy(scene)
        expected = deepcopy(scene)
        expected["lights"][-1]["intensity"] = 5.0
        layer = build_layer(scene)
        enabled = compose(scene, layer)
        self.assertEqual(enabled, expected)
        self.assertEqual(layer["override"], expected["lights"][-1])
        enabled["lights"][0]["intensity"] = 0
        self.assertEqual(scene, original)
        self.assertEqual(compose(scene), original)

    def test_missing_ambiguous_misplaced_and_reused_targets(self):
        step, fill, street = example_scene()["lights"]
        for lights in (
            [fill, street],
            [step, {**fill, "role": "stair-edge"}, street],
            [{**step, "scene": "street"}, fill, street],
            [step, fill, street, {**step, "scene": "street"}],
            [step, fill, street, step],
        ):
            with self.subTest(lights=lights), self.assertRaises(ValueError):
                build_layer({**example_scene(), "lights": lights})

    def test_rejects_other_formats_runtimes_and_global_controls(self):
        for change in ({"format": "unknown"}, {"runtime": "synthetic-2"},
                       {"exposure": 1}, {"bloom": 0}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                build_layer({**example_scene(), **change})

    def test_invalid_inputs_and_overflow(self):
        for value in (0, -1, True, "4", None, float("nan"), float("inf"), 1.7e308):
            scene = example_scene()
            scene["lights"][0]["intensity"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                build_layer(scene)

    def test_rejects_stale_retargeted_or_malformed_layers(self):
        scene = example_scene()
        stale = build_layer(scene)
        scene["lights"][0]["intensity"] = 0.8
        valid = build_layer(scene)
        self.assertEqual(valid["override"]["intensity"], 1.0)
        for layer in (stale, {**valid, "override": scene["lights"][1]},
                      {**valid, "override": {**valid["override"], "intensity": True}},
                      {**valid, "runtime": "unknown"}, {**valid, "bloom": 1}):
            with self.subTest(layer=layer), self.assertRaises(ValueError):
                compose(scene, layer)


class SyntheticProjectTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.project = self.root / "local" / "sm" / "synthetic" / "demo"
        self.scene = self.project / "scene.json"
        self.overlay = self.project / "ocean-house.synthetic.json"

    def run_cli(self, *args, ok=True):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = ocean_house.main(list(args), root=self.root)
        message = output.getvalue()
        self.assertNotIn(str(self.root), message)
        self.assertNotIn("private-", message)
        self.assertEqual(code, 0 if ok else 1, message)
        return message

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.project.iterdir()}

    def assert_lighting(self, state, value):
        status = self.run_cli("status")
        self.assertIn(f"Lighting is {state}.", status)
        self.assertIn(f"stair-edge intensity {value}.", status)

    def test_preview_apply_restore_and_rebuild(self):
        self.run_cli("init")
        (self.project / "unrelated.txt").write_bytes(b"private-data")
        before = self.snapshot()
        self.assert_lighting("off", 4.0)
        preview = self.run_cli("preview")
        self.assertIn("Synthetic", preview)
        self.assertIn("4.0 -> 5.0", preview)
        self.assertEqual(self.snapshot(), before)

        self.run_cli("apply")
        active = self.snapshot()
        self.assert_lighting("on", 5.0)
        payload = self.overlay.read_bytes()
        package = json.loads(payload)
        self.assertEqual(package["scene_sha256"], sha256(before["scene.json"]).hexdigest())
        self.assertEqual(package["layer"], build_layer(example_scene()))
        self.assertEqual(active, {**before, self.overlay.name: payload})
        self.run_cli("init", ok=False)
        self.run_cli("apply", ok=False)
        self.assertEqual(self.snapshot(), active)

        self.run_cli("rollback")
        self.assert_lighting("off", 4.0)
        self.run_cli("rollback", ok=False)
        self.assertEqual(self.snapshot(), before)
        self.run_cli("apply")
        self.assertEqual(self.snapshot(), active)

    def test_named_project_is_isolated_from_default(self):
        self.run_cli("init")
        before = self.snapshot()
        named = ("--project", "trial2")
        self.run_cli("init", *named)
        self.run_cli("apply", *named)
        self.assertIn("Lighting is on.", self.run_cli("status", *named))
        self.assertIn("Lighting is off.", self.run_cli("status"))
        self.assertEqual(self.snapshot(), before)
        self.run_cli("rollback", *named)
        self.assertEqual(self.snapshot(), before)

    def test_project_may_share_a_parent_name(self):
        self.run_cli("init")
        for name in ("local", "sm", "synthetic"):
            with self.subTest(name=name):
                self.run_cli("init", "--project", name)
                self.assertTrue((self.project.parent / name / self.scene.name).is_file())
                self.run_cli("init", "--project", name, ok=False)

    def test_invalid_names_and_missing_projects_write_nothing(self):
        for name in ("", "..", "../private-file", "a/b", r"a\b", "CON", "a" * 49):
            with self.subTest(name=name):
                self.run_cli("init", "--project", name, ok=False)
        for action in ("preview", "status", "apply", "rollback"):
            self.run_cli(action, ok=False)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_rejects_changed_or_missing_source_without_removing_overlay(self):
        self.run_cli("init")
        original = self.scene.read_bytes()
        self.scene.write_bytes(original + b"\n")
        self.run_cli("apply", ok=False)
        self.assertFalse(self.overlay.exists())
        self.scene.write_bytes(original)
        self.run_cli("apply")
        self.scene.write_bytes(original.replace(b"synthetic-1", b"synthetic-2"))
        before = self.snapshot()
        self.run_cli("rollback", ok=False)
        self.assertEqual(self.snapshot(), before)
        self.scene.unlink()
        self.run_cli("rollback", ok=False)
        self.assertEqual(self.overlay.read_bytes(), before[self.overlay.name])

    def test_never_overwrites_or_removes_foreign_sidecar(self):
        self.run_cli("init")
        self.overlay.write_bytes(b"private-data")
        before = self.snapshot()
        for action in ("status", "apply", "rollback"):
            self.run_cli(action, ok=False)
        self.assertEqual(self.snapshot(), before)

    def test_partial_writes_are_cleaned_up(self):
        def partial_write(stream, payload):
            stream.write(payload[:8])
            raise OSError("private-error")

        with patch.object(ocean_house, "_write_payload", partial_write):
            self.run_cli("init", ok=False)
        self.assertFalse(self.project.exists())
        self.run_cli("init")
        before = self.snapshot()
        with patch.object(ocean_house, "_write_payload", partial_write):
            self.run_cli("apply", ok=False)
        self.assertEqual(self.snapshot(), before)

    def test_failed_removal_keeps_project_intact(self):
        self.run_cli("init")
        self.run_cli("apply")
        before = self.snapshot()
        with patch.object(Path, "unlink", side_effect=PermissionError("private-error")):
            self.run_cli("rollback", ok=False)
        self.assertEqual(self.snapshot(), before)
        self.run_cli("rollback")

    def test_rollback_preserves_replacement_after_verification(self):
        self.run_cli("init")
        self.run_cli("apply")
        replacement = self.root / "replacement"
        replacement.write_bytes(b"private-data")
        remove = ocean_house._remove_sidecar

        def swap_then_remove(output, verified):
            replacement.replace(output)
            remove(output, verified)

        with patch.object(ocean_house, "_remove_sidecar", swap_then_remove):
            self.run_cli("rollback", ok=False)
        self.assertEqual(self.overlay.read_bytes(), b"private-data")

    def test_rejects_symlinked_parent_and_dangling_output(self):
        other = self.root / "other"
        other.mkdir()
        link = self.root / "local"
        try:
            link.symlink_to(other, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Directory symlinks unavailable")
        self.run_cli("init", ok=False)
        self.assertEqual(list(other.iterdir()), [])
        link.unlink()
        self.run_cli("init")
        self.overlay.symlink_to(other / "missing")
        self.run_cli("apply", ok=False)
        self.run_cli("rollback", ok=False)
        self.assertTrue(self.overlay.is_symlink())
        self.assertEqual(list(other.iterdir()), [])

    def test_valid_bytes_in_hardlinked_files_are_refused(self):
        self.run_cli("init")
        duplicate = self.root / "copy"
        try:
            duplicate.hardlink_to(self.scene)
        except (OSError, NotImplementedError):
            self.skipTest("Hard links unavailable")
        self.run_cli("apply", ok=False)
        self.assertFalse(self.overlay.exists())
        duplicate.unlink()
        self.run_cli("apply")
        duplicate.hardlink_to(self.overlay)
        self.run_cli("rollback", ok=False)
        self.assertTrue(duplicate.samefile(self.overlay))
