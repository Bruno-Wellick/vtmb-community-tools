"""Build and preview one synthetic lighting override. No game or Remix output."""

from copy import deepcopy
from math import isfinite
from sys import float_info


_FORMAT = "vtmb-ocean-synthetic/1"
_RUNTIME = "synthetic-1"
_STEP = "synthetic-step"

# Only these invented identities and scopes belong to the offline fixture.
_LIGHTS = {
    _STEP: ("lobby", "stair-edge", 4.0),
    "synthetic-fill": ("lobby", "fill", 1.0),
    "synthetic-street": ("street", "lamp", 3.0),
}


def example_scene():
    """Return a fresh baseline with a lobby fill and a second location as controls."""
    return {
        "format": _FORMAT,
        "runtime": _RUNTIME,
        "lights": [
            {"id": key, "scene": room, "role": role, "intensity": value}
            for key, (room, role, value) in _LIGHTS.items()
        ],
    }


def _validate(scene):
    if (
        not isinstance(scene, dict)
        or scene.keys() != {"format", "runtime", "lights"}
        or scene["format"] != _FORMAT
        or scene["runtime"] != _RUNTIME
        or not isinstance(scene["lights"], list)
    ):
        raise ValueError("Expected the supported synthetic scene and runtime.")

    seen = set()
    for light in scene["lights"]:
        if not isinstance(light, dict) or light.keys() != {"id", "scene", "role", "intensity"}:
            raise ValueError("Invalid synthetic light record.")
        key = light["id"]
        if not isinstance(key, str) or key not in _LIGHTS or key in seen:
            raise ValueError("Unknown or reused synthetic light identifier.")
        # A second lobby stair-edge candidate would violate its assigned scope.
        if (light["scene"], light["role"]) != _LIGHTS[key][:2]:
            raise ValueError("Ambiguous or misplaced synthetic light.")
        seen.add(key)
        value = light["intensity"]
        if type(value) not in (int, float) or not float_info.min <= value <= float_info.max:
            raise ValueError("Expected a positive, finite, normal light intensity.")

    if seen != _LIGHTS.keys():
        raise ValueError("Missing synthetic stair light or comparison light.")


def build_layer(scene):
    """Raise only the synthetic stair-edge intensity by 25% in arbitrary units."""
    _validate(scene)
    step = next(light for light in scene["lights"] if light["id"] == _STEP)
    intensity = step["intensity"] * 1.25
    if not isfinite(intensity):
        raise ValueError("The synthetic intensity increase exceeds the supported range.")
    return {
        "format": "vtmb-ocean-synthetic-layer/1",
        "runtime": _RUNTIME,
        "override": {**step, "intensity": intensity},
    }


def compose(scene, layer=None):
    """Return a fresh preview. Omit the layer for the original baseline."""
    if layer is None:
        _validate(scene)
        return deepcopy(scene)

    expected = build_layer(scene)
    # Python considers True equal to 1.0, so also check the numeric type.
    if layer != expected or type(layer["override"]["intensity"]) not in (int, float):
        raise ValueError("Layer does not match the synthetic staircase adjustment.")
    result = deepcopy(scene)
    for light in result["lights"]:
        if light["id"] == _STEP:
            light["intensity"] = expected["override"]["intensity"]
    return result
