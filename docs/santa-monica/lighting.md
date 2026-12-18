# Ocean House staircase lighting

**Experimental work for [issue #3](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/3).** Two small warm lights above the second steps aim to make the lower edges easier to distinguish. The lobby should stay dark. The change preserves the original mesh draws and leaves exposure, bloom, map scripts, dialogue and saves alone. [Reduced Bloom](../../modules/README.md) is a separate global experiment.

The [Remix builder](../../modules/ocean_house/remix.py) needs two verified mesh anchors from your own test project. This repository ships no captured identifiers, assets or ready-to-install package. The offline demo below works without a game. Player acceptance is still pending.

## Rebuild on a disposable copy

The private trial used the original Steam build 242386, Proton Experimental, RTX Remix x86 Runtime 1.6.1 and OpenUSD 26.11. It used the Runtime capture and mod interfaces directly. Other game builds, patches, existing mod stacks, Toolkit projects and native Windows remain unverified. Keep all local inputs, paths, captures and generated files private.

1. **Capture with replacements disabled.** In an otherwise empty test project, record the interior facing both stairs, a view to each side, a fresh center load and an independent street control. Match the same event state. Keep camera height and optics fixed. Inspect the first four tread surfaces on each side. Reject occluded, incomplete or ambiguous matches.
2. **Verify scope.** Resolve the drawn instances back to their mesh definitions. Each staircase needs its own nonzero 16-digit geometry hash. Confirm exactly one placement per interior view, unchanged vertices, indices and transform, and no use in the outside control. Repeat after walking forward and stepping to either side. Moving only the renderer camera can leave the game's submitted geometry unchanged. Check for hidden instances, animation, other levels and conflicting mesh replacements. A hash can match every draw of that mesh, even in another room. An instance suffix cannot restrict the match.
3. **Place the lights.** In the Z-up capture, start 26 scene units above the center sample of each second tread. Check clear paths to the first three steps. Convert each point to object space with the inverse of the corresponding draw's composed world transform. Transform back and verify the original point. Account for the capture's handedness once.
4. **Build in memory.** Run the following in a trusted local Python 3.10+ inspection script after the checks above. Supply lower-case geometry hashes and three finite floats per local center. The builder checks syntax, bounds, distinct hashes and Runtime version. The caller must establish provenance and uniqueness. Never use identifiers from tests.

```python
from modules.ocean_house.remix import StairAnchor
from tools.ocean_house.transient import StairPreview

trial = StairPreview(
    StairAnchor(left_hash, tuple(left_local_center)),
    StairAnchor(right_hash, tuple(right_local_center)),
    runtime="1.6.1",
)
layer = trial.preview()
```

5. **Preview and enable.** Review the ASCII USDA bytes locally. Each mesh should retain its original draw and have one sphere light of radius 3 and intensity 8. The [Linux helper](../../tools/ocean_house/transient.py) provides a sealed, verified memory file inside `with trial.activate(enabled=True) as fd:`. Its default is off and yields `None`. Only a separate, trusted launcher can use the descriptor. In a fresh temporary game tree, pass it to Bubblewrap with `pass_fds=(fd,)` and `--ro-bind-data FD /game/rtx-remix/mods/private-landing/mod.usda`, substituting the descriptor number for `FD`. Use a new empty mod directory. Never cover an existing file or follow a link. Enable replacement assets and meshes in all three runs. Start a separate process per run and vary only the layer.
6. **Disable and verify.** Wait for the isolated process to exit and discard its mount before leaving the context. The helper closes its descriptor on success and on exceptions. A running child can retain a copy. Start again without the mount, with the same settings. Compare both flights and the street. No save edit is needed.

See NVIDIA's [versioned lighting guide](https://docs.omniverse.nvidia.com/kit/docs/rtx_remix/1.6.1-0/docs/howto/learning-lighting.html), [asset hashes](https://docs.omniverse.nvidia.com/kit/docs/rtx_remix/1.6.1-0/docs/howto/learning-assets.html), [USD loader](https://github.com/NVIDIAGameWorks/dxvk-remix/blob/0a6cd5b1ee814ec390c358e0c9c32ece8895ddc0/src/dxvk/rtx_render/rtx_mod_usd.cpp#L1285-L1406) and [mesh-relative placement](https://github.com/NVIDIAGameWorks/dxvk-remix/blob/0a6cd5b1ee814ec390c358e0c9c32ece8895ddc0/src/dxvk/rtx_render/rtx_scene_manager.cpp#L1040-L1073).

## What the real renderer showed

In a disposable Linux session, each interior view showed the same four sampled steps on each side. The two mesh anchors were absent from one street capture. The trial used a fixed starting position, two virtual camera offsets and new processes for off, on and restored off. The legacy GUI workaround, disabled 3D sky, DX level 70 request and global vertex-color diagnostic stayed fixed. These settings differ from stock rendering.

### Initial measurements include the interface

The table gives the mean absolute difference between adjacent rows of 8-bit luma in two rectangular bands around the lower stairs. Each cell lists off / on / restored off. These 1280 × 701 frames include the interface. Remix can draw a [centered welcome panel](https://github.com/NVIDIAGameWorks/dxvk-remix/blob/0a6cd5b1ee814ec390c358e0c9c32ece8895ddc0/src/dxvk/imgui/dxvk_imgui_first_use_guide.cpp#L97-L120) over the sample bands. Text and panel edges can dominate the result. Use these numbers only to compare the complete output.

| Renderer view | Left band | Right band | Mean luma elsewhere |
| --- | --- | --- | --- |
| Center | 5.13 / 6.04 / 5.13 | 1.28 / 2.33 / 1.28 | 40.16 / 41.82 / 40.16 |
| Left | 9.17 / 9.30 / 9.17 | 1.00 / 2.81 / 1.00 | 40.37 / 42.02 / 40.38 |
| Right | 2.08 / 3.83 / 2.08 | 2.29 / 2.45 / 2.29 | 40.01 / 41.63 / 40.00 |

The measured gradients returned to baseline to two decimal places. The street varied between launches, including with the layer removed. A second street series with an empty layer, the lights and an empty layer showed identical gradients to two decimal places. This covers one view in one other location.

### After walking

Three new map starts moved the character forward, left and right with the renderer camera unlocked. Both anchors remained unique and unchanged at all three stops. Rays from the proposed lights to the first three steps on each side stayed clear in the submitted geometry. The camera rays reached 23 of the 24 sampled tread points. One point on the right did not match after walking forward. A light can disappear when its mesh leaves the submitted scene. These snapshots cannot rule out a brief dropout between stops.

Four additional geometry checks tested turns and a diagonal approach. After turning left, only the left flight remained in view and only its anchor was submitted. Turning right reversed that result. Both anchors were present on the diagonal approach and absent when facing back toward the entrance. Every sampled flight still in view retained its anchor. Check indirect light on nearby walls during a slow turn, since off-screen light loss may still be visible there.

For scene measurements use the tone-mapped image before the [interface is composited](https://github.com/NVIDIAGameWorks/dxvk-remix/blob/0a6cd5b1ee814ec390c358e0c9c32ece8895ddc0/src/dxvk/rtx_render/rtx_context.cpp#L880-L894). Repeat each pose in a fresh process with the layer off, on and removed. Check alignment of textured areas above both flights across all three frames. Reject shifted or ambiguous comparisons. Keep the two image sources separate. No campaign save was loaded.

The nine new runs used frame 720 at 800 × 600, with a requested 20 FPS cap. The scene reader mapped linear channels to 8-bit sRGB. It counted a pixel as warm when red was at least 35, at least 10 above green and at least 15 above blue. These percentages describe color within two projected stair rectangles. They cannot establish how easy each edge is to see. Each cell gives off / on / removed.

| Stop | Left warm pixels (%) | Right warm pixels (%) | Mean luma elsewhere |
| --- | --- | --- | --- |
| Step left | 0 / 8.55 / 0 | 0 / 12.65 / 0 | 31.21 / 33.45 / 31.20 |
| Walk forward | 0 / 16.05 / 0 | 0 / 16.11 / 0 | 17.82 / 21.25 / 18.20 |
| Step right | 0 / 12.97 / 0 | 0 / 8.12 / 0 | 34.09 / 36.16 / 34.09 |

Both bands warmed at every stop. The smaller warm region was on the left after stepping left and on the right after stepping right. An earlier leftward test that included the interface showed zero warm pixels on the left throughout. Check for an overlay before treating a dark band as a missing light. The rest of the scene brightened with the layer. The two forward baselines also differed in brightness, so removal did not reproduce every pixel.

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

## Player checks pending

Use **off → on → off again**. For each pass, reload the same test save after the entrance sequence, regain control and wait 10 seconds. Keep the same field of view and camera height. Follow the [draft route](https://github.com/Bruno-Wellick/vtmb-community-tools/pull/2). Its [two-player validation](https://github.com/Bruno-Wellick/vtmb-community-tools/issues/1) is separate.

| View | What to compare in all three states |
| --- | --- |
| P1 · Back to the center of the entrance door, facing the bottom step | Can you distinguish the lower edges without washing out the lobby? |
| P2 · Walk forward for one second, turn 90° left | Check the dark wall for lost shadow detail or stray light. |
| P3 · Turn 180° right in place | Check for flicker during the sweep and changes on the right wall. |
| Santa Monica street · Same fixed landmark and angle | Check for any lighting change outside the hotel. |

Record defects as occurrences per attempt. Outside the timed runs, check scares, triggers, dialogue, quest progression and loading a disposable save before and after removal. Verify the original lighting returns and unrelated files stay intact.

For [performance](../testing.md), vary only the layer. Record three uninterrupted 60-second PresentMon runs each with it off and on. Report duration, presents/s and P95/P99 in ms per run. Keep samples separate. Repeat runs interrupted by loads or cutscenes. Share only a reviewed summary.
