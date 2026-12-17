# Reduced Bloom · Santa Monica visual experiment

Can we see more of the staircase around bright lights without losing the glow that gives Ocean House its atmosphere?

This optional experiment halves one setting in an existing RTX Remix setup. The effect is **global** while active. Ocean House is the test location. The preset leaves textures, exposure settings and quest scripts untouched. The separate [Ocean House lighting prototype](../docs/santa-monica/lighting.md) runs only on a synthetic scene and keeps bloom fixed.

The helper has automated tests using synthetic configurations. The visual result and compatibility with specific Bloodlines setups still need in-game testing.

## Try it in the game

You need your own PC copy of Bloodlines and a working, compatible RTX Remix setup with bloom enabled. Skip this experiment if you play without Remix. No Python installation is needed for the manual comparison.

1. With the game closed, keep a backup of your current `rtx.conf` outside the game folder, if the file exists. Use a test installation. Load a save in the Ocean House lobby and wait until the scene settles.
2. **A · Baseline.** Press **Alt + X** and open **Developer Settings → Rendering → Post-Processing → Bloom**. Write down the exact Bloom Intensity. If bloom is off, the intensity is zero or your runtime lacks this control, stop here.
3. **B · Reduced Bloom.** Set only Bloom Intensity to half its previous value. For example, try `0.03` if you started at `0.06`. Leave exposure, fog, bloom sigma and other settings alone. Close the menu without saving new defaults.
4. Look at the bottom step, then the left and right walls. Can you distinguish nearby edges more clearly? Do lamps still look luminous? Check for flicker as you turn. Use the [proposed 60-second route](https://github.com/Bruno-Wellick/vtmb-community-tools/pull/2) for a longer comparison.
5. **Restore A.** Return the slider to the exact original value and check the same views again. If you saved the changed defaults, save the original value again and verify it after restarting. If needed, restore the backed-up configuration while the game is closed.

If the effect is absent or worse, report that too. Include the two values and your runtime version in a [reviewed summary](../docs/testing.md). Avoid publishing your configuration or raw captures.

## Optional offline helper

Create a folder named `local` in the repository root and put a **copy** of your own `rtx.conf` inside it. Git ignores this folder. Python 3.10+ is sufficient. Preview the proposal first.

```powershell
python modules/reduced_bloom.py local/rtx.conf
```

To create a separate candidate for inspection, choose an unused output name.

```powershell
python modules/reduced_bloom.py local/rtx.conf --output local/reduced.conf
```

[The helper](reduced_bloom.py) changes only the numeric value of `rtx.bloom.intensity`. It refuses to overwrite a file. The candidate is a full copy that may contain private settings. Keep it local. It has no effect on a running game. Use the previewed value in the menu above to test it.

Supported input is a flat UTF-8 file up to 1 MiB with LF or CRLF line endings, optional BOM and `#` comments. Use one explicit positive decimal intensity with a leading digit, no exponent and at most 32 characters. If present, `rtx.bloom.enable` must be true. If absent, check the in-game setting. For sections, duplicate keys or omitted defaults, use the manual comparison.

See NVIDIA's [post-processing controls](https://docs.omniverse.nvidia.com/kit/docs/rtx_remix/latest/docs/runtimeinterface/renderingtab/remix-runtimeinterface-rendering-postprocessing.html) and [runtime settings guide](https://docs.omniverse.nvidia.com/kit/docs/rtx_remix/latest/docs/runtimeinterface/remix-runtimeinterface-overview.html).
