# Offline reports and playtesting

Use the report tools to compare a specific change or write a reproducible bug report. You can try both tools without a game installation.

## Create a report

Download the repository from **Code → Download ZIP**, extract it and open [report.html](../report.html) locally in a current desktop browser. You can type observations without attaching files, compare two runs, or inspect a ZIP index. Check the draft before copying it into GitHub.

Alternatively, run [report.py](../report.py) with Python 3.10 or later. These example paths assume your files are under the ignored `local/` directory.

```powershell
python report.py local/package.zip
python report.py local/A1.csv local/A2.csv local/A3.csv local/B1.csv local/B2.csv local/B3.csv
```

The command prints one summary per file in input order. Keep the mapping between run numbers and settings. The browser accepts one A and one B at a time.

## Run a comparison

1. Use the same save, route, resolution, hardware, driver and power mode. Record game, patch, mod and runtime versions, DLSS or other upscaling, HDR, frame generation and any frame cap.
2. Wait until loading finishes. Capture the same 60 seconds three times per configuration. Change one variable between A and B. Repeat any run interrupted by a loading screen or cutscene.
3. Save one [PresentMon](https://github.com/GameTechDev/PresentMon/blob/main/README-ConsoleApplication.md) CSV per run. Each file needs a single presentation stream, a `MsBetweenPresents` column, at least 100 positive, finite intervals and a size of at most 32 MiB.
4. Use the [Performance form](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/new?template=02-performance.yml). Include one line per run with duration, presents per second, P95 and P99 in milliseconds. Note the change tested and any uncertainty.

P95 and P99 use nearest rank. At P99, at least 99% of the recorded intervals were that short or shorter. The rate measures application calls to Present. The number of frames shown on screen may differ.

## Inspect a ZIP

Both tools read the archive index and group compressed payload size by extension. Matches in size and CRC32 are leads for further inspection. They do not prove duplicate content or justify deleting files.

Keep source files, captures and personal details on your device. Share only a summary you have reviewed.
