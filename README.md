# VTMB Community Tools

**[Español](#español) · [English](#english) · [Contributing / Colaborar](CONTRIBUTING.md) · [First tasks / Primeras tareas](ROADMAP.md)**

## Español

Este proyecto independiente ayuda a comparar el rendimiento y documentar errores de los mods gráficos de *Vampire: The Masquerade – Bloodlines* (2004). Queremos que dos personas con equipos distintos puedan repetir una prueba y entender qué cambió.

No hay afiliación oficial con Safemilk, CattoSalad, NVIDIA ni los titulares del juego. Aquí se comparten herramientas propias, documentación e informes resumidos. El juego y los mods se consiguen a través de sus respectivas fuentes.

### Primera contribución en cinco minutos

1. **Si juegas**, busca el fallo en Issues. Si ya existe, comenta si puedes repetirlo en tu equipo. Si es nuevo, usa el formulario *Bug report*. Indica versiones, ubicación, pasos y frecuencia.
2. **Si mides el rendimiento**, usa *Performance* para compartir el resumen. Conserva los archivos originales en tu ordenador.
3. **Si haces arte, traduces o programas**, elige una [tarea](ROADMAP.md) o abre una *Proposal*. Acordemos primero el alcance de los cambios grandes.

### Crear un informe

Descarga el código desde **Code → Download ZIP**, extráelo y abre [report.html](report.html) en un navegador de escritorio actual. También sirve para redactar una incidencia sin datos adjuntos. El navegador funciona sin Python.

Para usar [report.py](report.py), instala la [última versión estable de Python 3](https://www.python.org/downloads/). La versión de desarrollo figura en [`.python-version`](.python-version). Solo se usa la biblioteca estándar.

```powershell
py -3 --version
py -3 report.py "D:\Mods\paquete.zip"
py -3 report.py "D:\Pruebas\A.csv" "D:\Pruebas\B.csv"
```

- **ZIP.** Selecciona la descarga del mod que quieras medir. La herramienta lee el índice y muestra hasta siete formatos por tamaño comprimido. Si hay más, suma sus bytes en «Restantes». «Sin clasificar» agrupa las entradas sin extensión reconocida. Los porcentajes excluyen las cabeceras y el índice del ZIP y se redondean a dos decimales. Igual tamaño y CRC32 solo indican una posible coincidencia. Evita borrar archivos basándote en ese dato.
- **Rendimiento.** Selecciona un CSV de [PresentMon](https://github.com/GameTechDev/PresentMon/blob/main/README-ConsoleApplication.md) por pasada. Debe contener al menos 100 intervalos positivos de una sola cadena de presentación, en la columna `MsBetweenPresents`. El límite es de 32 MiB por CSV. Los percentiles P95 y P99 se expresan en milisegundos. La tasa registra llamadas a Present. Los fotogramas mostrados pueden diferir.
- **Privacidad.** El análisis se hace en tu equipo. Revisa lo que escribas antes de compartir el resumen. Omite rutas, nombres de usuario, identificadores y datos personales.

## English

An independent community project for comparing graphics mod performance and reporting reproducible issues in *Bloodlines* (2004). There is no official affiliation with the game or mod developers.

- **Players** can open an issue or confirm a report. Include versions, settings, location and how often the issue occurred. English and Spanish are welcome.
- **Testers** can open the Spanish-language `report.html` locally for an English draft without installing Python. For the CLI, use the [latest stable Python 3](https://www.python.org/downloads/). Run `python3 report.py package.zip` or `python3 report.py A.csv B.csv`. No additional packages are required.
- **Contributors** can improve a guide, translate the interface or add a test. Read [CONTRIBUTING.md](CONTRIBUTING.md) and pick a [starter task](ROADMAP.md).

The ZIP report reads metadata only. It lists the seven largest formats by compressed bytes and combines any remaining formats in one row. The `other` category covers files without a recognized extension. Percentages exclude ZIP overhead and are rounded to two decimal places. Size and CRC32 matches require further review.

For performance, use a single PresentMon stream per CSV with at least 100 valid `MsBetweenPresents` intervals. P95 and P99 use nearest rank. The rate measures application presents. Keep raw files private and share only reviewed summaries.

## Links / Enlaces

- [Safemilk · RTX Remaster releases](https://www.moddb.com/mods/vampire-the-masquerade-bloodlines-rtx-remaster/downloads)
- [CattoSalad · VTMB RTX Remix knowledge base](https://github.com/CattoSalad/VTMB-RTX-Remix)
- [NVIDIA · RTX Remix](https://github.com/NVIDIAGameWorks/rtx-remix)

## License / Licencia

[MIT](LICENSE) covers this project's original tools and documentation only. Game assets, third-party mods, trademarks and external projects remain outside its scope.
