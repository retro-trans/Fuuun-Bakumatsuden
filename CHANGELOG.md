# English patch changelog

## 0.8.0 · First public English patch

- Added a full xdelta patch for the original Japanese PS2 ISO (SLPM-65813 v1.04) and support for Retro Trans Automatic.
- Includes Story, Legends, training, menus, briefings, biographies, equipment, movie subtitles and the proportional Noto Sans layout from 0.1.55.
- The English disc and patch bytes match 0.1.55. No previous public version is required.
- ISO SHA-256 `ce0321ebc222580d0454bc6342bc74252008522e922420ab5dfd73cd2f10ee1a`
- Patch SHA-256 `d2f74f4b7ec2b908770453e9d886f2b25ba090d393cd05324aaf299208d0d310`

## Repository setup

- Added contributor and build instructions, credited pow as project lead and linked the Retro Trans Discord. The game build remains at 0.1.55.

## 0.1.55 · Local test build

- Cleared both reusable Versus fighter rows before writing a name and date. Scrolling past the two occupied slots now leaves clean empty entries.
- Retested Story, Versus, Solo, Legends and Estate. Checked the widest dialogue from each of 28 tables in PCSX2 and measured 12,581 nonempty lines from the disc. See the playtest report (local `work/playtests/Font-20261230-083443/report.md`).
- ISO SHA-256 `ce0321ebc222580d0454bc6342bc74252008522e922420ab5dfd73cd2f10ee1a`
- Patch SHA-256 `d2f74f4b7ec2b908770453e9d886f2b25ba090d393cd05324aaf299208d0d310`

## 0.1.54 · Local test build, superseded

- Cleared the Story save list before redrawing each recycled slot. Applied proportional advances to the rotated mission, school and character strips and measured right-aligned ASCII values by pixel width.
- Reproduced the separate Versus redraw defect after the Story fix.
- ISO SHA-256 `95d05cf23c69ac7b13f6356a0d56f594af5e6eee5d1014daa793181f6c873486`
- Patch SHA-256 `da6c486118af3bda7e4a8a8a8f31826deba4022c541d7cd336b95a178aa397c9`

## 0.1.53 · Local test build

- Measured Noto Sans advances separately for horizontal menu and dialogue text. Removed the added two pixels per dialogue character and the extra compression on gauge names. Updated centering and kept vertical roster labels within their original height.
- Compared the decoded font and advance table against seven PCSX2 samples (local `work/ui/spacing53.html`). The first dialogue line shrank from 423 to 339 visible pixels.
- ISO SHA-256 `8ef3b3632257bdb56f25b91e3cd52dd8aee157c6f1f6f65a2ad38e14c8604893`
- Patch SHA-256 `889f8a01f660ed1a98aaf9c6e0a3b3e3381409c8284eff89472128c16aba30f4`

## 0.1.52 · Local test build

- Corrected the bit order of three-bit pixels that cross byte boundaries in the small Noto Sans font. Adjusted the weight and outline for prompts and menu hints.
- Checked the opening route through the first battle in PCSX2. Added eight comparisons (local `work/ui/noto52.html`) and applied the same bundled font to the offline playtest gallery.
- ISO SHA-256 `5ba9ae98d26e814fed23293ca148d2844ea2deac109b25ab318ce6eae86c7083`
- Patch SHA-256 `cdeb59428df7a7c71016b6f8b6a5a8e2bd1dedf8c95a8f07d37c2a2afc9cf429`

## 0.1.51 · Local test build, superseded

- Switched the English label textures, caption art and two half-width font tables to bundled Noto Sans. The first emulator pass revealed uneven vertical strokes in small text.
- ISO SHA-256 `c6e37d99273ddac735d3529b93fe916129f03d0ee57b2a2cd0e2ef3ab385ade5`
- Patch SHA-256 `2f8475c76675b666f0cf9dc6f6530fe4cea5f78c25f135b6716b7b32196e96e0`

## 0.1.50 · Local test build

- Improved contrast on The End after declining a Story retry. Used the existing palette and checked both lines against it.
- ISO SHA-256 `2dee8c181174059d8d5f6e35cc0293428a72b0daa93944f7dea6a3fccb8c2be6`
- Patch SHA-256 `ecdf0ce0177bf331ed72133d117c1eb91727b468742f94bed1abf12e3a36b1a6`

## 0.1.49 · Local test build

- Show the translated default player names on both Solo saved-fighter screens. Leave the save and custom name fields intact.
- ISO SHA-256 `3ffe2f803ff92e608c2dd926f571cd16c90bc76c3a49a8f5658a1498fc061911`
- Patch SHA-256 `8803c1ad66451ebfbeb8ce1323b525f2f8a9f1b65ba4ebf5ca4c417e180b684a`

## 0.1.48 · Local test build

- Translated the day transition after missions and Rest. Retained the brush digits and the four original palettes.
- ISO SHA-256 `baaa814cfd6e94f4212f0a7a087c380ddb877a5c80509ad36a505c376ed9cc82`
- Patch SHA-256 `0d5524d7d201d81c4d907ce6aef865ae2ceb5e16051f67d73a63f7c7de7148ae`

## 0.1.47 · Local test build

- Shortened both route names on the saved-fighter picker to leave room for two day digits. Kept full names in Story.
- ISO SHA-256 `8971382b39d3d00f018301fc11c4a56f4fde0fef4ec2aa110b9839ca895de8fd`
- Patch SHA-256 `fcc8d79b466b5aa3073c0fc1c5551e69ba1d06709093e1685c90d7352ca08ba5`

## 0.1.46 · Local test build

- Fixed the Auto prompt and its completion message in Edit Arts. The warning explains that the reset affects current techniques and the result names Forms and Draw Skills.
- Aligned both condition labels in the Skills viewer so opening on a locked move no longer draws two different captions in one place.
- ISO SHA-256 `69ab9416c18978dc6860ddedca619aff8f1fb9d570d9bf70d0ec107592880d64`
- Patch SHA-256 `e56bd2828b5c59edb75f84014a6d10267c09742cac71c93af5435a791f74c98b`

## 0.1.45 · Local test build

- Widened 12 Versus and 10 Challenge style fields so Hokushin Itto and Tennen Rishin fit in full. Checked the 22 source rectangles, English style lengths and rebuilt layouts.
- ISO SHA-256 `a13be564f288a8d25ad1ae15b897e078b92459955ad011d6af34b49c1650a6eb`
- Patch SHA-256 `0c4d6e96017693669dbff761d5baab7a2dcfb33e5a9d5608ae0277a19103bc1b`

## 0.1.44 · Local test build

- Replaced the clipped Blade Clash pause option with Clash Bar. Matched Rumble to System. Both audio meters now use minus and plus at all eleven levels.
- Guard the ten-character pause limit and verify meter lengths, glyphs and fill cells.
- ISO SHA-256 `2882d0446645cc52bcd618d4e1f92d06b90a420dcf9f56c5b1474a97cfbe2704`
- Patch SHA-256 `33e740fed53ab17dec213972f13a4f1142be9e8ee630293b652037785dda8637`

## 0.1.43 · Local test build

- Shortened scrolling controls, Names and Blade Clash help and added a settings ticker regression check. Superseded during the playtest by 0.1.44.
- ISO SHA-256 `14fa5d0c1a36bf2019baa4632b3493520d64e6f24bcb409b5e24622cd37bc9d5`
- Patch SHA-256 `c4f51e30c7445212c0f6812c4985b250895e35d0c2afe44d8103528479f2d9fe`

## 0.1.42 · Local test build

- Corrected T1081.017 so the person under escort belongs to the speaker's domain. Added his provisional name to the glossary.
- Verified 9,623 IDs after applying the patch to the clean disc. Passed 42 offline tests. Started a new Restoration game, completed the opening fight, saved and cold-loaded Chapter 1.
- ISO SHA-256 `b338f8b21225617fbf4a5e89c616e4bc4bac5c90c8563448647c9f97943ec9db`
- Patch SHA-256 `0c7ae2ac3bc6bd4ff014f6fbac71395265fa9fbaaf8daa2392589ddb0d1f8f00`

## 0.1.41 · Local test build

- Added two overlapping remarks in E11. The patch now has 421 captions. The six cues in this argument passed the emulator pixel checks.
- Reapplied the delta to a clean disc and verified all 9,623 translated IDs. Passed 42 offline tests. Checked seven slot variations and Status using a private copy of the 0.1.40 save.
- ISO SHA-256 `f5e6cae18684fbaa08edfcce149ccded84191c4a98027e0d520c9995a8a40d99`
- Patch SHA-256 `408302c0d8e1ba59db2f22fe0e8ea36b36a3ab553b3171df3c51fef118f4fba5`

## 0.1.40 · Local test build

- Translated the unused D1320.037 note, bringing the dialogue tables to 3,369 of 3,369 nonempty entries. All 4,569 source table records now have English.
- Added staff, voice performers and historical sources to the credits. The 419 captions in 27 films fit the existing 40 KiB allocation. Added an English staff guide and classified the 15,190 TIM2 pictures.
- Matched 9,621 IDs in the rebuilt ISO and passed 41 offline checks. Verified all 53 credit overlays in PCSX2 and saved and cold-loaded Chapter 1 on a private card.
- ISO SHA-256 `43e8d6a786862942a60c29814dcb52199d42e6a90a7df39ab42a3dbc32b9f5f4`
- Patch SHA-256 `eb7897815e9a47e1ff4f151e302366792d9aaf697a374fe9df81fdbf8595298f`

## 0.1.39 · Local test build

- Translated 18 early presentation and menu pictures. Added the release date, Edit Arts help, mission list, escort briefing, roster, Fame and results.
- Reapplied the patch and matched 9,594 IDs. Passed 41 offline tests and checked the Shogunate prologue and opening dialogue in a fresh boot.
- ISO SHA-256 `3c172fcf4580fde6febeefe1fadeef91c545efdd9f0a802b1e6d022cf23e037f`
- Patch SHA-256 `4600195b7393e9b59683a6e6e4f383c9f42cfaf1e0ff63d7c8ce6b5b8d5a0eec`

## 0.1.38 · Local test build

- Replaced overlapping background words with a question mark for Auto and three dots for Others. Translated 21 alternate HUD, controls, pause and mission images.
- All 9,576 records matched the patched image. Passed 40 offline tests, including button and padding preservation. Fresh Solo Challenge and Versus sessions reached battle and confirmed the corrected grid.
- ISO SHA-256 `6c2e9b3ef4d5d15b4284389f48eef29af1e2c23f9724f0e6c432c67b24364dad`
- Patch SHA-256 `c0e70a2cdbc68fc0bd28ba53f2c279655a1c47dc8cbca9e463252ccfa061da69`

## 0.1.37 · Local test build

- Added 26 secondary labels and graphic layers, including two-player team names, a retreat marker, equipment stamp, end card and alternate mission overlays.
- Rebuilt and matched 9,555 records and passed 39 offline tests. Fresh Solo and CPU Versus boots reached combat. The first character grid shows overlapping words on two background badges.
- ISO SHA-256 `8e4ac8db7fff1b9b1f33e16bb53a094befd6668d78b6871f9b442b5adf9529db`
- Patch SHA-256 `26ee3efa91f99aa009bf9cbfd3f62cff662f1093dae1b895fc5f318942ec69f0`

## 0.1.36 · Local test build

- Added proportional English lettering for the 169 event target rows. The dynamic text uses existing speaker and team translations. Adjusted word spacing in the special mission alert.
- Rebuilt 9,529 records from the delta. Passed 38 offline tests and a fresh Legends boot. All four 4-bit planes matched expected pixels for all 169 target substitutions on the dojo panel.
- ISO SHA-256 `0a2260e1d50e3a93f6f19a01f955f7435aa8a4346359c8dc67ad1d6855335986`
- Patch SHA-256 `257d562856a4dbd0a171c90b328dc676e78fd8990b495f8c7e4c13bde02c5845`

## 0.1.35 · Local test build

- Added 69 graphics across 30 archive members for mission orders, costume rewards, a special mission notice, locations, time transitions and tournaments. Three tournament name readings remain provisional.
- Verified all 9,529 records after applying the delta. Passed 37 offline tests and reached the Legends dojo on a fresh muted boot. The dojo sign and order are English. Dynamic enemy labels still use Japanese and the special alert needs more space between words.
- ISO SHA-256 `2c1e8d8cf369643baf51ef5e2e8df03d47f81a805247c82e75e8ff6ba4a6c031`
- Patch SHA-256 `27c5202edd9e051232f83a27cb8dc219fc67b02a7b504053b771a881b7b2486b`

## 0.1.34 · Local test build

- Kept unchanged player name components in English on the save list and field speaker line. Added two equipment aliases and a hidden equipment label. Matched the blade clash option and Choshu caption to existing UI wording.
- The first candidate failed verification because the name routine overlapped the ranking routine. Moved it and added a preflight check for overlapping code. Verified all 9,460 records after applying the new delta. Passed 36 tests, a fresh Restoration boot, seven slot cases, a 26-message field sample and all 224 speaker lookups in muted PCSX2.
- ISO SHA-256 `22013ed5edaa9cca40ee2c5e43232d35f01b898ae603e10137e2c4c8046bdab1`
- Patch SHA-256 `82dcb997b6d7d5f0a3844110834a1754aac81a9aafecbe3ef41bb684585e0c44`

## 0.1.33 · Local test build

- Added 43 secondary menu, slot and diagnostic entries and eight captions in the black bars of the movie thumbnails. The archive fits in 154 sectors with its original pictures, palettes and dimensions intact.
- Applied the delta to the original image and matched all 9,457 entries. Passed 36 offline tests. Loaded a private Chapter 1 save in muted PCSX2, then enabled 33 movies in a separate RAM test and inspected the six gallery pages. The secondary labels remain untested in game.
- ISO SHA-256 `cb739a2c999d5abf0be8d252d1f8ee01653de9fcb481ee27073c71b7b1b09c34`
- Patch SHA-256 `1fdef5b07cec5be0d48fc7e650f4147055eedf7b11aff1884b923c390d843fd0`

## 0.1.32 · Local test build

- Added 25 English speech cues in eight ending films and translated the headings and company labels on all 27 credit cards. Added an [English voice cast list](docs/movie_review.md). Some crowd lines, Japanese names and writing in the original images remain unresolved.
- Reduced the movie glyph stride from 128 to 96 bytes. The expanded script fits in the same temporary 40 KiB read. Movie and voice files remain unchanged.
- Decoded the delta from the original disc and matched 9,406 English records. All 34 offline tests passed. Two fresh, muted PCSX2 sessions selected films through temporary TOC substitutions. Checked all 52 new cues and the 17 Restoration Chapter 1 cues against video memory. Normal endings and physical PS2 playback remain untested.
- ISO SHA-256 `63e3ccaceef48d8f6d9f7982138085301d8f0d1e543cb5b169640856844b4b72`
- Patch SHA-256 `26618815ddea9df65a5b59048a28af08f7123a45ae886b2aba3fe60c39df30a3`

## 0.1.31 · Local test build

- Added 211 narration cues and 59 captions for artwork, portraits, places and historical documents in both Story prologues and the twelve chapter histories. English captions now cover all 18 historical films.
- Enlarged the temporary movie payload from 28 to 40 KiB inside the same archive allocation. No PSS data changed. Physical hardware and normal later chapter transitions remain untested.
- Verified all 9,354 records from a clean patch decode. All 34 offline tests passed. Two fresh muted PCSX2 sessions reached the English Story movies and dialogue. Restoration also reached the battle and mission panel. A separate temporary movie selection checked all 341 cues in video memory across 18 films, including all 18 returns to title.
- ISO SHA-256 `156501bddc2b41ac2ba9a85fec695d50f61d79a60637d8b54b86a44a09dbd3ec`
- Patch SHA-256 `69cf869d4e7ab9641ae19d13d314111ee1c85f92ca392f9efca63e5f4e4da426`

## 0.1.30 · Local test build

- Added 71 English cues to the Forbidden Gates, Second Choshu Expedition, Toba-Fushimi and Hakodate movies. Narration appears below the picture. Map keys, portraits and artwork titles appear above it. All 34 original PSS files match the source disc.
- Added a 28 KiB read before movie playback and drew the captions in decoded video memory. Numeric diagnostic labels now use “No.1234” to free executable space. The extra read, heap use, display margins and timing need physical console tests.
- All 34 offline tests passed. Decoded the patch against the original and verified 9,084 records. A fresh muted PCSX2 test selected each briefing in place of the opening in RAM, checked all 71 cues in video memory and returned to the title each time. Normal mission triggers remain untested.
- ISO SHA-256 `c236223a479cc419493733c47a3bb00542b141603548736ab8ef21815a87bf00`
- Patch SHA-256 `cc6bcf466ed59f864d3ab274abba0565f63799c5adcd1e62d830bee823eecde5`

## 0.1.29 · Local test build

- Corrected both pairs of capture banners. Each word stays inside its half during the split animation. Verified the actual display in both failure variants and both success variants. All 33 offline tests passed, including new checks for the sampling boundaries.
- Rebuilt the disc from the original and verified 9,013 English records. A fresh muted PCSX2 run reached the Solo results menu. A separate RAM test verified all 56 move IDs and their group panels. Normal combo triggers and physical PS2 operation remain untested.
- Indexed all 34 movies and counted 58,601 decoded frames. Dialogue, embedded captions and credits still need review. No movie or sound data changed.
- ISO SHA-256 `b0b97fa8c1b84aa85da02caf61456b8b8ba207f9b302c1fc307258ef657cd3aa`
- Patch SHA-256 `7b33b0a2278eee0b9ce9dc782eddeb01f8ba8e4795f6acf03ddcefe81c3a5c3d`

## 0.1.28 · Local test build

- Translated 57 combat banners and 33 group headings, including both sets of capture outcomes. Matched the art against Edit Arts and the native move table. All 33 offline tests passed. The verified clean-disc delta produced 9,013 matching records.
- A fresh Solo run produced the test state. A separate RAM test loaded the graphics for all 56 move IDs. The split Capture Failed animation clipped both ends of the text. Corrected in 0.1.29.
- ISO SHA-256 `11e51da94934f2aec05cb0776667a3ac8e7b8e4a703cce2fac9a766a62881d94`
- Patch SHA-256 `02f95e1b24e25c9657cb061a8cc4194b19b81f726dfa12325bc0b27d5107cea4`

## 0.1.27 · Local test build

- Translated the third loading graphic, the results ranking header, System → Screen, both halves of a TV color chart and two development notices. Kept the native button symbols, texture dimensions and palettes.
- Verified the clean-disc patch and 8,923 inserted records. All 32 offline tests passed. Three fresh, muted PCSX2 sessions confirmed the corrected loading graphic, Versus against the CPU, all five Solo briefings, the end-of-run rankings, all four retry menu choices and screen positioning. The color charts and development notices were checked offline.
- Still pending are two-player modes, completed Challenge runs, more embedded graphics, movies and later routes. The new display code has not been verified on a physical PS2.
- ISO SHA-256 `e8e15c41b7203f42fc57991d8a8e5daad932d21f4151aca8017113dc1231f20c`
- Patch SHA-256 `3d9527f6119efab0ddf6725c7b8493cd92cfa7d1c4057a8e206caafb9380f1dd`

## 0.1.26 · Local test build

- Added 25 graphics for Challenge results and retry choices, the Versus clock, two loading screens and a TV color chart.
- All 32 offline tests passed. The delta reproduced the ISO with 8,916 matching records. Both modes reached combat. The Versus timer displayed “Time” and “sec”. Ending the Solo run revealed a separate Japanese ranking header. The title route used a third loading image, and System → Screen opened a position adjustment panel instead of the color chart. These findings prompted 0.1.27.
- ISO SHA-256 `a6104810977d3bca9192ab53f28991fb9e11b1112cc975b4912d6ef5364aaba2`
- Patch SHA-256 `4b3a11a5764619266b1e0ec2efbaf004f292a4ec314f8c755f89ddcbbf7dbf06`

## 0.1.25 · Local test build

- Corrected the 0.1.24 access report. Versus against the CPU and Solo Challenge are playable on a fresh profile. Some individual fighters are locked. Added ten executable labels and 35 pictures for selection, rankings, fighter cards and match setup.
- Reused Story mission names, corrected briefing orientation, shortened long fighter names on narrow lists and translated default names at display time. The original ranking data and save format are unchanged.
- All 31 offline tests passed. Verified the clean-disc delta and all 8,891 records. Both fresh, muted PCSX2 sessions reached battle. Checked all five Solo briefings. Loading, the Versus clock and results still needed work.
- ISO SHA-256 `d7b4e06b251c2b1c0f7fafef771f721b8def8ec239306c88c4f18321bec1926e`
- Patch SHA-256 `174ced51dcfe3698a2d7908966c370a0f0cb8c08d4d3dfe0f14876945befc39a`

## 0.1.24 · Local test build

- Raised the Legends names to clear the sword model. Added 51 graphics, including ten Versus and Challenge headings, prompts and button legends, plus 41 shared battle, mission and selection images. The English labels preserve the original palettes and controller icons.
- Rebuilt the clean disc using the patch and verified all 8,846 IDs. All 30 offline tests passed. In muted PCSX2, cycled through four starting portraits, checked the introduction, preparation screen, briefing, deployment, dojo fight and pause panel. Used private RAM substitutions for all twelve names over the same model and the two widest names in the header and team strip.
- The initial lock assessment was incorrect. The labels were checked offline here and tested in play in 0.1.25. Other Legends stories, movies, endings and real PS2 behavior still need verification.
- ISO SHA-256 `c6e4798d9de52ccaba841db9d1e55f8e1274e600490ae6baf72e5fee992081df`
- Patch SHA-256 `3a3d22fbda02cb56b6f24442d993a9aa484b3d22d8eedbea084712cde3f0a60f`

## 0.1.23 · Local test build

- Added 39 Legends graphics covering twelve character names, a duplicate Ryoma name, selection, preparation, mission and team menus. Switched two display paths to English names and rotated the name and school on the narrow deployment card.
- Verified 8,795 records against the rebuilt disc. All 29 offline tests passed. Played Ryoma’s opening through the dojo challenge in muted PCSX2. A layout test over Ryoma’s model showed that his sword could hide letters on the lower line of longer names. Corrected in 0.1.24.
- ISO SHA-256 `8b68f908788246d8fd732c49961b596eb2ea7f13d2fed2bce2b9c647f9a2c51e`
- Patch SHA-256 `a8d200cb6ffd8bde79ca48da2cf1c1fc6152073f0af183c39c754486f9fcedf9`

## 0.1.22 · Local test build

- Added 1F and 2F labels to eight two-level mission maps. Fixed ally names reverting to Japanese when scrolling through combos. Rebuilt from the clean disc and verified all 8,756 translated records.
- Checked both Story openings, custom name entry, mission results, Chapter 1 save and cold load, the Estate, the inn and Ryoma’s Legends opening in muted PCSX2. Confirmed the inn map in memory and on the briefing screen. Scrolled to Tanaka Shinbei and back to Okada Izo. Checked all 492 action names, 56 team moves and 14 help panels through temporary substitutions in private emulator memory.
- Verified unchanged combat data and map pixels outside the floor labels. Confirmed all 18 original Edit Arts prompts and six menu graphics recovered during translation match 0.1.20 byte for byte. Later unlocks, physical hardware and the other seven maps in play remain unverified.
- ISO SHA-256 `42d0c411b7b2fed1baff70456667db13a7c4bba6868d0aff024f434c67389172`
- Patch SHA-256 `d1bc6dfc72522c3fa29cc680b6341674c034d8f4b954233ed1e5b79829b3eaab`

## 0.1.21 · Local test build

- Added 598 executable entries and 59 menu graphics for Edit Arts. Translated 492 action names, 56 team moves, 14 help panels, formation requirements, counters and skill cards. Adjusted the small stance strip so Sheathed fits. Some move names are abbreviated to fit 12 bytes.
- Applied the delta to the clean disc and verified 8,748 records. All 27 offline tests passed. Temporary display substitutions in muted PCSX2 confirmed the action and help strings. Scrolling exposed two more ally-name lookups that still displayed Japanese. Fixed both in 0.1.22.
- ISO SHA-256 `9c1cc7049511d401d12b05a0fd3ad7f09efb4f7e382f32003168b07cfeb5d9d2`
- Patch SHA-256 `d8eaf0fe6997b520e90e152f3243f5a98b88884bc2dc6ed2286f468310b82738`

## 0.1.20 · Local test build

- Translated 51 additional copies of the mission-complete and mission-failed banners, results and reward artwork, Edit Arts school names, stance labels and badges. The opening victory event now draws the English T1396.000 banner. Checked the actual frame and added a screen-size check for that text.
- Applied the xdelta to the clean disc and matched all 8,091 records. Verified all 51 copies against their source images and English replacements, including their palettes.
- Tested both Story routes, the four-letter custom name ABCD, results, Chapter 1 save and reload, Legends, Estate, the inn and all five Edit Arts submenus in muted PCSX2. Some skill cards, combo conditions, map floor labels and movie text remain Japanese. Sheathed appears clipped in the small stance strip. No physical PS2 test.
- ISO SHA-256 `60483ab9aec9c138cbac36686a006a43d385075f8595c2c4c6ac8202757f9950`
- Patch SHA-256 `9d49f785763c68e0fbb267139670f8987dd2538f9e47a296f0126816b5d64c50`

## 0.1.19 · Local test build

- Added 44 executable entries and 85 graphics covering Story paths, both default names, the input group grid, mission banners, results, areas and sword schools. Both name fields open on ABC. Preserved native four-character fields, Japanese character choices and original default save values.
- Applied the xdelta to the clean disc, matched 8,040 records and passed 25 offline tests. Replayed both Story routes, Legends, save and reload, Estate and inn. Tested training, recruitment, profiles, equipment, field messages, speakers, timeline and boards. The first mission still drew a separate copy of the Japanese victory banner, fixed in 0.1.20.
- ISO SHA-256 `fa320861dae25c1be894c225df22ca02d8541eb19fb97678358a0feff52f7e1d`
- Patch SHA-256 `048895a2d9bb6897b9aae52b25eb328bd39efd4374704aa492c6c28ea6b37e60`

## 0.1.18 · Local test build

- Translated 146 mission titles, 27 school, stance and mission labels, and two Styles to Learn graphics. Rotated the 22-pixel English face on the wooden boards. Reused the short Status names on recruitment cards. Expanded Center to six letters by sharing the available texture space with the style field.
- Verified all 7,911 inserted records, the clean-disc xdelta round trip and 24 offline tests. In private PCSX2 sessions, matched the pixels of all 146 titles and checked the text for all 26 style and stance combinations. These checks substitute individual fields in the first five missions and on one invitation card. Later events and physical PS2 play remain untested.
- Replayed both Story openings and Legends. Tested save and reload, Estate, the inn mission, recruitment, equipment, training, profiles, Timeline, speaker names and field messages. Kyoto calligraphy, map floor labels, name entry, results and other UI still need work.
- ISO SHA-256 `278b0161aa5132724f01b3aae647ff9ae933707aab343a6485a8d878becef756`
- Patch SHA-256 `d3ab4e1f4af3e70ef0f0411d92b5114950a5f578e0e495ac0c5f82deddea67b9`

## 0.1.17 · Local test build

- Added 63 executable records and seven graphic records for the Estate, Status, save and load slots, the pause banner and combat indicators. Preserve player-entered names and save data. Use a given-name initial on narrow Status panels for 34 long names.
- Verified 7,736 inserted records and the xdelta round trip against the original disc. All 23 offline tests passed. Replayed both Story openings, Legends, training, field messages, recruitment, inventory, profiles and Timeline in muted headless PCSX2.
- Saved to a blank card, restarted and loaded Chapter 1. Checked a populated card, custom names, zero days and Day 99. Confirmed the inn mission, Near Exit alert, KO counter and pause banner. Reload and Foul graphics and the alternate save layout still need live checks. No physical PS2 test.
- ISO SHA-256 `bedde8374230a2bbc7efd87be92435c46e7850dd10303bddd20b8c77bce5e697`
- Patch SHA-256 `86e533f750b5b09172b94e5472076cb1b213fe8a6ea3b22b627499de73625aa3`

## 0.1.16 · Local test build

- Added 224 fixed speaker and role labels and 32 team labels for dialogue headers, field messages, battle gauges and overhead tags. Kept player-entered names and the native name and reading tables. Added short forms for narrow gauges. Fixed clipping on Mochizuki and Shinsengumi and the active Legends character lookup.
- Converted the numbered diagnostic sentences to “No. 1234” format. Verified all 1,920 numbers against their own lookup IDs. Used the space saved for the new labels without increasing segment or disc allocation.
- Applied the patch to the clean source and matched all 7,666 inserted records. Passed 22 offline tests. Checked all fixed speakers plus default and edited names in isolated RAM. Played both Story openings and the Legends dojo, tested Easy save/load, training, the Estate, Timeline, equipment, profiles and recruitment in muted headless PCSX2. No physical PS2 test.
- ISO SHA-256 `1244946b7c0b9e35cc1cc1f39df115a2a001c07711afcdde430cfce10d30086d`
- Patch SHA-256 `87ef392315402fe42e300d6c39fb9cca2217226991cbf695b4d5005b82bd03d7`

## 0.1.15 · Local test build

- Added 214 town conversations, 73 companion replies and 969 combat and mission messages. All 1,453 nonnumeric entries in the executable message table now have reviewed English. Preserved 1,920 numeric test strings and the original range and null-slot layout.
- Repacked the field strings and used 496 free bytes after the English lessons. No new code hooks or disc layout changes. Decoded the xdelta from the original disc and matched all 7,410 inserted IDs. Ran 21 offline tests.
- In muted PCSX2, verified the final character read for 1,260 field messages through temporary lookups. Retested both Story openings, Easy save/load, Legends, Estate, all profile pages, Timeline, equipment, recruitment, training and practice. Later mission triggers, individual speaker assignments, minimap contrast in other areas and physical PS2 hardware remain unverified.
- ISO SHA-256 `fe694cde42d386dadf2ca5aadcb36d534ec08bb124f0cb34cf17368959df082d`
- Patch SHA-256 `4a64feb2a9f900466d185065a04d2009d7f87a589a8209894faac2aef661b5ce`

## 0.1.14 · Local test build

- Mapped all 41 executable message ranges, distinguishing 1,453 text entries, 1,920 entries that repeat their message numbers, 1,800 null pointers and 20 padding slots.
- Translated all 356 biography pages for 114 people in Archives → Profiles. Added 335 profile fields, including short affiliation labels for the list, and redrew the index and completion label. The two player names still come from the save.
- Verified 6,154 records by decoding the patch against the clean disc. All 20 offline tests passed. D1434 uses 30,795 of 32,768 bytes on disc. The profile scene used 63,488 bytes of heap for the table, up 8 KiB. The patch changes profile code and seven font palettes. Real hardware remains untested.
- In muted PCSX2, read Arimura's profile from a Chapter 1 save and checked all 356 pages with temporary unlock flags. Retested the Story openings, Easy save and load, Legends, Estate, Timeline, equipment, recruitment and training. Story progression and unlock conditions still need testing.
- ISO SHA-256 `d9356e01d25c8b7eb0a60932cb022683611c72575b4e5036f8517889ffff3520`
- Patch SHA-256 `6db739c8f1ca327b0438fddf2c249281dd9586f82da5d079f11eb5d5d3d856b6`

## 0.1.13 · Local test build

- Translated all 248 recruitment replies from 62 allies. Updated nine picture planes for recruitment commands, stats, condition, Fame and open slots. Names, schools and stances still use the Japanese tables.
- Verified the patch against the clean disc, re-extracted all 5,461 records and ran 18 offline tests. No new code hooks or larger sector allocations. D1437 uses 9,497 of 10,240 bytes in the tested scene.
- In muted PCSX2, invited and dropped Mochizuki in Chapter 1. Checked all replies through temporary RAM substitutions. Retested both Story openings, Legends, save/load, training, equipment and the timeline. Other recruitment triggers, later gameplay and physical hardware remain unverified.
- ISO SHA-256 `f7144dfde927eabaa491e34510f48dfba485f7e06f0176cb9d06fb67228b1921`
- Patch SHA-256 `0fb81b4cc5c54ec2349fc62129d4aa6e77327431d1ee44559c646b08cc212546`

## 0.1.12 · Local test build

- Translated all 45 training pages (local `work/ui/dojo-page000.png`), 193 instructor lines, 18 topic names, 30 practice labels and 10 menu images. The pause menu shares the same pages. Added training terms to the glossary.
- Switched the manual to horizontal text and removed a duplicate vertical heading. Shortened ten prompts after the first practice check exposed clipping. Repacked the instructor lines inside their original area. No sector or segment grew.
- Decoded the patch against the clean source and checked all 5,204 inserted records. Muted PCSX2 opened all 18 lessons and 16 practice screens. Both Story openings, Legends, save/load, equipment and the timeline passed regression checks. Lessons still need end-to-end playtesting. Physical PS2 behavior remains unverified.
- ISO SHA-256 `ca0f6ad81c67daa42318bfb62cc1ef7d52fa319f5ee5080086f2fcadfb133b34`
- Patch SHA-256 `8d311feea02b07b2e0bfdb029137d414eaf543075a47854b42a6da8fba039939`

## 0.1.11 · Local test build

- Translated all 70 equipment descriptions, 70 collectible names, 70 acquisition conditions and 57 effect labels. Added the short inventory forms to the glossary. Preserved the unused description slot, the separate internal injury row, stat modifiers and item logic.
- The Equipment panel (local `work/ui/equipment-card00.png`) uses the existing variable-width font. D1432 occupies 14,281 of 14,336 allocated bytes in the tested session and 7,500 of 8,192 bytes on disc. No new code hooks or sector changes.
- Decoded against the clean disc and checked all 4,908 edited records. All 16 offline tests passed. Muted headless PCSX2 verified all 437 item lines and 39 timeline entries with temporary ownership or event flags. Fresh runs covered both Story openings, Legends, combat, Chapter 1 and save/load. Reward sequences, later gameplay and physical hardware remain unverified.
- ISO SHA-256 `78d567bb1cb125387bb298d9273d31d2f69048da9eb37f951d5dee50445d5755`
- Patch SHA-256 `8191827eee37485692b333cfb17fc7f81af9a050d73d10bd3d29d65b072b962a`

## 0.1.10 · Local test build

- Translated 73 pages covering all 39 timeline events (local `work/ui/hq-timeline.png`), along with 39 event names, 39 era labels, seven chapter names, three date and chapter formats and 33 movie gallery captions. Retained all 44 blank history slots and original chapter and unlock data.
- History now occupies 21,137 bytes in memory and 10,963 of the available 14,336 bytes on disc. No added code or new sector allocations. Kept the game's month numbers and era years. Abbreviated Bunkyu and chapter labels to fit the six-character columns.
- Applied the delta to the original ISO and matched all 4,641 edited IDs. All 15 offline tests passed. Muted PCSX2 checks covered both Story openings, Legends, combat, save and reload and Archives. Separate in-memory unlocks verified 39 rendered headings, dates and descriptions plus 24 chapter links. Movie footage and physical console behavior remain unverified.
- ISO SHA-256 `43743609a0e3240840c40d4d01cbf73061c44afb64509ec5db0319ff422777ff`
- Patch SHA-256 `362e4e868a3ca0168693266522d9ca1ba711327c837266bc83b39ba30cfcdd71`

## 0.1.9 · Local test build

- Translated 18 Edit Arts hints and six command textures including the duplicate Forms button. Fixed the equipment ticker gap in E36D7B0. Added limits for dynamic status and Edit Arts hints.
- Verified all 4,447 inserted records by decoding the patch against the original disc. All 14 offline tests passed. Fresh PCSX2 tests covered both Story openings, Legends, combat, the mission panel, a new Chapter 1 save and cold reload. Cold-loaded the earlier save for the Estate (local `work/ui/hq.png`), both inventory (local `work/ui/hq-items.png`) pages, allies, Archives (local `work/ui/hq-archives.png`) and Edit Arts (local `work/ui/hq-arts.png`).
- ISO SHA-256 `30bf56b7c8df69253724f56796a5ea3a0d048b8836d7f738a5dcb0ec5760965f`
- Patch SHA-256 `fd5ca06f31a92af88472efb64197814856332e7b329d760c73de34ee36ea4c1f`

## 0.1.8 · Local test build

- Added 102 TIM2 records and four executable strings for headquarters, status, inventory, mission selection, archives, help and controls. Preserved the three button palettes including selected and disabled states.
- All 14 offline tests passed and the patch round trip matched all 4,423 IDs. Both Story openings, the Easy battle, Chapter 1 save and reload, Legends and the dojo passed. A copy of the 0.1.7 card reached both Status submenus and all three Archives screens. The long equipment hint left a visible gap in “for” at the texture boundary.
- ISO SHA-256 `b0a4c0848527e258fefec999b788b4ca49c997b673e449527dbde75c8eaec957`
- Patch SHA-256 `e781815cb35bac482a81641b53e31673d7ced6eea97c888dc52a94550bfa1830`

## 0.1.7 · Local test build

- Translated 42 Legends and 14 Story title cards. Compiled 115 TIM2 edits, including duplicate layers and the Next and Back legend. Kept original palette animation, backgrounds and button icons.
- The second page of a Legends introduction starts at line 17. Reflowed the 44 first pages with continuations, removing gaps without changing their wording.
- All 13 offline tests passed. Verified 4,317 edited IDs from the ISO produced by applying the patch to the original. All 51 introduction pairs passed the PCSX2 line buffer and scroll distance checks using temporary event substitutions.
- Verified both Story openings and the first Legends title, scroll, briefing and dojo battle from fresh boots. Updated the Easy replay to wait through the victory screen transition. Checked all 120 Chapter 1 dialogue pointers, saved to a new card and loaded it after a cold boot.
- ISO SHA-256 `a17eb922304f43920c6e3f8972eac17b59d7aab4b590d58fa52e25af91ec4c61`
- Patch SHA-256 `5147df44c4a37fe6381396c88086a25c2018f0079ca703d2871f33b9c47a0925`

## 0.1.6 · Local test build

- Translated 95 Legends narration pages and kept seven unused slots. Adjusted the two-byte scroll counter to handle ASCII. The D1438 member shrank from 41,722 to 41,187 bytes in memory. Its 20,642 compressed bytes fit in the original twelve sectors.
- Verified 4,202 inserted IDs after patch application. All 12 offline tests passed. Fresh muted PCSX2 checks covered the Legends dojo, both Story openings, a battle and the Chapter 1 save and cold reload. Tested all introduction pairs through the first event's renderer. Short first pages could leave up to three lines of space before the continuation.
- ISO SHA-256 `3501a0130dbca4ccd17071471bb25a2621fd72c9adbf1fac9d2b33835e85e484`
- Patch SHA-256 `31dc30959dc45dd2dd5ab7764a7aeeff02ae6e85228ba79db1c627e8d04a3c8f`

## 0.1.5 · Local test build

- Translated the remaining 312 mission pages and rewrapped the first one. All 313 active pages now appear in English in the patched table. Kept all 315 empty slots. Added horizontal English previews in Story and Legends and preserved Japanese layout for related pages.
- Added 45 executable records and 131 image records, including 42 event titles in both formats, location names, event numbers, commands and stat labels. The opening calligraphy, sword skills page and scrolling help still need work.
- Verified the source and applied the patch to generate the ISO. All 4,107 records matched on re-extraction. All 11 offline tests passed.
- Fresh muted PCSX2 checks covered both Story openings, Ryoma's dojo, a Chapter 1 save and cold reload, deployment at the inn and both mission layouts. Separate RAM tests checked the longest page and a two-page continuation. No physical PS2 test.
- ISO SHA-256 `20e36d913e65c6d3525bb6f1ba8fb522d13a2a15ecfb61db8bf75903a76d85b9`
- Patch SHA-256 `9e57be810db6fddde79b4cbf876aeeb9cdd596b0713bbf19a401fcb667056275`

## 0.1.4 · Local test build

- Added 878 lines across the twelve Legends scenarios in D1307–1318. Preserved all 19 empty pointers, distinct outcomes and repeated dialogue. All 3,368 player dialogue records in D1307–1334 now have English. D1320.037 remains an unused diagnostic.
- Extended the offline dialogue checks to every table. Added a sector check for raw dialogue and a fresh Ryoma replay covering the Legends selector, mission preparation, 104 dialogue pointers, dojo and pause objective.
- Built the ISO by applying the streamed xdelta patch to the clean disc. Re-extracted and matched 3,619 edited IDs. Verified the expected SHA-256. This build still has substantial Japanese UI, narration, mission, battle and reference text.
- Passed nine offline tests and fresh PCSX2 runs of the Shogunate opening, the Restoration battle and Chapter 1 save reload, and Ryoma's Legends dojo challenge. Indexed 35 screenshots. Physical PS2 behavior and later progression remain unverified.
- ISO SHA-256 `fc5cefcb0f8d4eab369ffdfc0fd4b74a3b96659e748856250f5c0f08d69a35cb`
- Patch SHA-256 `d69844ba7a03700a86e34968148aa2e16581a155007208a57fa5048a364d2ef3`

## 0.1.3 · Local test build

- Added 1,037 Shogunate lines in D1327–1332 and 409 optional conversations in D1333. Expanded the glossary with weapon names, characters and titles. All tables retain their original disc allocation.
- Re-extracted and matched 2,741 edited IDs. Verified the patch from the clean source, both story openings, the first Restoration mission and an ordinary save loaded after a restart.
- ISO SHA-256 `e540e963523ddc2e43393bddc9cf74aeade0b0d94a242443cfff1c99dc0265ec`
- Patch SHA-256 `b7a6cbdd9386b79f8f689e3e3ad434dd3921ec1172bf1db29f37439e6eeeeede`

## 0.1.2 · Local test build

- Added 889 lines from D1321 through D1326. This covers the assassinations ordered by Takechi, Katsu and Ryoma, the Ikedaya raid, the Choshu uprising, the Satsuma alliance, the Kaientai, Fushimi and the opening of the Shogunate path.
- Added a scene preflight tool with automatic line breaks, speaker preservation and a compressed size check for each table. All six tables still fit their original sectors.
- Verified 1,295 records after insertion, both routes at startup, the first Restoration mission and a cold reload from the project card. Checked all 48 Shogunate opening pointers and 46 consecutive samples of its text.
- ISO SHA-256 `2813d4b61572ec408833126499c55e1be925a88acf4f1b1eea533c210eff57ad`
- Patch SHA-256 `b5496373ffc1d6a6cd7c6bde10d1830399bce87b9102683d9c3d9b2f0b67ca1a`

## 0.1.1 · Local test build

- Added 119 dialogue records for the Tosa Loyalist Party, the Yoshida Toyo assignment, the Teradaya incident and Tsuyukusa's introduction. Kept the unused developer diagnostic D1320.037 intact. The total is 406 records.
- Added Tosa and Satsuma terminology, name readings, nickname references and character notes to the glossary.
- Added a repeatable Easy playthrough, an optional original-disc comparison and a cold save reload to the headless testing tools.
- D1320 retains its two sectors. It expands from 5,270 to 5,909 bytes in memory. Physical console compatibility is unverified.
- ISO SHA-256 `ad14bd26365bb1225e55628930c22b3dffe56f53df122d1006f2f1b5dadddc19`
- Patch SHA-256 `7caeba2ce6bcd346b03e58743de95a4b81bd13c4c92021f41454964792411109`
- Re-extracted all 406 changed records, verified the patch on clean input and confirmed all 120 D1320 pointers in the running game. Saved and reloaded Chapter 1 after restarting PCSX2.
- ISO SHA-256 `ad14bd26365bb1225e55628930c22b3dffe56f53df122d1006f2f1b5dadddc19`
- Patch SHA-256 `7caeba2ce6bcd346b03e58743de95a4b81bd13c4c92021f41454964792411109`

## 0.1.0 · Local test build

- Identified and indexed the Japanese PS2 disc. Added extraction, lossless table reconstruction, TIM2 inspection and editing, UCL repacking, patch generation and record lookup.
- Added variable-width ASCII advances and centering for 18-pixel text and an ASCII path for cinematic subtitles. Fixed a two-byte copy loop that could read past the terminator and overwrite dialogue after an odd number of English bytes.
- Translated 147 executable UI records, 99 pictures, 36 lines across the Sakuradamon incident and Katsu's tutorial, four combat messages and one mission objective. Total 287 records.
- Verified all 287 changes by reading the built image. Verified xdelta against the clean source, played through the opening fight and cold-loaded a Chapter 1 save. Retain the xdelta as the earlier build.
- ISO SHA-256 `03dc377f9a20d3115eb7dd5aa9766adcb8bf53d683fb2b7b87827632cb2a6455`
- Patch SHA-256 `a9dbf7cc92280cd3cbd793aff677b26b39ecd9b1f6e59905dc00ba3383948e7c`
