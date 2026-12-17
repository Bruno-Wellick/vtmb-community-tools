# Contributing / Colaborar

English and Spanish are welcome. Puedes contribuir en español o en inglés.

## Sin programar

- Busca una incidencia previa y añade datos nuevos. Para un error visual, indica el mapa, el punto de partida y cuántas veces lo has visto. Una prueba que no reproduce el fallo también ayuda.
- Para un informe de rendimiento, fija la versión, partida, recorrido, resolución y modo de energía. Espera a que termine la carga y mide el mismo tramo durante 60 segundos. Repite tres veces cuando puedas. Anota cualquier cambio en DLSS, HDR o generación de fotogramas. Cambia una sola variable al comparar.
- Para arte y diseño, sugiere un problema de iluminación, legibilidad o coherencia visual con una forma de comprobarlo. Si quieres aportar modelos o texturas a otro proyecto, consulta primero a sus responsables. Aquí no se alojan recursos del juego ni de otros mods.

## Code and docs / Código y guías

1. Find or open an issue. Comment with your intended scope so others can coordinate. Busca una tarea y explica qué parte harás.
2. Fork the repo, create a branch, and make one focused change. Trabaja en tu copia y en una rama propia.
3. For code changes, run the checks below. Use synthetic data. Para cambios de código, prueba con datos ficticios.
4. Open a pull request against `main`. Link the issue, share your tests, and disclose any AI assistance. Incluye lo que probaste y lo que queda pendiente.
5. A maintainer reviews the result, asks for changes or merges. La persona responsable revisa y decide qué se incorpora.

### Local checks / Pruebas

Use the [latest stable CPython 3](https://www.python.org/downloads/) and Node.js 20+ on your PATH. Keep [`.python-version`](.python-version) current when upgrading. GitHub Actions checks for the latest stable Python 3 on each run. Both test suites use that interpreter to generate synthetic ZIPs.

Usa la última versión estable de Python 3 y Node.js 20 o posterior. Si utilizas un entorno virtual, actívalo antes de ejecutar ambas pruebas. En Windows puedes sustituir `python3` por `python`. No hace falta instalar paquetes.

```sh
python3 --version
python3 -m unittest discover -s tests -v
node --test tests/browser.test.cjs
```

The JavaScript checks cover calculations and basic draft generation. Review the interface manually after visual changes. If you only edit documentation, check links and examples.

## Boundaries / Límites

- Submit original work you can share under the [project license](LICENSE). Keep game files, mod archives, third-party assets, saved games, full reports containing private data, and raw captures out of Git and issue attachments.
- Comparte solo material propio o autorizado. Revisa el contenido incluso si usas IA. Usa las pruebas como respaldo de tus conclusiones. No atribuyas a los desarrolladores decisiones que no hayan confirmado.
- Report suspected security problems privately to the maintainers if private reporting is enabled. Never publish secrets, crash dumps or personal information.

See [community guidelines](CODE_OF_CONDUCT.md).
