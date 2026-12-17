# Ocean House staircase lighting

**Offline prototype for [issue #3](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/3).** The goal is to make the lower stair edges easier to distinguish while the lobby stays dark. No game, patch, mod or RTX Remix build has been verified. There is no game installation step yet.

## Try the synthetic layer

Use Python 3.10+ from the repository root. The demo needs only the standard library. It creates a fictional lobby and a street light in the ignored `local/sm/synthetic/demo/` directory. Keep the checkout separate from the game.

```sh
python -m tools.ocean_house init
python -m tools.ocean_house preview
python -m tools.ocean_house apply
python -m tools.ocean_house status
python -m tools.ocean_house rollback
python -m tools.ocean_house status
```

- **Preview** the proposed change without writing it. The [builder](../../modules/ocean_house/__init__.py) raises one synthetic stair light from 4 to 5 arbitrary units. The lobby fill and street light stay unchanged. These values have no calibrated in-game meaning.
- **Enable** with `apply`. It writes a separate `ocean-house.synthetic.json` beside `scene.json`. Only this demo reads the overlay. It cannot be loaded as a Remix layer.
- **Disable** with `rollback`. It checks the source and overlay before removing the overlay. Confirm the restored state with `status`. Use `preview` and `apply` again to rebuild from the unchanged source.

Initialization requires a fresh project. To repeat with a new name, append `--project trial2` to **every** command. Run one command at a time. The tool refuses overwrites, links and even whitespace changes to either generated file. If verification fails, preserve the files for inspection and use a new project. Never copy demo files into a game or mod.

## What unlocks a real layer?

Provide a disposable, self-contained Remix project in `local/sm/in/` or explicitly designate a test copy. Keep all assets and captures local. Record exact game, patch, mod, Runtime and Toolkit versions and enable authorized Toolkit access to that project.

1. Match the installed tools to their documentation. NVIDIA's 1.6.1-0 guides describe [project layers](https://docs.omniverse.nvidia.com/kit/docs/rtx_remix/1.6.1-0/docs/gettingstarted/learning-toolkitsetup.html), [lighting](https://docs.omniverse.nvidia.com/kit/docs/rtx_remix/1.6.1-0/docs/howto/learning-lighting.html) and [asset hashes](https://docs.omniverse.nvidia.com/kit/docs/rtx_remix/1.6.1-0/docs/howto/learning-assets.html).
2. Locate a stable, unique target across the lobby views and repeated loads. Record the prim, hash, transform and original value locally. Check the asset inventory and a second location for reuse. Stop if the target is ambiguous, shared or already overridden by another mod.
3. Build an independent mod sublayer for that target only. Verify the supported way to toggle and remove it on the disposable copy before testing. Preserve the capture, existing mods, scripts and saves. Keep exposure and global bloom fixed throughout. [Reduced Bloom](../../modules/README.md) is a separate global experiment.

## In-game checks pending

Use **off → on → off again**. For each pass, reload the same test save after the entrance sequence, regain control and wait 10 seconds. Keep the same field of view and camera height. Follow the [draft route](https://github.com/Bruno-Wellick/vtmb-community-tools/pull/2). Its [two-player validation](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/1) is separate.

| View | What to compare in all three states |
| --- | --- |
| P1 · Back to the center of the entrance door, facing the bottom step | Can you distinguish the lower edges without washing out the lobby? |
| P2 · Walk forward for one second, turn 90° left | Check the dark wall for lost shadow detail or stray light. |
| P3 · Turn 180° right in place | Check for flicker during the sweep and changes on the right wall. |
| Santa Monica street · Same fixed landmark and angle | Check for any lighting change outside the hotel. |

Record defects as occurrences per attempt. Outside the timed runs, check scares, triggers, dialogue, quest progression and loading a disposable save before and after removal. Verify the original lighting returns and unrelated files stay intact.

For [performance](../testing.md), vary only the layer. Record three uninterrupted 60-second PresentMon runs each with it off and on. Report duration, presents/s and P95/P99 in ms per run. Keep samples separate. Repeat runs interrupted by loads or cutscenes. Share only a reviewed summary.
