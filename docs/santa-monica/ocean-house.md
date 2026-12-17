# Santa Mónica · Ocean House · 60 s

[Español](#español) · [English](#english) · [Performance](#performance) · [#1](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/1)

## Español

**Propuesta pendiente de validación por dos jugadores.** En el primer mapa del hotel, suponemos que desde la entrada se ve la escalera principal y que un segundo de caminata hacia ella deja espacio para girar sin activar un evento. Si falla algún supuesto, anota en qué punto y detén la prueba.

1. En primera persona, dentro del vestíbulo, colócate de espaldas a la puerta principal, en contacto con el centro de su cara interior. Mira al centro del primer peldaño de la escalera principal. Esta es la posición **P1**.
2. Guarda en P1 cuando terminen las secuencias de entrada. Antes de cada pasada carga esa misma partida, espera a recuperar el control y deja pasar 10 s. Mantén el campo de visión y la inclinación vertical. Usa el modo caminar, sin correr ni agacharte.
3. Inicia el cronómetro y la captura en P1. Haz dos vueltas seguidas, sin usar la puerta ni pisar la escalera. Gira sobre el sitio a velocidad uniforme. Los tiempos se cuentan desde el inicio de la captura.

| Vuelta 1 (s) | Vuelta 2 (s) | Acción |
| --- | --- | --- |
| 0–4 | 30–34 | Mantén la vista en la escalera desde P1. |
| 4–5 | 34–35 | Camina recto hacia la escalera durante un segundo y detente. |
| 5–8 | 35–38 | Gira 90° a la izquierda. |
| 8–12 | 38–42 | **P2** · Mantén la vista hacia la pared izquierda. |
| 12–18 | 42–48 | Gira 180° a la derecha. Cruza el centro de la escalera en el segundo 15 o 45. |
| 18–22 | 48–52 | **P3** · Mantén la vista hacia la pared derecha. |
| 22–25 | 52–55 | Gira 90° a la izquierda hasta volver a mirar hacia la escalera. |
| 25–27 | 55–57 | Retrocede en línea recta hasta tocar la puerta. Si llegas antes, espera. |
| 27–30 | 57–60 | Mantén P1. Al llegar a 60 s, detén la captura. |

Descarta y repite desde la partida guardada si hay una carga, cinemática o interrupción, o si no vuelves a P1 a tiempo. Para validar la ruta, pide a otra persona que la siga solo con este texto. Cada jugador debe confirmar que pudo repetir ambas vueltas y señalar el segundo y la referencia que le costó identificar.

## English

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

Usa la [ficha Performance](../../.github/ISSUE_TEMPLATE/02-performance.yml). Cambia una sola variable entre A y B. Haz tres pasadas por ajuste en el mismo equipo. Guarda un CSV de PresentMon por pasada con una única cadena de presentación. Analiza cada archivo por separado con [report.html](../../report.html) o [report.py](../../report.py). Comparte solo el resumen revisado.

Use the [Performance form](../../.github/ISSUE_TEMPLATE/02-performance.yml). Change one variable between A and B. Run each setting three times on the same machine. Save one PresentMon CSV per run with a single swap chain. Analyze each file separately with [report.html](../../report.html) or [report.py](../../report.py). Share only the reviewed summary.

| Campo / Field | Datos / Details |
| --- | --- |
| Versiones / Versions | Juego / game, parche / patch, mod, runtime, PresentMon |
| Equipo / System | GPU, VRAM, CPU, RAM, SO / OS, controlador / driver |
| Energía / Power | Modo de energía / power mode |
| Recorrido / Route | Ocean House, vestíbulo / lobby, P1 → P2 → P3 → P1 × 2, 60 s |
| Imagen / Display | Resolución / resolution, FOV, DLSS, HDR, generación de fotogramas / frame generation, límite de FPS / FPS cap |
| Único cambio / Single change | Ajuste / setting ___ · A = ___ · B = ___ |
| Interpretación / Interpretation | Resultado observado y limitaciones / observations and limitations |

PresentMon · `MsBetweenPresents` · rango más próximo / nearest rank. La tasa mide llamadas a Present. The rate measures application presents.

| Pasada / Run | Duración / Duration (s) | presents/s | P95 (ms) | P99 (ms) |
| --- | ---: | ---: | ---: | ---: |
| A1 | | | | |
| A2 | | | | |
| A3 | | | | |
| B1 | | | | |
| B2 | | | | |
| B3 | | | | |
