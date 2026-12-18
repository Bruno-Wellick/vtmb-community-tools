"""Build a pair of mesh-relative lights in memory for RTX Remix Runtime 1.6.1.

The caller owns scene inspection and placement. Never substitute example IDs,
instance ordinals or world coordinates for the player's verified local anchors.
This module has no file, game, network or installation access.
"""

from dataclasses import dataclass
import math
import re


@dataclass(frozen=True, repr=False)
class StairAnchor:
    """A verified mesh and a light center expressed in its object space."""

    mesh_hash: str
    local_center: tuple[float, float, float]


def _validate(anchor):
    if type(anchor) is not StairAnchor:
        raise ValueError("Expected a stair mesh anchor.")
    key = anchor.mesh_hash
    if type(key) is not str or not re.fullmatch(r"[a-f0-9]{16}", key) or not int(key, 16):
        raise ValueError("Expected a nonzero, lowercase, 16-digit geometry hash.")
    center = anchor.local_center
    if (
        type(center) is not tuple
        or len(center) != 3
        or not all(type(v) is float and math.isfinite(v) and abs(v) <= 100_000 for v in center)
    ):
        raise ValueError("Expected three bounded, finite local coordinates.")


def build_stair_layer(left, right, *, runtime):
    """Return a self-contained ASCII USDA layer for two distinct static meshes.

    Validate identity, placement and reuse against private captures first.
    Runtime matches the geometry hash across draws, including other locations.
    """
    if type(runtime) is not str or runtime != "1.6.1":
        raise ValueError("This builder targets RTX Remix Runtime 1.6.1 only.")
    _validate(left)
    _validate(right)
    if left.mesh_hash == right.mesh_hash:
        raise ValueError("The flights must have distinct geometry hashes.")

    # Runtime 1.6.1 reads child lights relative to the mesh replacement root.
    # Keep the original draw call. Supply neither geometry nor asset references.
    lines = [
        "#usda 1.0", "(", '    defaultPrim = "RootNode"', '    upAxis = "Z"', ")",
        'def Xform "RootNode"', "{", '    def Xform "meshes"', "    {",
    ]
    for anchor in sorted((left, right), key=lambda a: a.mesh_hash):
        lines.extend([
            f'        def Xform "mesh_{anchor.mesh_hash.upper()}"',
            "        {",
            "            custom int preserveOriginalDrawCall = 1",
            '            def SphereLight "Edge1"',
            "            {",
            "                color3f inputs:color = (1, 0.84, 0.68)",
            "                float inputs:radius = 3.0",
            "                float inputs:intensity = 8.0",
            f"                double3 xformOp:translate = {anchor.local_center}",
            '                uniform token[] xformOpOrder = ["xformOp:translate"]',
            "            }",
            "        }",
        ])
    lines.extend(["    }", "}", ""])
    return "\n".join(lines).encode("ascii")
