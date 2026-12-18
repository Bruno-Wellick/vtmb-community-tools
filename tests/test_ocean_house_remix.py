"""Synthetic mesh identities and positions. No scene, renderer or installation required."""

import errno
import math
import os
import sys
import unittest
from unittest.mock import patch

from modules.ocean_house.remix import StairAnchor, build_stair_layer
from tools.ocean_house.transient import StairPreview


LEFT = StairAnchor("bbbbbbbbbbbbbbbb", (-4.25, 2.5, 6.0))
RIGHT = StairAnchor("aaaaaaaaaaaaaaaa", (3.125, -1.5, 7.0))


class RemixLayerTests(unittest.TestCase):
    def test_only_two_mesh_relative_lights_preserving_original_draws(self):
        # Compare the complete layer so extra geometry, asset references and
        # changes to global rendering settings cannot slip into the output.
        expected = b"""#usda 1.0
(
    defaultPrim = "RootNode"
    upAxis = "Z"
)
def Xform "RootNode"
{
    def Xform "meshes"
    {
        def Xform "mesh_AAAAAAAAAAAAAAAA"
        {
            custom int preserveOriginalDrawCall = 1
            def SphereLight "Edge1"
            {
                color3f inputs:color = (1, 0.84, 0.68)
                float inputs:radius = 3.0
                float inputs:intensity = 8.0
                double3 xformOp:translate = (3.125, -1.5, 7.0)
                uniform token[] xformOpOrder = ["xformOp:translate"]
            }
        }
        def Xform "mesh_BBBBBBBBBBBBBBBB"
        {
            custom int preserveOriginalDrawCall = 1
            def SphereLight "Edge1"
            {
                color3f inputs:color = (1, 0.84, 0.68)
                float inputs:radius = 3.0
                float inputs:intensity = 8.0
                double3 xformOp:translate = (-4.25, 2.5, 6.0)
                uniform token[] xformOpOrder = ["xformOp:translate"]
            }
        }
    }
}
"""
        with patch("builtins.open") as builtin, patch("io.open") as stream, patch("os.open") as fd:
            for first, second in ((LEFT, RIGHT), (RIGHT, LEFT)):
                data = build_stair_layer(first, second, runtime="1.6.1")
                self.assertIs(type(data), bytes)
                self.assertEqual(data, expected)
            for opener in (builtin, stream, fd):
                opener.assert_not_called()

    def test_nonzero_padded_hash_and_inclusive_local_limits(self):
        anchor = StairAnchor("0000000000000001", (-100000.0, 0.0, 100000.0))
        data = build_stair_layer(LEFT, anchor, runtime="1.6.1")
        self.assertIn(b'def Xform "mesh_0000000000000001"', data)
        self.assertIn(b"double3 xformOp:translate = (-100000.0, 0.0, 100000.0)", data)

    def test_same_mesh_is_rejected_even_with_different_positions(self):
        for other in (LEFT, StairAnchor(LEFT.mesh_hash, RIGHT.local_center)):
            with self.assertRaises(ValueError):
                build_stair_layer(LEFT, other, runtime="1.6.1")

    def reject_either_side(self, bad):
        for first, second in ((bad, RIGHT), (RIGHT, bad)):
            with self.subTest(first=first, second=second), self.assertRaises(ValueError):
                build_stair_layer(first, second, runtime="1.6.1")

    def test_missing_anchors_and_malformed_or_injected_hashes(self):
        for value in (None, {}, (LEFT.mesh_hash, LEFT.local_center)):
            self.reject_either_side(value)
        for key in (None, 42, b"b" * 16, "", "0" * 16, "B" * 16, "b" * 15, "b" * 17,
                    "g" * 16, "１" * 16, "b" * 16 + "\n", "mesh_" + LEFT.mesh_hash,
                    LEFT.mesh_hash + '"\n{ references = @other.usda@ }'):
            self.reject_either_side(StairAnchor(key, LEFT.local_center))

    def test_malformed_nonfinite_and_out_of_range_placements(self):
        class InjectedFloat(float):
            def __repr__(self):
                return "0)\n references = @other.usda@"

        for center in (None, [0.0] * 3, (), (0.0,) * 2, (0.0,) * 4):
            self.reject_either_side(StairAnchor(LEFT.mesh_hash, center))
        outside = math.nextafter(100000.0, math.inf)
        for axis in range(3):
            for value in (None, False, 1, "1.0", math.nan, math.inf, -math.inf, outside,
                          -outside, InjectedFloat(0.0)):
                center = list(LEFT.local_center)
                center[axis] = value
                self.reject_either_side(StairAnchor(LEFT.mesh_hash, tuple(center)))

    def test_exact_runtime_required(self):
        for runtime in (None, 1.6, b"1.6.1", "1.6", "1.6.0", "1.6.2", "1.6.1\n", "synthetic-1"):
            with self.subTest(runtime=runtime), self.assertRaises(ValueError):
                build_stair_layer(LEFT, RIGHT, runtime=runtime)
        with self.assertRaises(TypeError):
            build_stair_layer(LEFT, RIGHT)


class StairPreviewTests(unittest.TestCase):
    def test_preview_and_disabled_context_allocate_nothing(self):
        trial = StairPreview(LEFT, RIGHT, "1.6.1")
        with patch.object(os, "memfd_create", create=True) as create:
            self.assertEqual(trial.preview(), build_stair_layer(LEFT, RIGHT, runtime="1.6.1"))
            with trial.activate() as fd:
                self.assertIsNone(fd)
            with trial.activate(enabled=False) as fd:
                self.assertIsNone(fd)
            create.assert_not_called()

    def test_invalid_opt_in_or_preview_fails_before_allocation(self):
        trial = StairPreview(LEFT, RIGHT, "1.6.1")
        with patch.object(os, "memfd_create", create=True) as create:
            for value in (None, 0, 1, "true", "false"):
                with self.subTest(value=value), self.assertRaises(ValueError):
                    with trial.activate(enabled=value):
                        self.fail("Invalid opt-in accepted")
            for invalid in (StairPreview(LEFT, LEFT, "1.6.1"), StairPreview(LEFT, RIGHT, "1.6.2")):
                with self.assertRaises(ValueError), invalid.activate(enabled=True):
                    self.fail("Invalid layer activated")
            create.assert_not_called()


@unittest.skipUnless(sys.platform == "linux" and hasattr(os, "memfd_create"), "Requires Linux memfd support")
class SealedLayerTests(unittest.TestCase):
    def setUp(self):
        self.trial = StairPreview(LEFT, RIGHT, "1.6.1")

    def assert_closed(self, fd):
        with self.assertRaises(OSError) as error:
            os.fstat(fd)
        self.assertEqual(error.exception.errno, errno.EBADF)

    def test_sealed_preview_then_close(self):
        import fcntl

        data = self.trial.preview()
        with self.trial.activate(enabled=True) as fd:
            self.assertFalse(os.get_inheritable(fd))
            # Some Linux Python builds omit seal constants. Exercise the
            # actual write and resize restrictions on every supported build.
            if hasattr(fcntl, "F_GET_SEALS"):
                seals = fcntl.F_SEAL_WRITE | fcntl.F_SEAL_GROW | fcntl.F_SEAL_SHRINK | fcntl.F_SEAL_SEAL
                self.assertEqual(fcntl.fcntl(fd, fcntl.F_GET_SEALS) & seals, seals)
            self.assertEqual(os.read(fd, len(data) + 1), data)
            with self.assertRaises(OSError):
                os.pwrite(fd, b"x", 0)
            for size in (0, len(data) + 1):
                with self.assertRaises(OSError):
                    os.ftruncate(fd, size)
            self.assertEqual(os.pread(fd, len(data) + 1, 0), data)
        self.assert_closed(fd)

    def test_exception_in_consumer_still_closes_descriptor(self):
        with self.assertRaisesRegex(RuntimeError, "synthetic failure"):
            with self.trial.activate(enabled=True) as fd:
                raise RuntimeError("synthetic failure")
        self.assert_closed(fd)

    def test_short_write_and_failed_verification_never_yield(self):
        write = os.write
        for operation, action in (("os.write", lambda fd, data: write(fd, data[:7])),
                                  ("fcntl.fcntl", lambda *args: 0),
                                  ("os.pread", lambda fd, size, offset: b"incorrect")):
            with self.subTest(operation=operation), patch(operation, side_effect=action) as call:
                with self.assertRaises(OSError), self.trial.activate(enabled=True):
                    self.fail("Unverified descriptor returned")
                self.assert_closed(call.call_args.args[0])
