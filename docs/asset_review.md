# Asset review

The coverage report counts 15,190 TIM2 pictures. The patch changes 1,076 pictures. Some contain multiple menu choices or frames of an animation. The remainder includes the characters, clothing, buildings, ground, paintings, lighting effects and numerous repeated images. A picture count cannot measure text completion.

The Day intertitle uses T988.000. Its digit cells remain intact. The English word precedes the number after both missions and Rest.

## How to check the inventory

Run `py -3.11 tools/inspect_game.py` and then repeat with `--write` to refresh [coverage.json](coverage.json) and the local picture index in work/source/pictures.json. Each picture has a member ID, ordinal, dimensions, format, palette size, pixel offset, group and translation status. Groups identify the surrounding resource family. Original means its image plane was retained. It does not guarantee that every pixel is free of Japanese.

The artwork review used contact sheets, grouping repeated image data to check the source pictures. For members 0 through 961, 11,196 pictures yielded 5,166 different nonconstant planes. The scan compares pixel data. An alternate palette can give the same pixels a different appearance. Selected panels were also examined with their original palettes at larger sizes. Later groups include portrait grids, 70 equipment illustrations, 58 maps, 110 location previews and 12 character illustrations. Eight map images have new floor labels. The 56 original pictures in the title card group are backgrounds.

## Original writing and symbols

The translation covers the text a player uses to navigate the interface and follow events. It preserves period calligraphy on buildings, banners, clothing and physical objects. Storefronts and the equipment art still look Japanese. The following examples give a reading aid for the signs, including ones repeated in multiple stages.

| Picture | Meaning or use |
| --- | --- |
| T0.000 | Font sheet with Latin letters, digits and symbols |
| T461.106 | Sake merchant's curtain |
| T467.096 | Ohagi, sweet rice cakes |
| T467.097, T489.114 | Iseya, a dry goods wholesaler |
| T467.099, T467.103 | Grilled eel |
| T467.101, T467.111 | Momo no Yu bathhouse |
| T467.104, T490.151 | Yodoya |
| T471.097, T489.112, T503.079–080 | Lodging, oil wholesaler and rice wholesaler |
| T475.144 | Fire warning |
| T480.093 | Rest stop |
| T489.132, T490.150 | Sake |
| T504.035 | Fushimi Magistrate's Office |
| T514.122 | Teradaya inn |
| T517.055, T517.060 | Lodging and meals |
| T522.025–028 | Calligraphy on interior panels |
| T962.012, T975.000 | Original title logos |
| T989.004, T989.006 | Decorative faction calligraphy. The active choice has English text. |
| T1195.002, T1196.000–002 | Small wooden notice, ornament and shop sign. The notice is indistinct at its original 64 by 64 resolution. |
| T1162, T1163 and T1566–1635 | Item illustrations retain book covers, inscriptions and background characters. Refer to the English item name and description. |

The name entry grid keeps all 48 input groups in member 1439 so that Japanese player names can still be entered and saved. The input screen opens with letters selected. Original name components, readings, substitution markers and the PS2 browser's Shift JIS icon title at E394C50 are retained for compatibility with Japanese saves and the console browser. Slot labels and menu text are localized separately.

## Additional checks

The executable scan keeps 43,140 broad candidates locally. Among the residual hits in the UI ranges are pointers, full-width digits, parts of default names and the middle of the translated chapter and day format. The stricter scan groups 844 hits in the coverage report. Some binary runs can decode as kanji by chance. They are left untouched.

Run `py -3.11 tools/check_assets.py` after extraction. It masks indexed pixels and palettes, excludes the known dialogue and reference tables, character input, the two fonts at 1166–1167 and the sound and movie banks. It checks the other member bytes for strings of at least four double-byte characters containing kana. In this disc revision the scan yielded 589 matches, 279 distinct. Inspection of these hits found binary sequences in model and effect data. No additional script table was identified. Shorter strings, custom encodings and drawings are outside this particular test.

The [film review](movie_review.md) documents the 34 PSS files separately. The soundtrack and voice recordings are unchanged. The subtitles accompany the existing images and dialogue. Background inscriptions and small writing within original historical maps and illustrations remain visible.
