# Fuuun Bakumatsuden — translation project

An English fan translation of *Fuuun Bakumatsuden* for PlayStation 2. It supports the Japanese retail disc **SLPM-65813, revision 1.04**. The original voices and movie footage are preserved.

## Contribute

Help proofread dialogue, playtest later chapters or report a menu that cuts off text. Join [Retro Trans on Discord](https://discord.gg/nZBZfTDfCP) or [open an issue](https://github.com/retro-trans/Fuuun-Bakumatsuden/issues). Please include the build number, route, chapter, steps and a screenshot. Keep disc images and saves out of reports.

## Play it

[Download the English patch v0.8.0](https://github.com/retro-trans/Fuuun-Bakumatsuden/releases/tag/v0.8.0). It covers both Story routes, Legends, training, mission briefings, menus, biographies, equipment and English movie subtitles. Some Japanese lettering remains in the original artwork and movies.

### Apply

In [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), choose **Automatic**, refresh the catalog, select the clean ISO and patch to **Latest**. For manual installation, download the patch below and place it in `work/output`.

| Source | Full xdelta patch |
| --- | --- |
| Japanese PS2 ISO, SLPM-65813 v1.04, 2,638,151,680 bytes | `Fuuun-Bakumatsuden-EN-0.8.0.xdelta` |

From the project root, with xdelta3 on your PATH and the patch in `work/output`, decode to a new file.

```powershell
xdelta3 -d -s "Fuuun Bakumatsuden (Japan) [PS2].iso" "work/output/Fuuun-Bakumatsuden-EN-0.8.0.xdelta" "work/patched-test.iso"
Get-FileHash -Algorithm SHA256 -LiteralPath "work/patched-test.iso"
```

| File | SHA-256 |
| --- | --- |
| Clean ISO | `31b133b71f438c6c9cbcddff5205fae6f4b005fddb7c04d8981b2d6a5d46109b` |
| Full patch | `d2f74f4b7ec2b908770453e9d886f2b25ba090d393cd05324aaf299208d0d310` |
| English ISO | `ce0321ebc222580d0454bc6342bc74252008522e922420ab5dfd73cd2f10ee1a` |

Open the English ISO in PCSX2. Back up your memory card first. The patch preserves the save layout and testing used copies of existing in-game saves. Start the new build from boot and load an in-game save. Emulator save states retain the previous version's code and text.

## Check the translation

[Browse the English records](work/translation/en) or compare them with the local extraction by record ID. After building, run `py -3.11 tools/font_audit.py` to see the widest lines and available space for each type of text. See the [latest measurements](docs/font_metrics.json).

## Translate it

Follow the [editing guide](docs/editing.md) to set up the tools. Extract the tables, edit the `en` field in the corresponding English export, then build and check the disc.

```powershell
py -3.11 tools/records.py --write
py -3.11 tools/build.py --stream-delta --write
py -3.11 tools/build.py --verify
```

## What is here

| Path | Purpose |
| --- | --- |
| [English exports](work/translation/en) | Reviewed English strings and source fingerprints |
| [Glossary](work/glossary/terms.json) | Names, ranks and terminology |
| [UI index](work/ui/index.json) | Screen regions for local captures |
| [Movie cues](work/ui/movie_cues.json) | Subtitle timings and placement |
| [Tools](tools) | Extraction, patching, font rendering and regression checks |
| [Documentation](docs) | Translation notes, asset coverage, credits and debugging |
| [Changelog](CHANGELOG.md) | Development builds and checksums |

## Using these tools

The tested environment uses 64-bit Windows, Python 3.11, the [pinned packages](tools/requirements.txt), UCL 1.03 and xdelta3. See [setup and editing](docs/editing.md) for paths and [debug notes](docs/debug_tools.md) for emulator tests. Game files, local captures, emulators, saves and built patches are excluded.

## Do not sell this

Keep this fan translation free. Please do not sell the patch or distribute patched game images. Players supply their own copy of the supported Japanese disc.

## Credits

| Role | Credit |
| --- | --- |
| Project lead | pow |
| Translation, tooling and playtest assistance | OpenAI Codex |
| Original game | Genki and the [game staff](docs/credits.md) |
| Typeface | Noto Sans, [SIL Open Font License](tools/fonts/OFL.txt) |
| Testing and patching | PCSX2, UCL and xdelta3 |

## Status

The [coverage report](docs/coverage.json) and [translation review](docs/translation_review.md) track the English work. The English ISO in v0.8.0 matches test build 0.1.55 byte for byte. That build passed 54 checks in the project workspace. All 9,624 records were verified against the rebuilt disc. The widest dialogue entry from each of 28 tables was tested in PCSX2. The font audit measured 12,581 nonempty lines.

Playtesting covered both openings, early Story missions, Legends, Training, Versus against the CPU and Solo Challenge. Some locked screens were checked with temporary emulator data. Later routes, multiplayer and physical PS2 hardware still need testing. Human proofreading is welcome. See the [changelog](CHANGELOG.md) for individual fixes.
