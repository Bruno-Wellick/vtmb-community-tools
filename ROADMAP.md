# From Ocean House to Santa Monica

The first milestone is a visible change a player can turn on, compare in the same save and remove. Each module should work independently and identify exactly which game, patch and runtime combinations have been tested.

## 1. Ocean House Hotel · In progress

- [x] Provide a [Reduced Bloom experiment](modules/README.md) and an offline helper that previews a single setting change. The setting applies globally while enabled.
- [ ] Have two players follow the [draft route](https://github.com/Bruno-Wellick/vtmb-community-tools/pull/2) without coaching. Record confusing steps in [issue #1](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/1).
- [ ] Compare the baseline, the reduced setting and the restored baseline. Record the runtime version, staircase visibility, shadow detail and any visual defects. Keep the original value if the change is worse.
- [ ] Build an optional [hotel-specific lighting adjustment](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/3) on an original, separate layer. Check that the adjustment disappears outside the target scene and can be removed without touching a save. Test this separately from the global experiment.
- [ ] Publish a compatibility table, installation steps, known limitations and removal instructions once verified in game.

## 2. Explore the neighborhood · Planned

| Location | Proposed change | How we will check it |
| --- | --- | --- |
| Santa Monica streets | Improve legibility around neon and shop windows. | Compare fixed viewpoints at street level. Check for flicker and lost detail in the shadows. |
| Player apartment | Improve contrast around items and interactive objects. | Confirm each item is still identifiable and usable after loading a save. |
| The Asylum | Balance club lighting and frame pacing. | Repeat the same walk with the same crowd conditions. Record visible issues and frame times. |
| Hospital | Make suspicion and recovery easier to understand. | Test quiet movement, noise, broken sight lines and dialogue access. |
| Warehouse | Improve how guards search after losing sight of the player. | Compare alert, search and return-to-patrol behavior. Verify both stealth and combat routes. |
| Beach and pier | Investigate unstable reflections and distant lights. | Repeat the same camera movement and check nearby transitions. |

## 3. Santa Monica release candidate · Planned

A candidate needs a complete pass through the affected quests, dialogue, saves, area transitions and removal steps. Verify each module alone and the combinations we intend to support. Publish results with version numbers and mark any combination we have not tested.

For a bug fix, first show how to reproduce the bug. Record the outcome with the fix enabled, then disable it and repeat. Keep unrelated fixes in separate pull requests.

## Supporting tools

The [offline reports](docs/testing.md) help us check each change. Open tasks include testing one graphics setting across three runs per configuration, reproducing a visual defect on two setups and finishing the ZIP summary for remaining formats. Check existing branches and pull requests before starting any of these.

[Propose a change](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/new?template=03-idea.yml) · [Contribution guide](CONTRIBUTING.md)
