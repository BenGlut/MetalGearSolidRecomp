# Metal Gear Solid (USA (NTSC)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 705,614,112 bytes, MD5 f1ff786c5ff2fc4c0701a1fee068ea95, SHA-1 848fcd22794526bfd093030c6d6ae6b632d87e4b, CRC-32 51f233cd.
- Serial SLUS-00594, volume . Program slus_005.94: load 0x80010000, entry 0x8009B9A8, size 0x9E800.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x800AE800, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4475. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh mgs-gen tools/run/generate.sh
tools/heavy_lock.sh mgs-build tools/run/build.sh
tools/heavy_lock.sh mgs-first tools/run/run.sh build-release tools/run/first_run.py
```
