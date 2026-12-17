# Contributing to VTMB Community Remaster

Start with [the roadmap](ROADMAP.md) and choose one change a player can see, hear or test. We use English for project documentation, code comments, interfaces, issues and pull requests. Please follow the [community guidelines](CODE_OF_CONDUCT.md).

## Playtest

1. Try the [Ocean House route](https://github.com/Bruno-Wellick/vtmb-community-tools/pull/2). You can help without installing anything new. Follow the directions without coaching and note where you lose your bearings.
2. Share the landmark, elapsed time, game version, active patch and unexpected events in [issue #1](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/1). A failed attempt can reveal a problem with the guide.
3. For a visual change, compare the same save and camera angle before, after and once restored. For frame times, follow the [measurement guide](docs/testing.md).

## Develop a module or fix

1. Search [existing issues](https://github.com/Bruno-Wellick/vtmb-community-tools/issues) and pull requests. Explain the scope before starting large changes. Use the Proposal form for new ideas.
2. Fork the repository if needed. Create a branch from current `main` and keep the change focused. Preserve other contributors' work.
3. Place original, shareable changes in `modules/`. Describe the player-facing effect, required versions, how to enable it, what it changes, how to restore the previous state and how to reproduce any bug it fixes.
4. Keep experiments isolated from the original installation. Use a disposable test copy for any installation check. Never overwrite another mod or assume a save is safe to modify.
5. Run both checks below. Test the affected workflow manually when possible. Mark every untested game version or dependency explicitly.
6. Open a pull request against `main`. Link the issue, disclose AI assistance, describe your own verification and leave the merge to a maintainer.

## Local checks

Use Python 3.10+ and Node.js 20+ on your PATH. Both checks run offline with synthetic data and require no extra packages.

```sh
python3 -m unittest discover -s tests -v
node --test tests/browser.test.cjs
```

On Windows use `python` in place of `python3` if needed. For the report UI, also open [report.html](report.html) locally and check the draft, error messages, reset and download. For documentation, check links and examples.

## What stays local

Keep game files, reconstructed game code, third-party mods and their assets, personal paths, saves, raw logs, captures, configuration files and credentials out of commits, CI and issue attachments. The ignored `local/` directory is available for private test inputs. Share a reviewed summary only.

Submit original work you can share under the [project license](LICENSE). Link to outside dependencies and give credit. Use private reporting for suspected security issues when available.
