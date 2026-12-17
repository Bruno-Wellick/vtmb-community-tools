"""Preview or write a new RTX Remix configuration with half the bloom intensity."""

import argparse
from decimal import Decimal, localcontext
from pathlib import Path
import re
import sys


MAX_BYTES = 1024 * 1024
INTENSITY = "rtx.bloom.intensity"
ENABLE = "rtx.bloom.enable"
SETTING = re.compile(r"[ \t]*(rtx\.bloom\.(?:intensity|enable))[ \t]*=[ \t]*([^ \t]+)[ \t]*")


def reduced_bloom(data):
    """Edit just one decimal in a flat UTF-8 file. Keep the BOM and line endings."""
    text = data.decode("utf-8")
    if "\x00" in text or "\r" in text.replace("\r\n", ""):
        raise ValueError("Use a text configuration with LF or CRLF line endings.")
    bom = text[:1] if text.startswith("\ufeff") else ""
    lines = text[len(bom):].split("\n")
    seen = set()
    for i, line in enumerate(lines):
        code = line.removesuffix("\r").partition("#")[0]
        if code.lstrip().startswith("["):
            raise ValueError("Use a flat configuration without sections.")
        if INTENSITY not in code.lower() and ENABLE not in code.lower():
            continue
        match = SETTING.fullmatch(code)
        if not match:
            raise ValueError("Ambiguous bloom setting. Check the key and assignment syntax.")
        key, value = match.groups()
        if key in seen:
            raise ValueError("Duplicate bloom setting.")
        seen.add(key)
        if key == ENABLE:
            if value.lower() != "true":
                raise ValueError("Bloom is disabled or its enable setting is invalid.")
            continue

        if len(value) > 32 or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value) or Decimal(value) <= 0:
            raise ValueError("Use a positive decimal intensity of at most 32 characters.")
        old = value
        with localcontext() as ctx:
            ctx.prec = len(old) + 1
            new = format(Decimal(old) / 2, "f")
        lines[i] = line[:match.start(2)] + new + line[match.end(2):]

    if INTENSITY not in seen:
        raise ValueError("Missing explicit rtx.bloom.intensity setting.")
    return (bom + "\n".join(lines)).encode("utf-8"), old, new, ENABLE in seen


class Parser(argparse.ArgumentParser):
    def error(self, message):
        # argparse's default error can echo private command-line arguments.
        super().error("Expected a source file and an optional --output file.")


def main(argv=None):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("source", type=Path, help="Local copy of a flat UTF-8 rtx.conf, up to 1 MiB")
    parser.add_argument("--output", type=Path, help="Create a new file. Omit for a dry run.")
    args = parser.parse_args(argv)
    try:
        if not args.source.is_file():
            raise ValueError("Provide a readable configuration file.")
        with args.source.open("rb") as src:
            data = src.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("The configuration exceeds 1 MiB.")
        preset, old, new, explicit = reduced_bloom(data)
        if args.output is not None:
            with args.output.open("xb") as dst:
                dst.write(preset)
    except FileExistsError:
        print("The output already exists. Choose a new file.", file=sys.stderr)
        return 1
    except UnicodeError:
        print("Use a UTF-8 configuration.", file=sys.stderr)
        return 1
    except OSError:
        print("Could not read the source or write the new file.", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1

    print("New configuration written." if args.output else "Dry run. No files written.")
    print(f"{INTENSITY}   {old} -> {new}")
    if not explicit:
        print("No explicit rtx.bloom.enable setting. Check that bloom is enabled in game.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
