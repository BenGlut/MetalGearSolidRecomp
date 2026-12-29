# Metal Gear Solid (USA (NTSC)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 705,614,112 bytes, MD5 f1ff786c5ff2fc4c0701a1fee068ea95, SHA-1 848fcd22794526bfd093030c6d6ae6b632d87e4b, CRC-32 51f233cd.
- Serial SLUS-00594, volume . Program slus_005.94: load 0x80010000, entry 0x8009B9A8, size 0x9E800.

## Code

- One overlay slot, `0x800C5968` (above the program, which ends at `0x800AE800`, so no `overlay_region_floor`). Each stage of
  `MGS/STAGE.DIR` (96 stages) has one code file there (cache mode `s`, extension `b`): 94 files, 90 distinct, 8.1 MB up to the
  end of their code. It begins with a table of {actor id, function}: 1,531 entry points. The base was found from the calls (all
  94 agree) and the program names it at `0x8008F024`. No other file of the disc holds code. Compiled ahead:
  `tools/study/make_overlay_recipe.py` writes `aot/overlays.json` (90 images, 334,751 static variants published).
- `STAGE.DIR`: a table of {name[8], sector}; each stage has a header sector of {u16 id, u8 cache mode, u8 extension, u32 size},
  then the files, each padded to a sector; the cache files (`c`) share one block.

## The other discs (American and French)

- **American disc 2 (SLUS-00776) has the same program as disc 1, byte for byte** (`SLUS_005.94` = `SLUS_007.76`): one build
  serves both. Its `STAGE.DIR` differs (4 KB shorter): compare its code files with disc 1's and add the new ones to the recipe.
- Rev 1: disc 1 and disc 2 share one program too, another one than the first pressing (entry `0x8009B9B0`): a second build.
- France: program 364 KB (+ `MGS/MGS1.EXE` on disc 1), entry `0x80066A98`: another layout, after 0.1.0. Check copy protection
  in memory first.

## Disc facts that decide the port

- **Films:** `MGS/ZMOVIE.STR` (47 MB, MDEC). Most cutscenes are drawn by the game from `MGS/DEMO.DAT` (258 MB, streamed).
- **Sound:** Codec and cutscene voices in `MGS/VOX.DAT`, Codec script `RADIO.DAT`, faces `FACE.DAT`; music and effects are files of
  each stage (`s`: `w`, `m`, `e`). No CD audio track.
- **Saves:** memory card, `BASLUS-00594`.
- **Port 2:** one fight of the game asks the player to move the pad to port 2 (from knowledge of the game, not yet read in the code):
  with `players = 1` check that the launcher still allows it. The game also looks at the memory card for saves of other games.
- **Copy protection:** none found on the American discs.
- **Pads:** digital and analog (DualShock) to be read; `game.toml` says digital for now.

## Seen running (2026-12-28, SKYNET, build of 24e07a6 + the recipe fix, hidden window)

- Boot, logos, film, title menu (VR Training / New Game / Load Game), difficulty, opening, first Codec call (Campbell), the dock:
  walking, crawling, guards with radar, Game Over and Continue, Codec opened with SELECT and tuned (PTT = up).
- First run: 60.1 VBlanks a second, 0 unknown dispatches. The dock draws 29.9 pictures a second (the game's own rate), no hitch in 5 s.
  Sound measured on the way there: SPU peak 30662, 11 underruns, after fast-forward: not a proof.

**Save and load** (same day, same build): at the heliport Mei Ling (Codec 140.96) saves on card 1 ("Heliport, disc 1",
file `BASLUS-00594G000...`); game closed, started again, "Load game", mission log declined: Snake walks at the heliport.
After the load: 29.9 pictures a second, 0 hitches, 0 unknown dispatches, sound output peak 21274, 0 underruns (a few minutes, hidden
window: not a 30-minute proof). The heliport was reached by the shortcut below; the dock's elevator was played the next day
("The dock to the heliport"). Music has not been checked apart from the other sound.
Not yet tried: the card after a change of disc, the player's port 2.

## The route by script (2026-12-28, engine 042dc5e4, SKYNET, hidden window)

`tools/run/route.py dock|save|load`, checked in memory, pictures and `figures.txt` in `logs/route`. All three passed:

| Part | What the game showed | Figures |
|---|---|---|
| `dock` | New game, opening, Snake walks on the dock, Codec opens | 29.9 pictures a second, 0 hitches, 0 underruns in 10 s, SPU peak 30662 |
| `save` | Heliport (by the memory shortcut), Mei Ling saves on card 1 | card holds `BASLUS-00594G` and `s01a` |
| `load` | New process, "Load game", Snake walks at the heliport | 29.9 pictures a second, 0 hitches, 0 underruns in 10 s, SPU peak 19214 |

Every part: 0 unknown dispatches; 12 instructions in the interpreter in `save` and `load`, about 0.87 million in `dock`
(its new game and opening). Not covered by this route: the dock's elevator and end (see "The dock to the heliport"), music
apart from the other sound, a 30-minute run.

`CARDS=<folder>` gives `save` and `load` a fresh card: the script's menu presses count on an empty one. A title with a save
on the card has "Load game" already selected. After a load: CIRCLE on "Complete", then "Read mission log?" (right, CIRCLE = No).

## Release tests

- `tools/run/kit.sh <kit.zip> <new folder>`: the set-up as a new player does it, by clicks in the launcher.
- `tools/run/route.py dock|save|load` on the kit's `build-release`, with `IR=4x` for the pictures of the README.
- `tools/run/sound_soak.sh <built folder> 20`: twenty minutes on the dock (`soak.py`) on the real sound device at volume 0,
  to count sound gaps. Alone on the machine if the figure is to be 0.
- `SCRIPT=tools/run/loadgap.py tools/run/sound_soak.sh <built folder> 1`: a new game at normal speed, gaps and speed through the
  opening (the long run fast-forwards it). `tools/run/gp0.py` reads what a picture's drawing commands sample.
- `tools/run/media.py`: the film, the README's moving picture and a still, from a take.
- `tools/run/film.py <folder>` on the `quick` build (`tools/run/build.sh quick`), which keeps the sound it made; the walk is
  `tools/run/film_plan.txt`.

Measured before that fix (28 December 2026, Mac mini M6, the kit's own build, engine `042dc5e4`):

- Set-up from the zip to the game's window: 272 s; folder 2.8 GB.
- Dock, save at the heliport, load after a restart: pass; dock 29.9 new pictures a second; 0 unknown code, 12 interpreted in the save and the load.
- 30 minutes: passed, 1805 s of sound, 22 gaps in minutes 5, 17, 19 and 30, each at a moment when other games on the machine
  were late too (`shared/stalls.py`). An earlier run of 26 minutes had 0 gaps. Flooded part: 19.9 pictures a second at full
  speed.
- Film take: 906 pictures, 30.3 s of sound, both plays end on the same picture; mean -24 dB, peak -8 dB.
- Not done in that round: the end of the dock (played on the 29th, below), Windows and Linux kits.

## The opening below the console's speed (found and fixed, 29 December 2026)

A new game's opening ran at 38 to 48 VBlanks a second instead of 60 on a Mac mini M4, with 19 to 23 sound gaps each time, at
native resolution too. Its water ripple redraws the picture from itself, 226 textured rectangles a picture. The engine's GL
renderer refreshed its copy of video memory whenever a draw's texture page met anything drawn since, so 226 times a picture,
and on Apple's GL each copy submits a command buffer. The engine now tests the texels the draw can read
(psxrecomp `1fd342a8`): 60.4 VBlanks a second and 0 gaps, and the pictures look the same. The long run fast-forwards the
opening, which is why it did not show this.

Measured with the kit of commit `e466f18` (engine `1fd342a8`), Mac mini M4 (BB8), nothing else running:

- Set-up from the zip to the game's window: 351 s.
- 20 minutes: 1200 s, 0 sound gaps, 60.0 VBlanks a second, 20 to 30 new pictures a second, 0 unknown code.
- Title menu: the music is heard (437,214 of 444,073 samples audible, peak 16,343).
- The opening at normal speed: 0 gaps, 60.4 VBlanks a second.

The same kit on Mac mini M6 (SKYNET): set-up 325 s, folder 2.8 GB; `route.py dock|save|load` at 4x all pass, 29.9 pictures a
second, 0 hitches, 0 gaps in the 10 s windows, 0 unknown code (interpreter: 745,036 instructions in `dock`, 12 in the others).

## The dock to the heliport (29 December 2026, SKYNET, the kit's build of e466f18)

`tools/run/dock_proof.py` played it in one run from New Game (Easy), with the pad alone: memory read, never written, no
savestate. The game is stepped frame by frame, so the run plays the same every time; `tools/run/dock_inputs.txt` holds
every button pressed (frames, then buttons).

| Frame | Stage in memory | What happens |
|---|---|---|
| 13503 | `s00a` | Snake is given to the pad |
| 14021 | `s00a` | Under the structure to the north, out on the dock |
| 18303 | `s00a` | The elevator has come down; Snake leaves his hiding place |
| 18947 | `s00a` | In the elevator, seen by nobody |
| 19853 | `d00a` | The ride up |
| 22861 | `d01a` | The scene above |
| 30679 | `s01a` | The heliport, with its Codec briefing |

Life 256 all along, no alert, 0 unknown dispatches.

What decided it: the elevator comes down on its own about 2500 frames after control, Snake hidden or not. A guard stands at
its door at that moment, so waiting in front of it ends in an alert. A guard who has raised the alert follows Snake into the
elevator and shoots him there. The crossing has to start when both patrols look away, and nobody must see it.

## HD textures (0.2.0, 29 December 2026)

- **Where the pictures are:** PCX files (magic 0x3039 at header byte 74) inside the stages of `MGS/STAGE.DIR` (88 stages),
  the Briefing mode's in `MGS/BRF.DAT` (143) and the Codec's portraits in `MGS/FACE.DAT` (259, faces, mouths and eyes). None in DEMO.DAT,
  VOX.DAT or RADIO.DAT as PCX or TIM. Some textures use a colour past the count of their header: the whole palette goes to video memory.
- **Areas sent in one piece:** the game sends some rectangles of video memory again, made of several textures (`RECTS` in
  `tools/assets/mgs_textures.py`; found by laying a stage's textures over those of `init` and hashing the rectangle). The pack lays the
  finished pictures side by side under the rectangle's names. One area of the capture mixes two places and stays as on the disc.
- **Palettes:** the game changes a PCX palette before it sends it (see-through ones get the STP bit, black is made opaque): the rule is in
  `tools/assets/mgs_hdpack.py`. The portraits' palettes are sent as they are.
- **Artists' marks:** a palette colour whose bytes have low bits is sent with bit 15 set (`marked` in `mgs_textures.py`). Without
  those names the heliport stood at 74 %, the flooded part at 87 %.
- **No black rim:** the common tool takes black for the background of 800 see-through drawings whose edge is no darker than their
  inside, and the AI then draws a dotted rim (the dock's trusses): `mgs_hdpack.py` leaves black out.
- **Check:** `tools/assets/test_names.py <disc> <dumps>` against the textures captured from New Game to the heliport: 791 of 933
  have an HD picture. 119 of the others are subtitle lines that the game draws into memory.
- **Draws replaced** (`docs/hd-coverage.json`, 29 December, `tools/run/hd_state.sh`, `IR=4x tools/run/dock_proof.py`, `hd_briefing.py`):
  title screen 99.5 %, dock and elevator shaft 100 %, flooded part 95.6 %, heliport 91.5 %, Briefing 84 %, level choice 19 % (its
  words are drawn by the game). Pack: 41937 names, 1.2 GB, about 8 minutes on an M6.
- **Dithering:** the three modes compared at 4x with the pack at the dock's door: `on` draws a checkerboard of 4-pixel dots over the
  textures; `off` and `fine` are clean. Chosen: `off` (`game.toml`).

Release tests of 0.2.0 (29 December, kit of commit `0811e22`, engine `kit-common-next-6`):

- Kit unzipped over 0.1.0 (M6): the launcher asks **Generate & rebuild**; memory cards, settings and a save state of 0.1.0 are
  still there and read. A state saved without HD loads without HD until the game loads its next area.
- HD turned on in the launcher of that folder: pack made in 351 s; from New Game, 125262 of 125270 textured draws of the dock
  replaced.
- 20 minutes of play with HD on a Mac mini M4 with nothing else running (`HOLD=45 sound_soak.sh`: Snake is put back on the dock
  every 45 s): 60.0 VBlanks a second in every minute, 20 to 42 new pictures a second, 1202 s of sound, 0 gaps, 0 deaths, 0 unknown
  code, 108 hitches, the worst 80 ms, memory 1029 to 1037 MB.
- The same run without `HOLD` spent 9 minutes in Game Over, the menus and the Codec (not play, rule C98), with 1 sound gap as the
  game loaded.
- The ride up to the heliport has a blocky wall with or without HD: the game draws its own picture back over the screen there.

## Addresses (American disc 1 program, read in the running game)

- `0x800B7500`: name of the current stage (8 bytes). `0x800B7528`: life (256 full; writing 0 does not kill, the bar stays empty).
  `0x800AE188`: x, y, z of the player, live (16 bits each; `0x800B7520` only holds where the stage was entered). `0x80116C04`: the table of `STAGE.DIR` in memory ({name[8], sector}).
- To reach another stage in a test: before "New game", write its sector over the sector of `s00a` in that table.
- On the dock: the two guards at `0x80168A60` and `0x80169FA0` (x, y, z at +0, where they look at +10, 4096 a turn, 0 = +z);
  `0x800B75AC` is not zero during an alert. The life word stays at 256 on the Game Over screen.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4475. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh mgs-gen tools/run/generate.sh
tools/heavy_lock.sh mgs-build tools/run/build.sh
tools/heavy_lock.sh mgs-first tools/run/run.sh build-release tools/run/first_run.py
```
