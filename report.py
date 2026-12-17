"""Local ZIP and PresentMon summaries. Standard library only."""
import argparse
from collections import Counter
import csv
import math
from pathlib import Path
import re
import sys
import zipfile


def payload_percent(size, total):
    """Round to hundredths of a percent, with exact ties rounded up as in report.html."""
    if not total:
        return 0
    hundredths = (size * 10_000 + total // 2) // total
    return hundredths / 100


def archive_report(path):
    sizes = Counter()
    marks = Counter()
    count = raw = 0
    with zipfile.ZipFile(path, "r") as pack:
        for item in pack.infolist():
            if item.is_dir():
                continue
            count += 1
            raw += item.file_size
            ext = re.search(r"\.([a-z0-9]{1,10})$", item.filename, re.ASCII | re.I)
            sizes[ext.group(0).lower() if ext else "other"] += item.compress_size
            if item.file_size:
                marks[(item.file_size, item.CRC)] += 1
    if not count:
        raise ValueError("ZIP vacío")
    total = sum(sizes.values())
    if total > path.stat().st_size:
        raise ValueError("El índice indica más bytes comprimidos que el tamaño del ZIP")
    rows = sizes.most_common(7)
    if len(sizes) > len(rows):
        remaining = total - sum(size for _, size in rows)
        rows.append(("Remaining", remaining))
    print("ZIP metadata only")
    print(f"Download {path.stat().st_size:,} bytes | Logical size {raw:,} bytes | Files {count:,}")
    print(f"File types by compressed payload, excluding ZIP overhead | {total:,} bytes")
    for key, size in rows:
        print(f"{key:12s} {size:15,} bytes  {payload_percent(size, total):6.2f}%")
    groups = [n for n in marks.values() if n > 1]
    print(f"Groups with matching CRC32 and size | {len(groups)}")
    print(f"Additional entries in those groups | {sum(n-1 for n in groups)}")
    print("Empty files excluded from matching. These matches do not establish savings.")


def frame_report(path):
    if path.stat().st_size > 32 * 1024 * 1024:
        raise ValueError("Usa una pasada por CSV de hasta 32 MiB")
    frames, skipped, identity = [], 0, None
    with path.open(encoding="utf-8-sig", newline="") as src:
        head = src.readline()
        sep = next((s for s in (",", ";", "\t") if "msbetweenpresents" in
                    [v.strip().lower() for v in next(csv.reader([head], delimiter=s))]), None)
        if not sep:
            raise ValueError("Falta MsBetweenPresents en el CSV")
        names = [v.strip().lower() for v in next(csv.reader([head], delimiter=sep))]
        fields = [names.index(k) for k in ("application", "processid", "swapchainaddress") if k in names]
        idx = names.index("msbetweenpresents")
        for row in csv.reader(src, delimiter=sep):
            if not row:
                continue
            if len(row) != len(names):
                raise ValueError("Fila CSV incompleta")
            key = tuple(row[i].strip().lower() for i in fields)
            if identity is not None and key != identity:
                raise ValueError("El CSV mezcla procesos o cadenas de presentación")
            identity = key
            try:
                dt = float(row[idx].replace(",", "."))
            except ValueError:
                dt = math.nan
            if math.isfinite(dt) and dt > 0:
                frames.append(dt)
            else:
                skipped += 1
    frames.sort()
    n = len(frames)
    if n < 100:
        raise ValueError("Se necesitan al menos 100 intervalos válidos")
    elapsed = math.fsum(frames) / 1000
    if not math.isfinite(elapsed) or elapsed <= 0 or not math.isfinite(n / elapsed):
        raise ValueError("Duración inválida")
    print(f"PresentMon | {n} intervals | {elapsed:.1f} s | {n/elapsed:.1f} presents/s")
    print(" | ".join(f"P{k} {frames[(k*n+99)//100-1]:.2f} ms" for k in (50, 95, 99)))
    print(f"Intervals > 1/30 s | {sum(t > 1000/30 for t in frames)} | Ignored samples {skipped}")


def main():
    parser = argparse.ArgumentParser(description="Lee índices ZIP y CSV de PresentMon. No instala ni cambia archivos.")
    parser.add_argument("archivos", type=Path, nargs="+", help="ZIP del mod o CSV de una pasada")
    errors = 0
    for i, path in enumerate(parser.parse_args().archivos, 1):
        print(f"--- {i} ---")
        try:
            if path.suffix.lower() == ".zip":
                archive_report(path)
            elif path.suffix.lower() == ".csv":
                frame_report(path)
            else:
                raise ValueError("Usa únicamente ZIP o CSV")
        except (OSError, EOFError, ValueError, OverflowError, csv.Error, zipfile.BadZipFile) as error:
            reason = str(error) if type(error) is ValueError else type(error).__name__
            print("No se pudo analizar la entrada", i, "-", reason, file=sys.stderr)
            errors += 1
    return int(errors > 0)


if __name__ == "__main__":
    sys.exit(main())
