# Editing the English patch

## Prepare a clean checkout

Use 64-bit Windows and Python 3.11. Put exactly one clean ISO at the project root. Compare its SHA-256 with the [supported disc](../README.md#apply) before extracting anything.

```powershell
py -3.11 -m pip install -r tools/requirements.txt
New-Item -ItemType Directory -Force -Path work/bin,work/output,work/source
```

Put [xdelta3](https://github.com/jmacd/xdelta) 3.2.0 in `work/bin/xdelta3.exe` and a 64-bit UCL 1.03 library in `work/bin/ucl.dll`. To build the library with MinGW-w64, unpack [UCL 1.03](https://deb.debian.org/debian/pool/main/u/ucl/ucl_1.03+repack.orig.tar.bz2) into `work/bin`. Run this command from the extracted directory containing `src` and `include`.

```powershell
gcc -O2 -shared -I. -Iinclude src/n2b_ds.c src/n2b_99.c src/alloc.c src/ucl_ptr.c src/ucl_util.c src/ucl_crc.c -o ../ucl.dll
```

## Edit a record

1. From the project root run `py -3.11 tools/records.py --write`. The source tables stay local under `work/source`.
2. Find the matching ID in [the English exports](../work/translation/en). Edit the `en` value using ASCII. Preserve IDs, source signatures, control codes such as `%pNNN` and required placeholders.
3. Check meaning against the original and the [glossary](../work/glossary/terms.json). Read for clarity and character voice, then proofread in context.

If you maintain separate bilingual working copies, edit those first and run `py -3.11 tools/strip_jp.py --write` to regenerate the corresponding English exports. This overwrites edits made directly to those exports. Only commit the English exports. Keep original script files, disc data, saves and captures local.

## Build and verify

Run the first command for a dry run. The second writes the patch and checks the decoded image. The third verifies the built ISO against the current inputs.

```powershell
py -3.11 tools/build.py --stream-delta
py -3.11 tools/build.py --stream-delta --write
py -3.11 tools/build.py --verify
py -3.11 tools/font_audit.py
py -3.11 tools/test_pipeline.py
```

Look in `work/output` for the patch and ISO. The screenshot index test requires the local capture archive and skips without it. Boot the new ISO in PCSX2 and check changed lines in context, including page breaks, alignment and clipping. See the [debugging guide](debug_tools.md) for details.
