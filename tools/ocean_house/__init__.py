"""Rehearse Ocean House lighting offline using a synthetic project only."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys

from modules.ocean_house import build_layer, compose, example_scene


ROOT = Path(__file__).absolute().parents[2]
SCENE = "scene.json"
SIDECAR = "ocean-house.synthetic.json"


class Refused(ValueError):
    """Only fixed, non-private messages may be displayed."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refused("Expected init, preview, status, apply or rollback and optional --project NAME.")


def _encode(data):
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")


def _is_link(info):
    # Also refuse Windows directory junctions on Python versions without Path.is_junction.
    return stat.S_ISLNK(info.st_mode) or (
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def _check_directory(path):
    info = path.lstat()
    if _is_link(info) or not stat.S_ISDIR(info.st_mode):
        raise Refused("Project directories must be real directories without links.")


def _project(root, name, create):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,47}", name) or re.fullmatch(
        r"CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9]", name.upper()
    ):
        raise Refused("Use a short project name with ASCII letters, numbers, underscores or hyphens.")
    parent = root
    _check_directory(parent)
    for part in ("local", "sm", "synthetic"):
        parent = parent / part
        if create:
            parent.mkdir(exist_ok=True)
        _check_directory(parent)
    project = parent / name
    if create:
        project.mkdir()  # Never reuse an existing project.
    _check_directory(project)
    return project


def _verify(path, expected):
    info = path.lstat()
    if _is_link(info) or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise Refused("Synthetic files must be regular files without links.")
    # Pin the complete generated representation, including version and whitespace.
    # The read bound is the known fixture size, regardless of the supplied file size.
    with path.open("rb") as stream:
        if not os.path.samestat(info, os.fstat(stream.fileno())):
            raise Refused("File changed during verification.")
        data = stream.read(len(expected) + 1)
    if sha256(data).digest() != sha256(expected).digest():
        raise Refused("Synthetic data changed or incompatible. Keep it and init a new project.")
    return info


def _present(path):
    try:
        path.lstat()  # A dangling symlink also counts as present.
    except FileNotFoundError:
        return False
    return True


def _write_payload(stream, payload):
    if stream.write(payload) != len(payload):
        raise OSError("Short write")
    stream.flush()
    os.fsync(stream.fileno())


def _write_new(path, payload, original=None):
    created = None
    try:
        with path.open("xb", buffering=0) as stream:
            created = os.fstat(stream.fileno())
            _write_payload(stream, payload)
        verified = _verify(path, payload)
        if not os.path.samestat(created, verified):
            raise Refused("A different file replaced the new synthetic file.")
        if original is not None:
            _verify(path.parent / SCENE, original)
    except BaseException:
        # A failed write, flush or close must never remove a replacement file.
        if created is not None and _present(path):
            current = path.lstat()
            if os.path.samestat(created, current) and current.st_nlink == 1:
                path.unlink()
        raise


def _remove_sidecar(output, verified):
    current = output.lstat()
    if (
        not os.path.samestat(verified, current) or _is_link(current)
        or current.st_nlink != 1 or current.st_size != verified.st_size
        or current.st_mtime_ns != verified.st_mtime_ns
        or current.st_ctime_ns != verified.st_ctime_ns
    ):
        raise Refused("Sidecar changed during verification. Rollback stopped.")
    output.unlink()


def _run(project, action):
    source = project / SCENE
    output = project / SIDECAR
    scene = example_scene()
    original = _encode(scene)
    if action == "init":
        try:
            _write_new(source, original)
        except BaseException:
            project.rmdir()  # Only removes the newly created directory if still empty.
            raise
        return "Created a new synthetic project. Lighting is off."

    # No external JSON is interpreted. Only the exact generated fixture is supported.
    _verify(source, original)
    layer = build_layer(scene)
    sidecar = _encode({
        "format": "vtmb-ocean-synthetic-package/1",
        "scene_sha256": sha256(original).hexdigest(),
        "layer": layer,
    })
    active = _verify(output, sidecar) if _present(output) else None
    if action in ("preview", "status"):
        before = compose(scene)
        after = compose(scene, layer)
        (old, new), = (
            (a["intensity"], b["intensity"])
            for a, b in zip(before["lights"], after["lights"], strict=True) if a != b
        )
        if action == "status":
            state = "on" if active else "off"
            return f"Lighting is {state}. Lobby stair-edge intensity {new if active else old}."
        return (
            f"Preview lobby stair-edge intensity {old} -> {new}. "
            "Lobby fill and street unchanged. No writes."
        )
    if action == "apply":
        if active:
            raise Refused("Already applied. Roll back before reapplying.")
        _write_new(output, sidecar, original)
        return "Applied the synthetic sidecar. The source scene is unchanged."

    if action == "rollback":
        if not active:
            raise Refused("No active sidecar to roll back.")
        _remove_sidecar(output, active)
        _verify(source, original)
        if _present(output):
            raise Refused("Could not verify sidecar removal.")
        return "Rolled back. Verified the original scene and sidecar removal."
    raise Refused("Unsupported synthetic project action.")


def main(argv=None, *, root=ROOT):
    """Run the synthetic CLI. Tests may supply an isolated repository root."""
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=("init", "preview", "status", "apply", "rollback"))
    parser.add_argument("--project", default="demo", metavar="NAME")
    try:
        args = parser.parse_args(argv)
        project = _project(Path(root), args.project, args.action == "init")
        result = _run(project, args.action)
    except Refused as exc:
        print(exc, file=sys.stderr)
    except FileExistsError:
        print("Already exists. Choose a new synthetic project.", file=sys.stderr)
    except FileNotFoundError:
        print("Missing synthetic project or scene. Run init on an unused name.", file=sys.stderr)
    except (OSError, ValueError):
        print("Could not safely access or validate the synthetic project.", file=sys.stderr)
    else:
        print("Synthetic only.", result)
        return 0
    return 1
