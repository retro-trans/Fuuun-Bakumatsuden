# Fuuun Bakumatsuden PS2 debug notes

## 0.1.55 Menu layout and slot redraws

The horizontal anchor calculation for mode 8 at `0x1e2bf4` now shares the proportional scan at `0x397550` with mode 7. It returns to `0x1e2bfc` with the full advance for subtraction from the original right edge. Other sizes, tokens and non-ASCII retain native width multiplication. The clockwise renderer at `0x397200` offsets the native 22-pixel vertical increment using the high nibble of the advance table. The strip check includes all eleven rows written by the last letter. The ranking hook starts at `0x397370`.

The original clear strings were too short after changing space widths. Story calls `0x1e8690` from `0x25e0a4` to draw twelve original full-width blanks, or six for the narrower difficulty surface. Versus calls `0x1e86e0` at `0x245660` and `0x245690`. Both helpers reuse the already bypassed date formatter before `0x1e8730`. The Versus helper uses a 32-byte stack frame. These are extra native text draws, with no new textures, heap allocation, save fields or sector growth. Only PCSX2 has been tested. Check rapid scrolling, actual PS2 timing, right margins and custom mixed-script names on hardware.

Run `py -3.11 tools/font_audit.py` to read both font members and the table directly from the built image. Script records and message pointers are read back before measuring. Training help, ally replies and narration use conservative pixel limits derived from the existing character caps. The report (local `../work/playtests/Font-20261230-083443/report.md`) identifies the checkpoints and tests. The comparison in `spacing.py` can be run without `--write` on a new opening replay.

## 0.1.53 Noto Sans spacing

The 160-byte table at 0x397400 stores the 18 px face in the low nibble and the 22 px face in the high nibble. Hinted advances use the same width and weight axes as the actual glyphs. The small face uses 4–10 px and the larger face 5–11 px. The horizontal hook at 0x16db0c now calls 0x3929a0. This replaces the one-pixel reduction for HUD names. Centered ASCII uses 0x397550. The profile abbreviation routine moved to 0x397500. Dialogue at 0x397600 reads the high nibble without adding two pixels per character. Full-width, vertical and other cell sizes retain their native advance. The separate right-alignment path used fixed cell counts until 0.1.54.

Run `py -3.11 tools/replay.py --captions --run` from a fresh boot and then `py -3.11 tools/spacing.py work/emulator/runs/v0153_20261230_082954` with the replay folder. The latter decodes the font cells and advance table from the output ISO. It compares visible extents and per-column ink counts after registering each line within two pixels. With matching captures archived in work/ui, add `--write` to regenerate the comparison (local `../work/ui/spacing53.html`).

Six measured spans matched exactly. The final r in the mission sample had a faint tip. Changing the minimum brightness from 110 to 100 recovered the remaining two columns. All seven column correlations exceeded 0.97. No new memory or sectors were allocated. The revised R5900 hooks have been tested in PCSX2 only. Check right-aligned menus and mixed-script names on physical hardware.

## 0.1.52 Noto Sans

`tools/noto.py` checks the SHA-256 of the [Google Fonts Noto Sans variable font](https://github.com/google/fonts/tree/main/ofl/notosans) against `bfb7bb691513f12e734dc346c03a03f784912432d7e3fa8e56efcf906fe86b3d`. The [license](../tools/fonts/OFL.txt) ships alongside it. The gallery reads the same font via `tools/fonts/gallery.css`. Keep the relative paths intact when viewing locally.

The compiler draws translated textures and replaces the 94 printable non-space ASCII glyphs and their ink bounds in each half-width table. It preserves advance widths, blank space, icons and Japanese glyphs. These two archives are separate from the TIM2 picture count.

| Member | Cell | Bits per pixel | Bytes per row | Compressed bytes | Existing allocation |
| --- | --- | --- | --- | --- | --- |
| 1166 | 18 × 18 | 3 | 7 | 373,673 | 374,784 |
| 1167 | 22 × 22 | 2 | 6 | 354,040 | 356,352 |

The unpacker at `0x16dfa0` takes the high part of the third and sixth samples of each eight-pixel group from the earlier byte. Reversing those parts broke small strokes in 0.1.51. Tests cover all eight intensities, glyph bounds, distinct glyphs and preservation of the remaining bytes.

Run `py -3.11 tools/replay.py --captions --run` for the opening route. The font change uses the original decompressed sizes and needs no new PS2 code or memory allocation. Verified in PCSX2 only. Physical PS2 behavior remains untested.

## 0.1.50 Story defeat

T974.018 uses an 8-bit indexed plane. Its palette entry 255 is opaque black. The new coverage test reads back the actual indexed colors and requires at least 1,000 bright pixels on each line. No palette, code, trigger or allocation changes.

## 0.1.49 Solo name formatters

0x272c0c uses slot, family and given arguments. 0x26a264 joins the pair for the selected team. The wrappers at 0x392a20 and 0x392a50 call the existing component matcher before returning to the game formatter. The second ends before the ranking helper at 0x392a80. No new allocation or card writes. Physical hardware timing and unusual custom names remain untested in Solo.

## 0.1.48 Chapter days

Member 988 contains three sprite positions for the suffix and two digits. Change only their x coordinates and the last 100 pixels of T988.000. Tests require unchanged digits, palette, picture lengths and trailing data. The tens slot remains under game control.

## 0.1.47 Saved fighter dates

On 0.1.46 the Versus picker clipped the day. The table at 0x395220 has separate references from Story at 0x397a38. Limit its line to 20 characters and check both routes through Day 99. No change to card data or the date arguments.

## 0.1.46 Edit Arts

T969.056 and T969.061 use existing prompt canvases. For T982.297, the two possible condition labels are drawn 16 pixels apart and may both be enabled on an initially locked skill. Stamp Against into the common 56-pixel region. The test compares all 23 scanlines at their displayed positions. This leaves palette size, data length, skill logic and save format untouched. No console hardware test.

## 0.1.45 Team style width

In members 985 and 987, change only the right U coordinate on the lower fighter card row from 108 to 153. Use the same span as the existing name row in a 160 by 40 texture. Tests restore those 22 values and compare the remaining layout bytes to source. No changes to executable code, allocation size or save data in this build.

## 0.1.44 Ko-Chiba Trial pause

The secondary options renderer at 0x1CD440 selects one of eleven 25-byte strings at 0x3544A0 for either volume slider. Check the source layout before replacing just the two outer glyphs per level. Keep the original CP932 cell widths, terminators, pointer table and option pool bounds. These changes touch data only. No physical hardware test.

## 0.1.43 System ticker

The pause-independent System scroll inserts a gap after 40 characters. Apply the existing 39-character, 330-pixel validation to settings. No executable code change. See the playtest report for replay on the combined build.

## 0.1.42 Final local regression

Run demo_panels.py to preview T1081.017. Its member compresses to 196,115 bytes within 233,472 bytes. There is no change to the sector count. The 0.1.42 compare.py Easy route reached D1320 at 014ED400 and matched 120 relocated pointers. The second boot loaded the new card at Chapter 1, Day 1. See build42-clear and build42-reload. The development briefing still has no known retail trigger. Real PS2 timing, overscan and scene-specific memory consumption remain untested.

## 0.1.41 Council timing and save regression

Use `py -3.11 tools/check_captions.py --movie E11 --run` for VE11.001 through .003 and .101 through .103. The 40 KiB payload ends with 294 zero bytes. The paired captures cover decoded pictures 79 and 181. `py -3.11 tools/estate_test.py en_20261230_005407 --run` exercised all seven variations using a copy of the preceding build's card. For another workspace, substitute the ordinary save run directory from compare.py.

## 0.1.40 Credit overlays and asset inventory

Run `py -3.11 tools/check_captions.py --movie SROLL --run` to check 53 cues across 27 cards. This test selects a movie in memory. See staff-cast, staff-sources and staff-studio in work/ui. The caption payload uses 40,598 bytes through the last nonzero byte and remains inside the 40 KiB reserved area.

Run `py -3.11 tools/compare.py tools/easy-route.txt --chapter --run` on a separate game card. This check passed at 014ED400 and reached the Estate on a fresh second boot. The older note about an untranslated D1320 slot is superseded. For the secondary read-only archive scan use `py -3.11 tools/check_assets.py` after inspect_game.py. See [asset review](asset_review.md).

## 0.1.39 Early presentation screens

Run `py -3.11 tools/demo_panels.py` to check the source members and accelerated menu illustrations. Use `--write` to export the reviewed rows. The renderer preserves the padding, two palette formats and main logo. The earlier HUD and menu checks each restore only the planes they edited because both sets occur in the same files. Run `py -3.11 tools/replay.py --captions --shogunate --run` for the Shogunate regression. The original 48 D1326 pointers matched at both checkpoints. The development images were checked offline only.

## 0.1.38 older HUD and character grid

Use `tools/legacy_ui.py` for the 21 earlier four-bit textures. The TIM2 planes have up to 127 bytes of alignment padding, preserved exactly. The two character grids leave the last 30 pixels of each 72-pixel badge clear for foreground lettering. Fresh runs `v0138_20261230_003905_versus` and `v0138_20261230_003923_trials` confirmed the spacing, including the disabled Others entry.

## 0.1.37 secondary mode images

Run `py -3.11 tools/extra_labels.py` and repeat with `--write` to prepare these records. `tools/trials_test.py` and its `--versus` variant now check the alternate P1 and P2 labels and both background plates in memory. The runs `v0137_20261230_003513_trials` and `v0137_20261230_003542_versus` completed successfully. The overlap on both grids was visible only when the game combined the two image planes.

## 0.1.36 target names

Use `py -3.11 tools/event_names.py` for the table and size check. Run a Legends replay, then preview `py -3.11 tools/event_test.py v0136_20261230_002818_legends --index 54 --all` and add `--run`. Run `v0136_20261230_002844_events` compared both name planes and both team planes. `--index 0` exercised the adjusted special alert.

The nine branches at 0037AE80 use identical setup. They now share 0017DE94. The new routine at 0017E008 fits inside the duplicate code, with widths at 0017E400. Its 6,080-byte rotated ASCII atlas starts at 0038C300 between the movie routine and speaker table. Labels use the original 24 by 136 and 24 by 192 indexed planes. Non-ASCII fallback, later event transitions and real PS2 rendering remain untested.

## 0.1.35 event display checks

Preview `py -3.11 tools/event_art.py`, then repeat with `--write`. Rebuild and run `tools/replay.py --legends`. Preview `py -3.11 tools/event_test.py v0135_20261230_002219_legends` with no index or with `--index 54`, then add `--run`. Both follow the original dojo event requests. Index 32 temporarily selects the tournament and 0 selects the special mission notice. The script reads event records of 36 bytes. The index in command 0026 selects an eight-byte entry at 002A3120. 0017DE00 queues the asset, and 0017DE40 prepares the text planes. The original 104 dialogue pointers and the mission text remained intact. No hardware test.

## 0.1.34 partial names

The slot formatter at 00392A00 calls the independent component lookup at 00392DA0. The shared dialogue code compares the original full names first and uses 32 bytes at 00392900 for the fallback. The lookup uses the existing name-entry records at 003971A0. All addresses fit in the original executable. This shared temporary buffer and mixed glyph rendering need console tests.

Preview each command before appending `--run`. Run `tools/estate_test.py en_20261229_220318` and `tools/replay.py --captions` with Python 3.11. Pass the resulting Story run to `tools/field_test.py`, then pass both Story and field runs to `tools/speaker_test.py`. The local runs were `v0134_20261230_001452_slots`, `v0134_20261230_001504`, `v0134_20261230_001540_field` and `v0134_20261230_001601_speakers`. Exact byte comparisons covered the slot and both active name fields.

## 0.1.33 gallery and auxiliary strings

Preview `py -3.11 tools/archive_extras.py` then use `--write`. The 12 option pointers at 003546F0 address a repacked block from 00393038 to 003930C7. The routine at 001CD1E0 references the list. The event test prefixes, slot arguments at 00398530 and the day cap at 00272EDC retain their original calling conventions. The PS2 icon title at 00394C50 and player-name substitution markers were left intact. Secondary displays are verified offline. Member 1164 uses per-block NRV2B compression levels to fit 315,331 bytes into 315,392. The decoded archive stays at 609,856 bytes. Physical drive behavior is untested.

Preview `py -3.11 tools/hq_test.py en_20261229_220318`, then append `--run`. Use the resulting run name in `py -3.11 tools/thumb_test.py v0133_20261230_000828_hq` and repeat with `--run`. The second session changes the flags at 0048E02E only in RAM. The original card enabled movies 0 through 2. Run `v0133_20261230_000859_thumbs` confirmed all eight modified image planes in memory and all 33 title strings, then paged with R1 and wrapped to the first page.

## 0.1.32 ending films

Preview `py -3.11 tools/check_captions.py --endings` and `py -3.11 tools/check_captions.py --movie J_T_1`, then repeat each with `--run`. The new glyph stride is 96 bytes. The 95 ASCII cells occupy 9,120 bytes, with 80 bytes of coverage rows and one advance byte per cell. The 393 cues and font use 38,534 bytes before final padding. The 40 KiB allocation is unchanged from 0.1.31. Frames after the last caption can run for several seconds, so the test splits long advances into steps of at most 600 fields. The ending and credit tests are in `v0132_20261229_235822_movies` and the chapter regression is in `v0132_20261230_000023_movies`. These are injected movie selections. The game decodes the original PSS and loads the real patch from the disc.

## 0.1.31 Story movie checks

Run `py -3.11 tools/replay.py --captions` for Restoration and append `--shogunate` for the other route. Preview each, then add `--run`. The extra 680 fields capture the opening during the Black Ships scene before Start skips it. The two private, muted boots from the unmodified English image saved their captures under `v0131_20261229_234509` and `v0131_20261229_234601_shogunate`. D1319 with 17 pointers and D1326 with 48 were intact at 013DF200. The Restoration boot checked the battle and objective. Both paths used the normal menu and a fresh profile. Later films were selected using the diagnostic below.

The current caption payload uses the final 20 sectors of 1145. Both lengths use zero-extending ORI instructions since they now exceed 32767. The allocation grows to 0xA250, of which 0xA000 is caption data. No new executable segment, archive member or movie sector is required. Startup I/O latency, CRT overscan and memory pressure in later missions still need physical console checks. The E08 PCM track ends one 16-bit sample short. The offline speech reader checks the source movie hash and skips the final incomplete 1,024-byte block in memory. No movie bytes are rewritten.

## 0.1.30 movie captions

Each V record in `work/translation/en/movies.en.json` pairs with a movie, start frame, exclusive end frame and band in `work/ui/movie_cues.json`. Frame zero is the first decoded picture. `tools/captions.py` reads lines of the form `J_J_C 001 76 189 bottom First line|Second line` from stdin. Preview before adding `--write` and run `tools/strip_jp.py` before building. The signature binds timing and band to the original movie SHA-256. Two lines of up to 576 pixels fit in each band. Keep breaks at clause boundaries. Local speech timing can be generated with `py -3.11 tools/movie_speech.py J_J_C` and then `--write` using a cached faster-whisper model. The model output stays in ignored source files. Check it against the audio and images.

The loader at 0038C000 uses 0014BE10 and 0014C040 to read the final 14 sectors of member 1145's allocation before 0013FDF0. Its English compressed member ends well before that range. The temporary controller grows from 0x210 to 0x7250 bytes to include a 64-byte-aligned 0x7000-byte payload. The movie still owns and releases it. The loader keeps the game’s BUILD.DAT base and existing sector addresses. Dropping the space after No. in the 1,869 diagnostics frees the code area. The build checks that this space is unused before writing it.

The call at 00150ABC enters 0038C100 before tail-calling 0014F690. The decoder leaves PTS unset on some frames. Use the zero-based counter at controller +0x10 and the absolute movie sector at +0x160. The decoded ring buffer base, stride and write index are at +0xE0, +0xE4 and +0xEC. Each RGBA strip is 16 pixels wide by 448 rows. Uncached EE writes draw only nonzero glyph pixels into the black bars. A sync precedes submission. On a real PS2 check seek time, DMA coherency, audio sync, heap pressure in later missions, frame pacing and CRT overscan.

Preview `py -3.11 tools/check_captions.py`, then add `--run`. The private session boots without a memory card, skips the unchanged opening, reloads the state just before it and copies one 12-byte in-memory TOC selection at a time. At 0014F690 it checks the current buffer before the write slot advances. Captures are taken 14 fields later. Run `v0130_20261229_233237_movies` verified all four movies from the disc and reached the title after each. The campaign triggers are separate tests.

## Movie inventory

Run `py -3.11 tools/movie_index.py` with ffprobe on PATH. Repeat with `--write` to refresh [movie_index.json](movie_index.json). It reads the original offsets and lengths from the ISO directory, validates the end marker and counts every decoded video frame. It stores metadata and checksums only. All 34 streams are progressive MPEG-2 video at 640 by 448 and 30000/1001 frames per second. Together they contain 58,601 frames. The 18 history films have English captions as of 0.1.31. The other 16 movies include the opening, endings and credits.

## Combat banners in 0.1.28–0.1.29

Run each of the first four commands as a preview and repeat with `--write` before continuing. The fifth command is read-only. Preview the last two commands and add `--run` for the actual private sessions. Supply the trials folder name printed by the completed emulator run.

```powershell
py -3.11 tools/banners.py
py -3.11 tools/strip_jp.py
py -3.11 tools/build.py --stream-delta
py -3.11 tools/inspect_game.py
py -3.11 tools/test_pipeline.py
py -3.11 tools/trials_test.py
py -3.11 tools/banner_test.py <trials-folder-name> --all
```

The 56 little-endian words at 0x36F6E0 select the archive members for the Edit Arts team moves. Member 1026 duplicates the Tree Feller images in 1025 and has no entry in the table. Each member stores three planes. The 480 by 144 banner is picture 0. Picture 1 is an animation effect and remains unchanged. Picture 2 contains the move group or a blank area. English images keep the original 4-bit opacity palettes and sprite rectangles. The four smallest allocations use six opacity levels so that their repacked data stays within three sectors each. No new executable changes are required.

The 0.1.28 Solo run `v0128_20261229_230214_trials` supplied the battle state for `v0128_20261229_230422_banners`. This test loads a fresh copy of the same battle state for each move. It requests the combo display phase at 0x48F9B8, writes the move ID at 0x48F9BC and enables bit 0x1000 at 0x48F980. It checks the member ID at the breakpoint at 0x234FC8 and requests the animation at object offset 0x308. The probe compares both image planes in RAM and captures selected frames. It makes no changes to the ISO, card, executable or unlock data. The fighter stays in the original scene. The test says nothing about combat damage or whether the move has been earned.

The failed capture graphic is split into two moving pieces sampling [43,240) and [240,433). Full-width text on 0.1.28 lost its outer letters. Build 0.1.29 places one word on each side with a clear seam. Both variants use the same correction. The new 0.1.29 state from `v0129_20261229_230903_trials` supplied the test in `v0129_20261229_230936_banners`. Both corrected pairs were checked on screen. All 56 referenced banners and their small panels matched in RAM. Physical PS2 performance remains untested.

## Versus, Challenge and calibration in 0.1.25–0.1.27

Preview each of the first five commands and repeat it with `--write` before advancing. Run the read-only tests. Preview the last three commands and append `--run` for separate silent, no-card boots.

```powershell
py -3.11 tools/trials.py
py -3.11 tools/mode_results.py
py -3.11 tools/strip_jp.py
py -3.11 tools/build.py --stream-delta
py -3.11 tools/inspect_game.py
py -3.11 tools/test_pipeline.py
py -3.11 tools/trials_test.py --versus
py -3.11 tools/trials_test.py
py -3.11 tools/trials_test.py --screen
```

The five pointers at 0x375560 reference the Story board title translations. The instruction at 0x267AB8 rotates the plaques, and the call at 0x268C84 selects the horizontal briefing renderer. The five D1436 slots are 572, 574, 576, 578 and 598. Nine fighter list and card calls use the existing 140-pixel name format. For example, the full Ichimura Tetsunosuke was clipped in an earlier preview.

The calls at 0x26EC34, 0x26ECE4 and 0x26ED0C pass the two native name fields to display code in repacked prompt space at 0x397350 and 0x392A80. Each 48-byte ranking record contains two 21-byte strings at offsets 4 and 25. A complete match against one of the 176 family and given name pairs selects the short English spelling for a single column or the HUD spelling for two columns. Other strings pass through to the existing renderer. The code leaves the default records and card format untouched. Two-player calls, custom scores and real console operation remain untested. The modified compressed lengths stay inside the original sector allocations.

The fresh 0.1.25 sessions `v0125_20261229_224354_versus` and `v0125_20261229_224354_trials` established access to both modes. The 0.1.26 image showed that T1069.000 and T1070.000 were alternate loading copies. The loading state contained the original plane at 0xEEE0D0. The byte match in T972.011 led to the third graphic. The ranking text in T991.024 is baked into its background. The TV charts in 966 and 1066 are separate from T979.021.

The three 0.1.27 runs share the prefix `v0127_20261229_225450_`. The versus run checked the T972.011 animation and T1000.080 countdown in a CPU duel. The trials run checked all five briefings, entered Subjugation, paused to view Mission, used End Run and inspected all four results choices. The screen run reset the position and backed out. No RAM writes or state loads were used. The charts and T1062 development warnings were checked offline.

## Legends and alternate modes in 0.1.23–0.1.24

Preview these commands from the project root. Repeat the first five with `--write` after checking output. The offline tests are read-only. Repeat the two emulator commands with `--run` to start separate muted sessions.

```powershell
py -3.11 tools/legend_menu.py
py -3.11 tools/mode_labels.py
py -3.11 tools/strip_jp.py
py -3.11 tools/build.py --stream-delta
py -3.11 tools/inspect_game.py
py -3.11 tools/test_pipeline.py
py -3.11 tools/replay.py --legends
py -3.11 tools/legend_menu_test.py
```

The character artwork in 1145 uses speaker IDs 8, 11, 4, 5, 9, 10, 12, 7, 3, 15, 13 and 6 in that order. T981.040 repeats T1145.008. T993 contains 20 labels matching T964 and six unique labels. The team hint starts with T993.074 and ends with T993.073. Alternate-mode copies in 978, 986, 991, 994, 995, 1000 and 1001 are matched against the source planes, bit depth and palettes. The ten remaining labels in 994 and 995 have dedicated drawing rules. The Story board in 963 already uses a different recruitment layout. Do not copy those coordinates to other modes.

On the earlier 0.1.22 image, `legend_menu_test.py --trace` logged calls to `0x1BAC70` from preparation and deployment. Starting with 0.1.23, calls at `0x23FAA0` and `0x241A18` request the full English name. The instruction at `0x23FAE8` selects the existing single-string format. Two calls at `0x241A2C` and `0x241A64` pass the board renderer’s rotation flag for the name and school. No changes to the saved name or unlock bits are needed. The instruction changes and new compressed member lengths are untested on a physical console. The executable segments and sector allocations are unchanged.

Run `v0124_20261229_222935_legends` booted to Ryoma’s first mission and checked all 104 D1315 pointers, the scrolling introduction and the paused objective D1436.452. Run `v0124_20261229_222935_roster` cycled through the four starting portraits. The subsequent layout tests substituted the twelve texture planes over the original Ryoma model and changed only his full-name offset in RAM to test Takasugi Shinsaku and Sasaki Tadasaburo. The tests do not unlock more stories. The 0.1.25 controller tests corrected the earlier assumption about locked modes.

## Edit Arts and floor labels in 0.1.21–0.1.22

From the project root, preview each command first. Repeat the export and build commands with `--write` after reviewing their output. Run the offline tests without flags. For the last three commands, repeat with `--run` to use the private muted runner. The example IDs refer to the local 0.1.21 Easy card and 0.1.22 HQ checkpoint. Substitute the new run directory names when regenerating these.

```powershell
py -3.11 tools/records.py
py -3.11 tools/arts.py
py -3.11 tools/floors.py
py -3.11 tools/strip_jp.py
py -3.11 tools/build.py --stream-delta
py -3.11 tools/inspect_game.py
py -3.11 tools/test_pipeline.py
py -3.11 tools/hq_test.py en_20261229_220318
py -3.11 tools/arts_test.py v0122_20261229_221426_hq
py -3.11 tools/inn_test.py v0122_20261229_221426_hq
```

The original 24 menu records stay in `arts.json`. The 657 additional records go to `edit_arts.json`. The executable contains 492 action slots at `0x2A5730` with 13 name bytes including the terminator in each 24-byte record. The 56 team moves at `0x2CD960` have 28 name bytes per 176-byte record. Keep all combat data following the names unchanged. The 14 help pointers start at `0x366B20`. Four two-byte numeral tables at `0x366630`, `0x366820`, `0x3668F0` and `0x366BC0` contain space-padded counts from zero to ten. The game copies the selected pair onto the first two characters of `00x` at `0x393EC0`.

The first visible combo requirement and the two scrolling paths call the full speaker-name routine at `0x392700` from `0x1FA1A4`, `0x221EF4` and `0x22244C`. At each call plus `0x34` the formatter now uses the existing single-name format at `0x394940`. The original instruction bytes are checked before patching. Member 982 uses native 296-byte layout records, with the source rectangle at base + 24 + 296 × index + 24. Member 1156 uses a narrow 49-pixel stance strip. Keep the original UVs and draw the English artwork inside them.

In `v0122_20261229_221635_arts` the test changed 52 discovery bytes at `0x48E06C` in disposable RAM to reach the later entries. It scrolled down and back up to verify both ally-name callers. It then cycled team names through the first seven slots and used a breakpoint at `0x1F5470` to check action names in pairs and help pointers one at a time. The game’s 96-byte text buffers start at `0xEF2BE0`. These probes exercise rendering without earning the moves. The temporary state changes are absent from the patch and save card.

In `v0122_20261229_221502_inn` the inn briefing used map 1647. Its TIM2 plane was located at `0x199EE00` during inspection. Maps 1647–1654 use the same 1F and 2F convention. Offline tests compare all bytes outside the floor labels. Seven maps still need a visit in play. The build retains the original ELF segment sizes and archive sector allocations. The new call sites and changed compressed member sizes have only been tested in PCSX2. Physical PS2 compatibility remains unverified.

Use Python 3.11 x64 in the project root. The tools default to inspection. Review the sample output, then add `--write` to export or `--run` to boot. No emulator window, system audio, desktop input or shared memory card is used.

## Local setup

- Portable headless PCSX2 lives under `work/emulator/pcsx2`. Copy `pcsx2-gsrunner/headless.py` and the matching `build/pcsx2-gsrunner` runner, DLLs and resources from the installed headless fork, preserving their relative paths. Set `PS2_BIOS` if the local BIOS differs from `~/Documents/PCSX2/bios/scph39001.bin`. The runner uses a private binary pipe and captures PCM without playing it. The controller discards captured audio.
- Python packages are listed in `tools/requirements.txt`. The font compiler uses `tools/fonts/NotoSans.ttf`.
- The local xdelta executable is in `work/bin` from the installed Retro Trans tools archive. The UCL 1.03 source in `work/bin/ucl-1.03+repack` comes from [Debian's UCL source archive](https://deb.debian.org/debian/pool/main/u/ucl/ucl_1.03+repack.orig.tar.bz2). The archive SHA-256 is `F28753EBC4EE0C3FBB9330BFC0D3A4E3FFD720181CEFF87F465096C45D0000E1`. Build the local DLL from that directory using MinGW x64.

```powershell
gcc -O2 -shared -I. -Iinclude src/n2b_ds.c src/n2b_99.c src/alloc.c src/ucl_ptr.c src/ucl_util.c src/ucl_crc.c -o ../ucl.dll
```

## Translation and verification

| Command | Purpose |
| --- | --- |
| `py -3.11 tools/disc.py` | Walk the ISO and decompress all local archive members. Add `--write` to verify the source and save decoded members, SHA-256 inventory and ELF under ignored work/source. |
| `py -3.11 tools/records.py` | Reconstruct 35 pointer tables and compare with the original bytes. Add `--write` for the bilingual source inventory, candidate literals and speaker readings. |
| `py -3.11 tools/inspect_game.py` | Audit executable message references, texture inventory and counts. Add `--write` after extraction to refresh the local index and docs/coverage.json. |
| `py -3.11 tools/inspect_game.py --find D1319.004` | Locate a record. Also accepts a displayed substring such as `"Start the game anyway"`. Build locations come from the most recent local build. |
| `py -3.11 tools/sheet.py 969 979` | Check picture counts. Add `--write` for debug contact sheets. Pixel indices can have inverted intensity, multiple palettes and blank dynamic planes. |
| `py -3.11 tools/missions.py --show` | Supply numbered English pages on stdin, e.g. one decimal slot, a space and the complete text on each line. Wrap each page, preview any repeated prompts and round-trip the table. Only use `--write` for a complete reviewed import. The existing approved file is protected. |
| `py -3.11 tools/strip_jp.py` | Preview English exports. Add `--write` to retain only ID, source fingerprint, English and status. Run before a commit. |
| `py -3.11 tools/test_pipeline.py` | Read-only regression tests for source and translation data. |
| `py -3.11 tools/build.py` | Assemble and compress in memory. Add `--write --delta` to verify the source, build a separate ISO, re-read every changed record, create a delta and apply it to clean material. Use `--verify` alone to compare an existing output to the source plus planned changes. |
| `py -3.11 tools/build.py --stream-delta` | Preview the 0.1.4 build method. Add `--write` to hash the complete source, stream the edited bytes to xdelta3 and build the ISO by decoding the patch against the original. Verify all changed IDs and compare the decoded SHA-256 with the expected stream before keeping either output. Windows xdelta3 3.2.0 uses `-A` here because the input pipe has no file name. Use the hashes in README to check source and output. The conventional build produces the same disc with a different patch header. |
| `py -3.11 tools/replay.py --legends` | Preview Sakamoto's opening scenario. Add `--run` to test the first portrait, introduction, mission screens, dialogue, dojo and pause objective. |
| `py -3.11 tools/replay.py` | Preview the regression route. Add `--run` to fresh boot, visit System, start Story, and check the relocated subtitle pointers and text in EE RAM. |
| `py -3.11 tools/hq_test.py en_20261229_182103` | Preview the route from a Chapter 1 save. Add `--run` to copy the isolated save, cold boot, inspect the inventory, allies, archives and Edit Arts. Substitute a successful Easy run from your own machine. |
| `py -3.11 tools/compare.py tools/easy-route.txt --chapter` | Preview the Easy route. Add `--run` to start a new game, play through the attack, check D1320, format a newly created isolated card, save and cold-load. Inspect the reload frames for success. Use `--original` instead of `--chapter` for original-disc comparisons. Each invocation uses a new folder. |

The text source is Windows-31J. Pointers in D1307–D1334 are relative to the start of each member, with the first offset giving the table length. Keep zero slots. The counted tables D1432–D1438 start with a word count then offsets. D1434 has a literal backslash and zero before the binary terminator. D1435 uses doubled percent color codes. The archive reader checks every boundary. Keep surface-specific newlines. Do not introduce percent escapes without decoding them first.

## Headless controller

```powershell
$image = (Get-ChildItem work/output/*.iso).FullName
py -3.11 -u tools/play.py $image
py -3.11 -u tools/play.py $image --run
```

The disposable card profile is opt-in with `--card`. Use only one session at a time. Commands are entered interactively.

```text
step 470
step 4+left 16 5+circle 135
status
save v010_example
load v010_example
py print(read(0x3705dc,4).hex())
watch 0x3705dc
py g.set_breakpoint(0x17db50)
py print(g.run_until_breakpoint(max_frames=300));regs()
reset
quit
```

`step` applies a complete virtual pad state synchronously. Screenshots come directly from the offscreen framebuffer. The pipe replaces the need to hook pad polling or reserve screenshot scratch memory. Use `reset` to clear all debugger stops. A session closes only its own child. Offline examples follow.

```powershell
py -3.11 tools/inspect_game.py --state jp_boot --offset 0x396080
py -3.11 tools/inspect_game.py --state jp_boot --part GS.bin
```

The state reader handles PCSX2 ZIP method 93 and validates decompressed length and CRC. GS.bin includes metadata. Treat it as an opaque plugin state. Use the recorded PNGs for pixels.

## EE addresses and hardware limits

| EE address | Meaning |
| --- | --- |
| 00100000 | Start of file-backed ELF segment, file offset 80 hex. Subtract 000FFF80 hex for a file offset. |
| 0016D790, 0016E440 | CP932 mapping via glyph ID lookup. ASCII space is 9F hex. |
| 0016D7C0, 0016E100 | Draw text and select native 3-bit or 4-bit glyph rasterizer. |
| 0016DB0C, 001E2C2C | Horizontal advance and center alignment hooks for the 18-pixel UI font. The separate right-alignment path still uses cell counts. |
| 0017DB50 | Read the current cinematic string from s5. The game consumes the five-byte speaker tag before drawing. |
| 0017DC94 | ASCII subtitle dispatch. The original two-byte copy loop at 0017DD90 remains available for Japanese. |
| 0033EA10–00343B33 | 5,193 message pointer slots. The pool spans 0037C3D0–00392E2F. M IDs use the address of the reference, preserving repeated occurrences. |
| 00357630 | Eight 64-byte title choice slots. The visible area is 88 pixels. |
| 00370320, 00370690 | Save prompt descriptors and five arrays of twelve story-specific pointers. |
| 003954A0–0039772F | Original prompt storage. Repacked strings end before 00397400, followed by width data and code. No expanded segment, added LBA or emulator cheat. |
| 0039DB74 | Current font object pointer with the observed gp of 003A4570. Read the object at runtime. |
| 013DF200 | Observed D1319 in the first Restoration scene. Runtime offsets have become absolute pointers. Re-locate by content on each load. |

The 18-pixel card preview uses a 440-pixel text budget, with the source control-line count preserved. Settings use a scrolling strip. The static 510-pixel guard limits the line before scrolling. The 22-pixel cinematic path accepts two lines at a 24-pixel step and a 480-pixel budget. Mission descriptions, choice images and battle prompts have different limits. Picture dimensions are recorded by ID. The dynamic banner, adjacent glyph textures, script buffers, heaps and stacks must never be used as scratch space.

A failed development test of D1319.000 reached the following string because the original copy loop advanced two bytes across an odd-length ASCII terminator. Later raster writes touched the script. Use the replay to check data after the fix. Do not reuse a state saved before a code or data change for acceptance testing.

No thread-aware hot reload or unrestricted scene injection is implemented. Event flags, interpreter idle conditions, live thread contexts and safe scratch space have not been established. The replay runs actual game events. Code patches are installed before boot. Physical PS2 cache behavior, game-specific disc reader assumptions and loaded allocation sizes outside tested scenes remain unverified. D1319 and D1334 still occupy one sector each. Their new lengths are 703 and 1,300 bytes.

## State inventory

`work/emulator/states/jp_before.p2s` and `jp_boot.p2s` belong to the clean disc. `v010_card`, `v010_title`, `v010_sakuradamon` and `v010_trace` were captured on an intermediate 0.1.0 image with SHA-256 beginning 13c23212. Use only for diagnosis. Every regression run has its own dated directory under work/emulator/runs and generates its own states.

The two states named `v010_final_sakuradamon` and `v010_final_battle` came from the later development image beginning ba31107e. They predate the battle message and mission changes. Keep these separate from the verified 0.1.0 image beginning 03dc377f. The accepted 0.1.1 route is in `work/emulator/runs/v011_20261229_161317`, with fresh before_lines, after_lines and battle states. The second route in `en_20261229_161306` used an ordinary card and no states. The original comparison at `jp_20261229_160444/0015.png` reproduces the banded visual effect after the fight.

## 0.1.19–0.1.20 · Name entry, battle results and event graphics

Preview the reviewed entries with `py -3.11 tools/summary_ui.py`. Check records.py, summary_ui.py and strip_jp.py before exporting with --write. Preview build.py --stream-delta, then add --write. Refresh inspect_game.py the same way. Check the source and decoded output with test_pipeline.py. In 0.1.20 the suite includes the matching original palettes and pixels and translated planes of all 51 copies.

The two 96-pixel name fields display English for the exact defaults. The routine at 0x397100 receives calls from 0x1F1A14 and 0x1F1A50. It uses the table at 0x3971A0 and returns through 0x1E26B0. The short setup code at 0x1EFFEC and the call at 0x1EF940 select group 46. D1439 holds 46 syllable groups plus letters and symbols. The twelve bytes starting at 0x133B8F0 store four family-name cells. The next twelve hold the given name. Native deletion clears the first byte of a cell and can leave the trail byte. All active characters retain their original two-byte encoding. Later displays using the full-name lookup fall back to native text when either default component changes.

The results renderer uses the short roster names at 0x1DBE40, 0x1DC0A4 and 0x1DC390. Unlocks use the regular speaker lookup at 0x1DD5B8 and 0x1DD628. The display hooks use existing executable space. These changes do not grow the load segments or relocate disc files. Register use, caches, display timing and save compatibility outside the tested emulator paths need physical PS2 checks.

Preview each command, then add --run. Replace the folder names with the newly generated runs in order. Use a dedicated test card for the Easy route. A new run of hq_test.py also records forms, drawing, auto, skills and combos checkpoints.

```powershell
py -3.11 -u tools/replay.py
py -3.11 -u tools/replay.py --shogunate
py -3.11 -u tools/compare.py tools/easy-route.txt --chapter
py -3.11 -u tools/summary_test.py v0120_20261229_214805 v0120_20261229_214906_shogunate en_20261229_214805
py -3.11 -u tools/hq_test.py en_20261229_214035
py -3.11 -u tools/inn_test.py v0120_20261229_214805_hq
```

Run v0120_20261229_214947_summary checked the ABC group and default names on both sides, entered ABCD in the given-name field and verified the active cells. It resumed postfight.p2s for 1,000 frames and checked the height and width of the red text against black. The first Story victory uses T1396.000. T973.004 is simultaneously present. Checking only for the English texture in RAM missed the Japanese event copy in 0.1.19. The results checkpoint checks the visible names at 0xEF2B80 and 0xEF2CA0. See work/ui/complete.png and work/ui/results.png.

## 0.1.18 Mission boards and recruitment

Preview `py -3.11 tools/boards.py --show` before writing the reviewed file. To import replacements, pass 146 English lines on stdin with `--import` in ascending address order. Add `--write` only after checking the samples. Run records.py, strip_jp.py, build.py --stream-delta and inspect_game.py in that order, previewing each before adding --write. Run `py -3.11 tools/test_pipeline.py` for offline checks.

The first 315 mission pointers start at 0x3232B0 with stride 176. Three additional pointers at 0x330B90, 0x330CF0 and 0x330DA0 reference the remaining menu titles. Forty point to the same blank slot at 0x37BB50. The English byte strings occupy the original 0x37B988–0x37C257 region and stop at 0x37C123 exclusive. All 278 nonempty references are checked. The schools, fighting styles and stances at 0x3342E0, 0x334310 and 0x3344C0 retain their pointers. The two lists share the Bayonet label.

The 0x16DA0C call dispatches through 0x397200. Six callers set the private 0x40 flag alongside the original 5. Other drawing goes through 0x16E100. The flagged 22-pixel face uses six bytes per row of 2-bit samples, packed into a 4-bit destination in clockwise order. An ASCII letter advances 11 pixels and a space advances five. Check the 24 × 160 title and 24 × 192 roster strips. Long ally names reuse 0x392B00 and edited player names keep the native path. The 963 layout has 296-byte records with source rectangles at 0x35F90 for field 54. Fields 44, 52 and 53 now use 110 pixels and fields 54–56 have 66 pixels on the same 280 × 80 texture. The original left boundary clipped Center. The alternate Legends graphic T981.075 is checked on disc. Its live appearance needs verification.

Use the current build's HQ, inn and recruitment checkpoints. Preview the following command and add `--run` for an isolated rendering test.

```powershell
py -3.11 -u tools/boards_test.py v0118_20261229_211839_hq v0118_20261229_211859_inn v0118_20261229_211839_recruitment
```

Run v0118_20261229_212133_boards matched all 1,920 packed bytes per title, including padding, using the original 22-pixel font as the reference. The 26 style tests replace one byte at 0x2B2264 in RAM, reload the unmodified invitation state for each case and check the lines at 0xEF3120 and 0xEF3180. The map, stats and portrait stay fixed. These substitutions establish layout coverage only. They do not exercise every story trigger. The new code and texture edits stay inside existing allocations. Timing and caches have not been checked on a physical PS2.

## 0.1.17 Estate and save-slot labels

Preview `py -3.11 tools/estate.py` and add `--write` to regenerate estate.json. Run records.py and strip_jp.py the same way before building. E393730 is a composite of the three original date fragments at 0x393730, 0x393738 and 0x393740. The call at 0x1E8628 draws the two numbers together, keeping the one-based chapter and 99-day clamp. The active name is resolved at 0x1E85C8. The two Status lookups are 0x232764 and 0x230780. In Allies, the game copies each name into a 64-byte buffer beginning at 0x49B7E0 with stride 100. Both the title and list visibly truncate names over about 144 pixels. The 34 longer names are indexed by roster ID at 0x392B60 with 16-byte stride and an all-zero sentinel. The code for the save formatter and Status list starts at 0x392A00 and 0x392B00, respectively, after the speaker routines. The last byte of the alias block precedes 0x392E30. No segment, file or heap growth is needed for these changes.

Save lists use 0x245514 and 0x25CDE8. Match both stored name components before supplying English defaults to the five-string formatter. Byte padding must be ASCII to avoid broken double-byte sequences. Each Story slot has 25, 14 and 25 bytes for the name, difficulty and route line respectively, including terminators, followed by a four-byte route flag. The longest line is 24 bytes. The zero-day branch omits the day. The date strings preserve the original argument count, moving the day marker ahead of both digits. Only the two route labels per table move to the prompt pool, which now ends at 0x3970F0. The tested Story slot used the 0x25CDC0 path. The alternate 0x245514 display remains unconfirmed in live play.

Preview each command, then repeat with `--run` to test. The first two scripts copy a private card created by compare.py, while the third uses the Estate state from the second run. Substitute the local IDs when replaying elsewhere.

```powershell
py -3.11 tools/estate_test.py en_20261229_204652
py -3.11 tools/hq_test.py en_20261229_204652
py -3.11 tools/inn_test.py v0117_20261229_210205_hq
```

The slot run v0117_20261229_210151_slots checks a real save and isolated name, day and difficulty substitutions. A new Easy card in en_20261229_210151 was also saved and cold-loaded. Check v0117_20261229_210228_inn for the seven TIM2 planes in RAM, the map alert, the paused objective D1436.008 at 0x48FA06, and diagnostic states before the vertical school and mission screens. Foul and Reload triggers are untested. Physical PS2 testing remains outstanding.

## 0.1.16 Dialogue and combat labels

Preview `py -3.11 tools/speakers.py` and `py -3.11 tools/records.py`, then repeat with `--write` to regenerate the bilingual files. Preview and run strip_jp.py as usual. Use `py -3.11 tools/inspect_game.py --find E331E8A` to look up Saito Kenmotsu. The number field on speaker records is a roster ID. For HUD team records it is a team index. Regenerating the glossary uses the name table readings and approved names. The 256 translated labels have separate signatures even where their text matches.

The 224 fixed speakers use the native 58-byte name records and the 32 teams use 12-byte records as sources only. The repacked field messages end at 0x38DAA4. 0x38DB00 holds three relative 16-bit offsets per roster index followed by the team offsets and NUL-terminated English labels. The block uses 6,726 bytes before 0x38F620. The lookup code at 0x392700 occupies free space after the lesson pool. Name data, reading fields, native 0x1BAC70, save format, segment boundaries, file sizes and sector allocations remain unchanged in the executable. The new jumps and stack usage have only been exercised in emulation.

The subtitle path at 0x17DBC4 draws one full name. The combat message path at 0x1C08F4 uses the existing 32-byte stack buffer. The name lookup compares the whole dynamic string for IDs 0, 1, 2 and 13 against the original defaults and the Serizawa/Kimura pair, leaving unmatched text in the original encoding. The Legends player gauge uses the live roster ID at 0x1C86BC. Other names use 0x1C86EC, 0x1C9888, 0x1C9E50 and 0x1CB48C. Team display follows the native result of 0x1BA910, including the early Mibu alias. At 0x3929A0 the 18px horizontal ASCII path reduces the advance by one pixel for the new label pool and 0x49AAF8 gauge buffer. Maximum nominal widths are 98 px for the two top names, 76 px for allies and 96 px for affiliations before tightening. The 22px movie face is unchanged.

Preview these commands individually and add `--run` after checking the paths. Use the matching run IDs from your own system after replaying. The roster probe temporarily redirects four labels and a team to test tight spaces. It then selects each speaker in disposable memory, checks the name buffer at 0x1C08AC and replaces the active given name only in the last trial. It does not update the memory card.

```powershell
py -3.11 tools/replay.py
py -3.11 tools/field_test.py v0116_20261229_204603
py -3.11 tools/speaker_test.py v0116_20261229_204603 v0116_20261229_204649_field
```

The initial candidate passed the full 1,260-message field sweep. After correcting gauge spacing and the Legends names, the final build repeated the 26-message sample and the roster probe. The preceding version's instructions below describe the earlier pool layout.

## 0.1.15 Field messages

The lookup at 0x1C0950 returns the text address to 0x1C0864. It is called with the number in a1 of 0x1C0830. An ordinary NPC conversation takes the path through 0x19FA68 and 0x1A79F0, with the default selection in 0x1C0A00. For a named character, 0x1C0B80 adds 500 to the speaker ID. A mission override can take precedence. The name and the text use separate surfaces through 0x1CC650. The latter goes directly to the renderer at 0x16D7C0. A 48-digit line fit. The 50-digit test reached the right border. The field checker limits each of two lines to 48 printable ASCII characters and 432 pixels. It prefers two balanced lines for text wider than 317 pixels.

Prepare one decimal message number and English paragraph per line, in source pointer order. Use `Get-Content work/source/field-town.txt | py -3.11 tools/field_text.py town --show` for 0–239 and 501–573. Use `Get-Content work/source/field-combat.txt | py -3.11 tools/field_text.py combat --show` for all remaining nonnumeric text except the four opening records already in the project. Preview before adding `--write` and exporting through strip_jp. Full placement requires the approved lessons and both field groups.

Field rows are repacked in 0x37C3D0–0x38F61F. Each occurrence keeps its pointer slot. Identical final bytes share storage. The 1,920 numeric patterns retain their original text. All 1,800 in-range nulls, 20 padding words and the 41 range descriptors stay intact. Addresses remain word aligned. The last 12 replies, 562–573, use 496 bytes at 0x3926B4–0x3928A3 after the relocated lessons. The builder computes this boundary from the rebuilt lesson pointers and checks the free tail for unexpected bytes. The opening four messages now use the field area. The card pool ends at 0x3970C0, leaving 832 bytes before the width table.

No new EE instructions, archive allocations or executable segments are required for this build. The source field area was reconstructed byte for byte including all padding before insertion. A scan of direct addresses found no confirmed use of a moved field string outside the table. Indirect consumers, untested missions and real PS2 hardware remain risks. Retest trigger timing, minimap contrast, character identities and clue-based missions during progression.

Preview `py -3.11 tools/field_test.py v0115_20261229_202724 --all` then add `--run`. Use the same-build Story run created by replay.py. The test verifies live EE memory, watches the read at 0x33EDD0 for message 1200, and saves the pre-load state at PC 0x1C0998. In a disposable session it redirects that one lookup to each English pointer and watches the final character. PC 0x16D894 in the glyph loop read every final character. Twenty-six sample screenshots retain the original speaker and battle. These are layout checks. The unmodified Easy route separately exercised four live messages and save/load.

Local 0.1.15 runs under work/emulator/runs

- Field messages `v0115_20261229_202843_field`
- Profiles `v0115_20261229_202913_profiles`
- Restoration `v0115_20261229_202724`
- Easy and save/load `en_20261229_202724`
- Shogunate `v0115_20261229_202843_shogunate`
- Legends `v0115_20261229_202817_legends`
- Estate `v0115_20261229_202724_hq`
- Timeline `v0115_20261229_202933_history`
- Equipment `v0115_20261229_202933_equipment`
- Lessons `v0115_20261229_202933_lessons`
- Training `v0115_20261229_202817_training`
- Recruitment `v0115_20261229_202913_recruitment`

## 0.1.14 Profiles

The executable message lookup at 0x1C0950 walks 41 ranges at 0x343B40, each with an inclusive start and end, pointer array and -1. The terminator is at 0x343DD0. The number column in the local M.json and `tools/inspect_game.py --find M33EDD0` link each stable ID to the gameplay number. Of 5,193 words, 20 are alignment padding and 1,800 are null within a range. All 1,869 full-width numeric placeholders and 51 plain ASCII numbers equal their lookup IDs. These remain untouched and their triggers are unknown. The 1,453 other entries include 193 lessons and four translated battle messages. This classification supersedes earlier candidate counts.

IDs 0–239 use the array at 0x33EA10. The 214 active strings occupy an independent span from 0x37C3D0 to just before 0x37EC00. No other message pointer addresses this span. The 26 holes must remain null. The first translated battle message is 1200 at 0x33EDD0. Verify the actual ambient conversation and mission speech renderers before choosing widths. Later arrays share addresses, so moving one group independently could invalidate references from another group.

Preview `Get-Content work/source/profile-draft.txt | py -3.11 tools/profiles.py --show` with one numbered English paragraph for each active D1434 slot. The importer preserves LF and the literal backslash-zero terminator and wraps at 56 ASCII characters or 503 pixels, with four lines per continuation. Use `py -3.11 tools/profiles.py --labels` for the name, affiliation and style fields. Review both samples before adding `--write`. Export with strip_jp as usual. The retail record table starts at 0x36783C, stride 108. The date starts at +4 and ends within ten bytes. The names, affiliations and styles use verified zero padding at +14, +36 and +51. Four short list strings use gaps between executable hooks.

The list and heading call profile-only wrappers from 0x2281F4 and 0x2291E8. IDs 1 and 2 retain the original player name call. The duplicate reading line is hidden. The team wrapper at 0x3976E0 preserves the game's Mibu substitution via 0x1BA910. The list return address selects abbreviated forms in 0x397530. The detail view uses the full label. The 18 px face at 0x225BEC and line spacing at 0x229034 keep a 26 px pitch. T983 palettes 18, 19, 31, 32, 36, 37 and 38 remap the glyph fill and shadow. The tab atlas and completion counter are pictures 12 and 17. The counter retains the original digits and slash.

The call at 0x224B3C goes to 0x180330. The loader reads the decoded byte count from BUILD.TOC and rounds to 2,048 bytes. In the tested save D1434 at 0x909940 grew from 55,255 to 63,447 bytes. The allocation at base minus 60 grew from 55,296 to 63,488 bytes. The additional 8,192 bytes of heap and the real EE instruction patches need physical hardware testing. The archive stays within 16 sectors and T983 takes 255,423 of 262,144 bytes.

Preview `py -3.11 tools/profiles_test.py en_20261229_193431 --all` and add `--run` for the muted test. The script copies the save before loading. It checks the complete archive, opens the fifth entry and scrolls to the end. The optional sweep restores the list, sets 114 temporary unlock bytes at 0x48DF95 and re-enters the list. After opening the first profile, the sequence at 0x49B534 gives 114 one-based IDs. Right cycles them. The first three pages use 96-byte line buffers from 0xEF2D00. Continuations scroll through 0xEF2BE0. The test checks the page text, nonplayer names, affiliations and applicable styles. It leaves the original save and unlock state unchanged.

Local 0.1.14 runs under work/emulator/runs

- Profiles `v0114_20261229_200624_profiles`
- Restoration `v0114_20261229_200555`
- Easy and save/load `en_20261229_200555`
- Shogunate `v0114_20261229_200624_shogunate`
- Legends `v0114_20261229_200624_legends`
- Estate `v0114_20261229_200517_hq`
- Timeline `v0114_20261229_200657_history`
- Equipment `v0114_20261229_200657_equipment`
- Training `v0114_20261229_200717_lessons`
- Lessons `v0114_20261229_200517_training`
- Recruitment `v0114_20261229_200657_recruitment`

## 0.1.13 Recruitment

The lookup at 0x1BBC00 scans the 62 speaker IDs at 0x33DD80 up to -1, multiplies the row by four and adds a variant index. The invitation card calls it at 0x1D7D24. In Story the loaded table was at 0xA28D40, with a 0x2800 byte allocation at base minus 44. The 248 offsets remain relative. The archive shrank from 10,194 to 9,497 decoded bytes and from 5,452 to 4,854 stored bytes in three sectors. T963 uses 251,621 of 260,096 bytes. T981 stays at 1,643,696 bytes. No new EE patch.

Use `py -3.11 tools/recruitment.py --show` with 248 English lines on stdin. A vertical bar splits a two-line reply. One-line replies keep the trailing LF. Add `--write` after reviewing the preflight. The 22 px face advances by 11 px per ASCII character. A 34-character test corrupted the displayed text. Two rows of 32 characters fit at 0xEF3300 with a 96-byte stride. The importer checks both lines.

Preview `py -3.11 tools/recruitment_test.py en_20261229_192038 --all`, then add `--run`. Use a private Chapter 1 Easy save. The test checks the original English member in RAM and eight T963 planes. It invites the fifth ally and removes him. The optional sweep restores the same card-selection state and changes only the offset at index 112, comparing every nonempty line against its buffer. The portrait stays fixed. Do not infer that each ally has been unlocked. The first Legends deployment has no open slot to test the matching T981 plane.

Local runs for 0.1.13 under work/emulator/runs

- Recruitment `v0113_20261229_193537_recruitment`
- Restoration `v0113_20261229_193431`
- Easy and save/load `en_20261229_193431`
- Shogunate `v0113_20261229_193447_shogunate`
- Legends `v0113_20261229_193447_legends`
- Estate `v0113_20261229_193502_hq`
- Timeline `v0113_20261229_193609_history`
- Equipment `v0113_20261229_193609_equipment`
- Training `v0113_20261229_193503_training`
- Lessons `v0113_20261229_193624_lessons`

## 0.1.12 Training

Use `py -3.11 tools/training.py --show` with numbered lines on stdin. Each of the 45 rows starts with the decimal slot and a space. Use braces for headings, brackets for terms, parentheses for controls and a vertical bar for a new paragraph. The `--lessons` mode takes 193 lines in order. Inspect before adding `--write`.

D1435 retains 18 groups of eight relative slots, 99 empty. Each page has eleven LF-terminated lines including padding. The menu uses a 22 px face with 11 px ASCII advance and a limit of 25 characters. Color 3 marks gold headings, 1 green controls, 2 red terms and 0 resets. Pause highlights controls. The menu's line buffers begin at 0xEF2D00 with stride 96. The loaded data began at 0x8DE100 with a 10,240 byte allocation recorded 64 bytes earlier. Decoded size fell from 9,851 to 9,121 bytes. Stored size fell from 3,721 to 3,560 of 4,096. T984 and T997 use 70,858 of 75,776 and 15,893 of 20,480 bytes.

Three EE instruction changes in vwf.py suppress the duplicate vertical heading (0x263134 passes null) and select horizontal left alignment (0x263184 sets a3 to 2 and 0x263198 sets t0 to 6). The topic stays highlighted in the list. Pause already uses horizontal layout. Topic names start at 0x374CC0 with stride 48 and eleven Latin characters before the terminator and metadata at +12. The 31 references at 0x375200 point to 30 practice strings originally at 0x398108–0x398268. The last two topics share Event. Limit the others to 13 characters and 112 px despite the wider visible bar. The repacked pool ends at 0x39713C, leaving 708 bytes before the VWF.

The 193 pointers from M343830 through M343B30 address 192 distinct strings. The spear and gun warnings share storage. Repacked only the 14,352 bytes from 0x38F620 up to 0x392E30, retaining terminators and shared references. The last string starts at 0x3926A0. Maximum encoded length is 93 bytes with two lines of at most 48 visible characters and 432 px per line. No other absolute pointers to those original strings were found. Computed references and hardware behavior under word alignment instead of 16-byte alignment remain unverified.

Preview `py -3.11 tools/training_test.py` and then add `--run`. Repeat with `py -3.11 tools/lesson_test.py v0112_20261229_192027_training`. The second test starts each lesson from the menu state. The final two use D1334.000 and .015 with 19 references checked at 0x159F340. Local run directories under work/emulator/runs include the following.

- Training `v0112_20261229_192027_training`
- Lessons `v0112_20261229_192210_lessons`
- Restoration `v0112_20261229_192031`
- Easy and save/load `en_20261229_192038`
- Shogunate `v0112_20261229_192114_shogunate`
- Legends `v0112_20261229_192157_legends`
- Estate `v0112_20261229_192159_hq`
- Timeline `v0112_20261229_192310_history`
- Equipment `v0112_20261229_192239_equipment`

## 0.1.11 Equipment

Run `py -3.11 tools/hq_test.py en_20261229_183952` for the prior save or use `en_20261229_185632` for the current save. Add `--run` to cold-load a private copy and record Estate and Timeline checkpoints. Use the newly created folder name for the probes. This build's local commands are below. Preview first, then add `--run`.

```powershell
py -3.11 tools/equipment_test.py v0111_20261229_185621_hq
py -3.11 tools/history_test.py v0111_20261229_185621_hq
```

The first probe loads estate.p2s and sets the 70 inventory bytes at 0048D1F9 to 1 in temporary RAM. It enters Status and Equipment, opens every drawer with Square, checks the lines at 00EF2BE0 with a 96-byte stride and captures both views. R1 keeps the cursor at the lower right, so the second page runs in reverse. The test checks the 197 fields in ELF memory and the entire decoded member before and after viewing the cards. The acquisition screen itself is untested. No flags are written to the disc or card.

- Run `v0111_20261229_185742_equipment` matched 437 text lines. D1432 loads when accessing the submenus. Its 71 offsets remain relative. At 00A204C0, the allocator metadata 32 and 28 bytes before the member identifies the start and 0x3800 bytes available. The English text leaves 55 bytes. The original and English versions use the same seven-sector memory allocation in this test. Check the allocator again if another mode loads the member. The compressed file still uses four disc sectors.
- Functions 00189320 and 00189360 return names and acquisition conditions at 002B6810 + 70 times the item index, with offsets 0 and 36. They have 20 and 34 bytes including NUL. Function 001892C0 indexes 17-byte effect strings at 002B7C70. Preserve the 16 bytes between the two item strings and the internal row after the collectibles. A 19-letter wide-glyph name wrapped onto itself in a RAM probe. The caps are 18 letters and 158 px for names, 16 and 141 for effects, 33 and 295 for conditions. The condition width is provisional.
- For new drafts, pipe 70 lines of `name|condition|description` followed by 57 plain effect labels to `py -3.11 tools/equipment.py --show`. Review before using `--write`. The card allows 11 lines of 36 ASCII characters and 322 px each. The tool isolates blade lengths on the last line. Rebuilds consume the approved English JSON directly.
- Timeline probe `v0111_20261229_185654_history` passed all 39 entries. Cold boots are `v0111_20261229_185636`, `v0111_20261229_185717_shogunate`, `v0111_20261229_185759_legends` and `en_20261229_185632`.

## 0.1.10 Archives timeline

Run `py -3.11 tools/hq_test.py en_20261229_182528` to preview a cold load of the 0.1.9 save. Add `--run` to produce the timeline.p2s checkpoint. The local 0.1.10 run is `v0110_20261229_183949_hq`. For a new card on this build use `en_20261229_183952`. Other fresh boots are `v0110_20261229_184105`, `v0110_20261229_184142_shogunate` and `v0110_20261229_184219_legends`.

Run `py -3.11 tools/history_test.py v0110_20261229_183949_hq` with your own checkpoint directory. Add `--run` for a separate headless session. The diagnostic sets bit 0 and relevant chapter flags at 0048E007 for each event in RAM, then navigates with the pad. No progress is saved. Run `v0110_20261229_184030_history` matched the 39 date and title pairs, the 73 nonempty pages and all 24 chapter references. The ISO still respects the actual flags. The first menu title and first movie title were checked directly on an unmodified save.

To reproduce the English import, pipe lines of `index English text` in page order into `py -3.11 tools/history.py --show`. Use only the 73 nonblank indices. The importer previews the wraps and verifies the archive round trip. Add `--write` after review to create the local working file. Export the English subset with strip_jp.py.

- The 39 executable rows at 0036AC60 are 172 bytes each. The year and month are words at offsets 0 and 68. The era and title have 64 bytes each at 4 and 72. The last 36 bytes include two chapter selectors and progression metadata. Chapter names occupy 64-byte slots from 0036A8A0. The 33 movie picker titles start at 0036C6A0. These are separate from the 34 PSS files.
- The renderer limits the era and chapter to six characters and the title to 22. The detail screen uses 00394970 for its date and 00394990 and 003949B0 for its two formatted links. Keep color codes, line endings and argument order. The code at 0022B0D0 copies each page to a 512-byte stack buffer and can append both links. The link staging area has 32 bytes.
- D1433 remains at 009040C0. The engine counts line feeds in 0022B4E0, including a line per active route. The last line index divided by eight selects the layer receiving the chapter links. Fill nonfinal layers to eight lines. Avoid seven final lines with two links since that leaves a hole. Text buffers start at 00EF2D00 with 96 bytes per line and nine buffer positions per layer. Only eight are visible. The title and date start at 00EF2BE0 and 00EF2C40.
- History uses the previous 18-pixel Latin advances with 51 characters and 461 pixels as the conservative maxima. No new executable code or larger member allocations were needed. Physical PS2 testing remains outstanding.
- The 0.1.10 timeline checkpoint also has D1432 intact at 00A204C0 and D1434 at 00909940. Neither the Restoration opening battle state nor the first Legends dialogue state contained an intact D1435 or D1437. These two states alone cannot establish whether a table is used elsewhere.

## Headquarters in 0.1.8 and 0.1.9

0.1.9 fresh runs are `v019_20261229_182532`, `v019_20261229_182612_shogunate`, `v019_20261229_182653_legends` and `en_20261229_182528`. The new save works with `--save-run en_20261229_182528` for play.py. The separate `v019_20261229_182519_hq` test loaded a private copy of the 0.1.8 save. Its steps.txt and timeline.p2s are under work/emulator/runs. Use states only on the same build.

0.1.8 baseline runs are `v018_20261229_182131`, `v018_20261229_182209_shogunate`, `v018_20261229_182244_legends`, `en_20261229_182103` and `v018_20261229_182058_hq`. In `20261229_182141`, 0002.png shows the equipment hint split after “fo”. The 0007.png frame used a temporary in-memory substitution. The rebuilt hint is visible in items (local `../work/ui/hq-items.png`). Keep the 39-character, 330-pixel guard until the full dynamic ticker is mapped. T964.015–024 are fixed texture strips. E36D6B0–E36D830 and E393AB0–E393E60 use the game's font. Their replacements fit inside the original null-terminated strings. No new executable instructions were added for these menus.

T976, T980, T982, T983, T1061 and T964 retain all palettes and expanded sizes. T982 is uncompressed. The edited command planes in the 0.1.8 Arts check began at 008F64C0, spaced by 0C30, with identical .189 and .191 planes. See the 0.1.9 hq_test.py run for the repeated check. The alternate T1061 menu, populated equipment details, Auto results and later unlock states have not been played on this build.

For the next history pass use Estate → Archives → Timeline → Circle. The 0.1.7 `v017_history` diagnostic shows intact D1433 at 009040C0 and D1434 at 00909940. The first table has 21,294 bytes with 22,656 bytes between starts. Verify allocation and later buffers before expanding either table. The first two titles begin at 0036ACA8 and 0036AD54, 172 bytes apart. The era begins at 0036AC64. Inspect the layout before changing these fields. The first page has eight visible lines around x=80–545 and y=170–372, a separate centered date and title, and a scroll bar to the right.

## Legends introductions in 0.1.6 and 0.1.7

D1438 has 51 consecutive pairs of relative offsets. The second string is empty in seven pairs. To reproduce the bilingual working file from the approved export, use the commands below. Add `--write` to the final command only after reviewing the preview. A changed import is allowed only if the sole difference is line wrapping. Use `py -3.11 tools/title_cards.py` to preview the separate picture mapping and glyph compiler. Use strip_jp after both imports.

```powershell
$pages = Get-Content work/translation/en/D1438.en.json -Raw | ConvertFrom-Json
$pages | ForEach-Object { "$([int]$_.id.Substring(6)) $($_.en.TrimEnd().Replace([char]10,[char]32))" } | py -3.11 tools/narration.py
```

The first Legends introduction loads D1438 at 006D10C0. The object at 0113B8E0 passes the member to 00180420 at 00275F94. The two calls to 00275DF0 count rows for the travel distance. In this build only, the count step at 00275E38 is one byte and the wrap threshold at 00275DFC is 41. Every line ends with LF before that threshold. The renderer uses the original half-width, 11 pixels per ASCII character. The limit is 40 characters and 16 lines per page. Page two starts at row 17, even after a shorter first page. Build 0.1.7 balances each continued first page across exactly 16 lines. The measured travel is 360 + 24 times the number of line feeds plus one extra line. The event duration table at 00375A20 remains intact.

Preview `py -3.11 tools/scroll_test.py`, then add `--run`. It boots the ISO, checks the complete member in RAM and saves a checkpoint at the first lookup. For each event it restores that checkpoint and substitutes only the first pair of offsets in volatile memory. It checks every line on both passes in the 96-byte records starting at 00EF2D00 and checks the travel field at object offset 10 hex. The probe shares the first scene's timing and background. It does not verify event routing or play the full 51 scenarios. Use the standard Legends replay to check the natural first event and transition to the mission.

0.1.6 probe run `v016_20261229_180239_scrolls` showed the extra spacing. In 0.1.7 the probe is `v017_20261229_180806_scrolls`, with fresh boots in `v017_20261229_180806_legends`, `v017_20261229_180848_shogunate`, `v017_20261229_180927` and `en_20261229_181250`. The test state is version-specific. The title foreground and shadow are T1482–1565 in pairs, with duplicates in T992.003–004. T992.005 holds the scroll controls. T1417–1430 use picture 0 and 2 around a background in picture 1. Only the index planes change. Preserve every CLUT and original sector count. Hardware behavior of the patched counter remains untested.

In `en_20261229_181005` the first Circle after the fight arrived during loading. The D1320 check ran on the results screen. Adding 400 neutral frames to step 22 of the zero-based replay fixed the timing. The repeat from a blank card passed all 120 pointer checks at 014ED400, saved in the first slot and cold-loaded Chapter 1 day 1. For an isolated copy, pass `--save-run en_20261229_181250` to play.py.

Follow-up run `20261229_181409` and diagnostic state `v017_hq` used this copy. On the first day the six commands from top to bottom are T976.012, .009, .013, .008, .011 and .010. The T976.008 plane starts at 01737170 and the others are spaced by 0C30. T1061 shares five planes but has an Exit command in place of System. T982.187–192 were absent here. T976.002, .004, .001 and .007 are the stat labels. The help ticker needs separate investigation.

## 0.1.5 mission regression

Fresh runs in `work/emulator/runs` include `v015_20261229_174207_legends`, `v015_20261229_174246_shogunate`, `v015_20261229_174327` and `en_20261229_174414`. For follow-up checks use `py -3.11 tools/play.py $image --save-run en_20261229_174414` with the latest ISO. Add `--run` to use an isolated copy of the test save.

The 0.1.4 Legends trace locates the D1436 offset read in the routine at 00242200 and the preview draw call at 00240BEC. Story has the corresponding call at 001D451C. Both call a small wrapper at 003976B0. It scans for high bytes, leaving the native layout untouched if present. For English it selects horizontal left-aligned text before jumping to 001E26B0. The 22-pixel preview can break a word at 20 characters. Keep at most 19 per line and nine lines. Keep a final newline. The game clears 217 bytes per page at 0048FA06 and 0048FADF. The compressed member takes 13,364 of 16,384 bytes and expands to 33,725 bytes, down from 34,341. Physical console timing and unvisited mission layouts remain unverified.

Story run `20261229_174534` loaded a copy of the Easy save. See the pad steps in session.txt. From Chapter 1 day 1 choose the top command, then the first mission, Confirm, Down, Circle and Yes. D1436.008 is visible in preview (local `../work/ui/inn-brief.png`) and pause (local `../work/ui/inn-pause.png`) and was present at 0048FA06. The separate sword styles display still uses vertical Japanese. Use states `v015_story_select` and `v015_inn_pause` only for diagnostics on this version.

For the layout probes, see the separate `20261229_174235` run and `v015_legends_prep` state. The live table started at 006D10C0. Check its 628 count and D1436.452 offset 63A3 before substituting a different relative offset in the disposable session. D1436.232 fits on paper (local `../work/ui/probe-long.png`) and in pause (local `../work/ui/probe-long-pause.png`). The .036–037 pair advances with Left in preview and Right in pause. Only RAM was changed for those six captures. No claim of completing either mission is implied.

E394D50 is the first of 42 titles addressed by 51 pointers at 0036FB10–0036FBD8. The preparation screen uses T1148, with event numbers in T1147 and locations in T1159. T981 includes duplicate artwork, buttons and stats. T963 has shared Story equivalents. The intro calligraphy and the help ticker below the briefing are separate resources. After moving the title pointers the next free aligned address is 00396FE4, with 1,052 bytes before the VWF.

## Earlier battle observations through 0.1.4

The 0.1.2 captures are in `v012_20261229_165225_shogunate`, `v012_20261229_165305` and `en_20261229_165402` under `work/emulator/runs`. Use `py -3.11 tools/replay.py --shogunate` to preview the right-hand path and add `--run` for the 48-pointer regression. D1326 was at 013DF200 in this route, the same address used for D1319 on the other path. The script ID must be checked by contents.

Pipe a full English table to `py -3.11 tools/scene.py 1327 --show` using the target index. Use one line per slot with ~ for null slots and | for an explicit line break. The tool refuses a different preexisting translation. Review the displayed examples before using `--write`. Export with strip_jp separately. The game still owns the original timing, event numbers, script tags and branch order. Most decoded dialogue tables grew, so verify their heap allocations when reaching each scene. Retaining the original sector bounds alone cannot prove hardware compatibility.

The 0.1.3 runs are `v013_20261229_171113_shogunate`, `v013_20261229_171208` and `en_20261229_171248`. The exploratory Legends path is in `20261229_171913`. The fresh runs on 0.1.4 are `v014_20261229_172253_shogunate`, `v014_20261229_172341`, `en_20261229_172417` and `v014_20261229_172255_legends`. Each folder belongs to its own build.

The Legends test reads D1315 at 013E0240 and checks all 104 relocated pointers before and after ten one-second samples. D1315.005 occupies 460 of the 480 available pixels. D1438.000 is the preceding scrolling biography. E394D50 names the dojo trial. D1436.452 appears vertically in the preview (local `../work/ui/legends-brief.png`) and horizontally in the pause panel (local `../work/ui/legends-brief_pause.png`), with a copy at 0048FA06. Check both paths for ASCII and line breaks before expanding mission coverage. Item names and short conditions start at 002B6810 in 70-byte rows, in the same order as D1432. Preserve the adjacent fields.

- The opening battle reads M33EDD0 through M33EDDC. The English entries are individually relocated into the space after the card prompts. The next aligned address is 00396C80, leaving 1,920 bytes before 00397400. Untouched messages stay at their original addresses. The 1,504 non-numeric source entries take 60,894 bytes including terminators. The current allocation cannot hold translations for all of them. Before moving the entire pool, verify direct references and dispatch for other message types, particularly the color sequences at M343838 and nearby entries. The offline round trip alone does not establish those runtime properties.
- D1436.000 is copied to 0048FA06 in the observed mission. The pause screen constructs separate line buffers from that copy. Read it after opening Mission. The test limits are 22 characters and 190 pixels per line, eight lines, ending in a newline. The first description is 119 bytes plus a terminator. The member fits in eight sectors after compression. The game also stores longer originals, up to 207 bytes. Confirm the per-mission buffer allocation before raising limits.
- D1320 is at 014ED400 in the checked Easy route. The 120 relocated pointers account for the first 480 bytes. The archive member grows to 5,909 bytes in memory and 3,104 bytes on disc. D1320.037 is intentionally unchanged. D1316 is uncompressed and has 27 bytes to spare. D1331 has 57 compressed bytes left, D1317 has 67. Bounds failures require investigating the archive layout before increasing any allocation.
- The unlocalized slot text includes candidates E395340, E397A18, E397A28, E397B60 and E398550. Check expansion of the file number and player name before fitting English. HQ, route calligraphy, result screens and speaker-name graphics still need mapping. Screens and measured regions are in `work/ui/index.json`.
