# VTMB Community Remaster

We are building **optional, reversible mods for the original 2004 *Vampire: The Masquerade – Bloodlines***. You play your own copy, choose which improvements to enable, and keep the story, dialogue, characters and quest choices that make Bloodlines distinctive.

**Our first test is in Santa Monica’s Ocean House Hotel.** Can we make the staircase easier to see around bright lights while keeping the lobby dark? We are testing a global bloom adjustment and a separate pair of lights attached to the stair meshes.

Our longer-term goals include better lighting and materials, more believable NPC reactions, improved stealth and combat, a clearer interface and fixes for bugs that interrupt quests.

[Try Reduced Bloom](modules/README.md) · [Build the hotel lighting mod](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/3) · [Roadmap](ROADMAP.md) · [Contribute](CONTRIBUTING.md)

## What can I play today?

The project is in early development. There is no complete remaster or all-in-one installer yet. The repository name, `vtmb-community-tools`, dates from the project's original reporting tools.

| Component | What it does | Status |
| --- | --- | --- |
| [Reduced Bloom](modules/README.md) | Halves the bloom intensity on a compatible RTX Remix setup. The setting affects every area while active. | Experimental. In-game verification pending |
| [Ocean House lighting](docs/santa-monica/lighting.md) | Rehearse removal offline or build two local stair lights from verified private mesh anchors. | Experimental · player checks pending |
| [Ocean House route](https://github.com/Bruno-Wellick/vtmb-community-tools/pull/2) | Gives two players the same 60-second route for comparing a change. | Draft awaiting player feedback |
| [Offline report](docs/testing.md) | Summarizes frame times and ZIP metadata, or drafts a bug report. | Available now |
| [Gameplay and fixes](ROADMAP.md) | Plans for NPC perception, combat, stability and compatibility. | Planned |

## Try a change in Santa Monica

If you already use a compatible RTX Remix setup, follow the [Reduced Bloom guide](modules/README.md). It shows how to compare two settings in the same save and restore the original value. The optional Python helper writes a separate copy of your configuration. It never installs anything.

If you play without RTX Remix, you can still [test the route](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/1) or [report a reproducible bug](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/new?template=01-bug.yml). Tell us where you stood, what you expected and how often the problem happened.

## Build with us

- **Players** can follow the written route and flag confusing landmarks or unexpected events.
- **Artists** can identify a lighting or material problem that a small, original change could address.
- **Developers** can pick a [milestone](ROADMAP.md), build one reversible change and document how to switch it off. Start with the [contribution guide](CONTRIBUTING.md).

## Ownership and credits

This independent fan project requires a legally obtained copy of Bloodlines for play. We distribute our own work. Obtain the game, patches and any third-party mods separately from their respective providers.

Useful external projects include [Safemilk's RTX Remaster](https://www.moddb.com/mods/vampire-the-masquerade-bloodlines-rtx-remaster/downloads), [CattoSalad's VTMB RTX Remix knowledge base](https://github.com/CattoSalad/VTMB-RTX-Remix) and [NVIDIA RTX Remix](https://github.com/NVIDIAGameWorks/rtx-remix). We have no official affiliation with these projects or the game's rights holders.

The [MIT license](LICENSE) covers original contributions to this repository. Game files, external mods, trademarks and third-party assets remain with their respective owners.
