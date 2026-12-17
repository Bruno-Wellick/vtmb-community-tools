# Santa Monica · Ocean House Hotel

**60-second lobby route** · [Share feedback on issue #1](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/1) · [Performance](#performance)

**Proposed route awaiting validation by two players.** On the first hotel map, we assume the main staircase is visible from the entrance and that walking toward it for one second leaves room to turn without triggering an event. If either assumption fails, record where and stop the test.

1. In first person, stand inside the lobby with your back against the middle of the main entrance door. Look at the center of the bottom step of the main staircase. This is **P1**.
2. Save at P1 after the entrance sequences finish. Before each run, reload that same save, wait until you regain control, then wait 10 s. Keep the same field of view and vertical camera angle. Walk without running or crouching.
3. Start the timer and capture at P1. Complete two consecutive laps without using the door or stepping onto the stairs. Turn in place at a steady speed. Times are measured from the start of the capture.

| Lap 1 (s) | Lap 2 (s) | Action |
| --- | --- | --- |
| 0–4 | 30–34 | Hold the view of the staircase at P1. |
| 4–5 | 34–35 | Walk straight toward the stairs for one second and stop. |
| 5–8 | 35–38 | Turn 90° left. |
| 8–12 | 38–42 | **P2** · Hold the view toward the left wall. |
| 12–18 | 42–48 | Turn 180° right. Pass the center of the stairs at 15 or 45 seconds. |
| 18–22 | 48–52 | **P3** · Hold the view toward the right wall. |
| 22–25 | 52–55 | Turn 90° left to face the staircase again. |
| 25–27 | 55–57 | Walk straight backward until you touch the door. Wait if you arrive early. |
| 27–30 | 57–60 | Hold P1. At 60 s, stop the capture. |

Discard the run and reload if a loading screen, cutscene or interruption occurs, or if you fail to return to P1 on time. To validate the route, ask another player to follow this text alone. Each player should confirm they could repeat both laps and report the time and landmark of any confusing step.

## Performance

Use the [Performance form](../../.github/ISSUE_TEMPLATE/02-performance.yml). Change one variable between A and B. Run each setting three times on the same machine. Save one PresentMon CSV per run with a single swap chain. Analyze each file separately with [report.html](../../report.html) or [report.py](../../report.py). Share only the reviewed summary.

| Field | Details |
| --- | --- |
| Versions | Game, patch, mod, runtime, PresentMon |
| System | GPU, VRAM, CPU, RAM, OS, driver |
| Power | Power mode |
| Route | Ocean House lobby, P1 → P2 → P3 → P1 twice, 60 s |
| Display | Resolution, FOV, DLSS, HDR, frame generation, frame cap |
| Single change | Setting ___ · A = ___ · B = ___ |
| Interpretation | Observations and limitations |

Use the PresentMon `MsBetweenPresents` column and nearest-rank percentiles. The rate measures application presents. The number of frames shown on screen may differ.

| Run | Duration (s) | presents/s | P95 (ms) | P99 (ms) |
| --- | ---: | ---: | ---: | ---: |
| A1 | | | | |
| A2 | | | | |
| A3 | | | | |
| B1 | | | | |
| B2 | | | | |
| B3 | | | | |
