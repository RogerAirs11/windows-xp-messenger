## Aquarium and Arcade controls

Use the **arrow directly under a picture** to preview it without sending; hover or focus to reveal it. It stays available on touchscreens. Click the picture in the inline strip to send. In the full library, one click selects, then use Send Audible (or double-click). Both managers include favorites, recents and search. [Implementation and evidence](../../finishing/README.md).

## Game Night update

The open strip now has 34 inline categories and wheel switching. Its message wrapper is transparent, including on IMVironment backgrounds. `#audibles` opens the inline strip, not a second window; **Library…** is optional. [See the release notes](../../encore/README.md).

# Pictures, tabs and recovered media

Open **`index.html#ims`** to compare the three working IMs. **`index.html#audibles`** goes straight to the searchable Audible library in 11.5. The same fragments work on `versions/researched.html`. The Memory edition is unchanged.

## What you can do

- **Pictures:** the two original right-side locations are the 8.0 and 11.5 defaults, with equal 96px images where space permits. Click your own picture to choose a stock photo or preview the 192px Fit/Fill crop of a JPG, PNG or WebP. Cancel discards it. Right-click the rail for the optional compact/names modes. The offline edition stores the crop locally; Friends Edition sends only the crop to the private club.
- **11.5 tabs:** first seven visible, 1px gutters, 100px maximum width, hover-close and list on the eighth conversation. Selecting a hidden tab promotes it to slot seven. Right-click tabs for close/close others. See the [function-level evidence](../native-ui/README.md).
- **Faces:** the primary controls are the historical bitmap menus in 5.6 and 8.0, and the 11.5 paged picker. The historical grid order is retained but multi-frame GIFs animate in their tiles. Reduced motion uses the original still tiles. **Shift-click the smiley** or use **Ctrl+Shift+E** to search the extended GIF/Web/Unicode library. The Unicode shelf inserts actual graphemes. Both pickers preserve the text selection and honor reduced motion.
- **Audibles (8.0 and 11.5):** use the speech-bubble button beside the smiley. Click a picture in the strip to send it immediately. In the full Library, a single click selects; Send Audible (or double-click) sends. Both parties play a newly delivered Audible once; the offline demo plays it on this desktop. Rapid distinct sends queue. Click a transcript card to replay it locally without sending. Use the arrow under a picture or the large library preview for preview-only playback. The desktop mute is respected. No autoplay when opening old history; no Flash plug-in or Yahoo connection. **Library…** searches all 147 IDs and filters by locale/collection.

## Check 1 — what came from the installers?

| Windows client | Installed GIFs | Animated originals | Still originals |
|---|---:|---:|---:|
| 5.6.0.1358 | 64 | 31 | 33 |
| 8.0.0.716 | 88 | 81 | 7 |
| 11.5.0.228 | 117 | 110 | 7 |
| **Total across releases** | **269** | **222** | **47** |

These are per-release inventories, **not 269 distinct designs**. Source GIF bytes and frame counts match [the extraction manifest](face-verification.json). The 5.6 and 8.0 **data tables in the Windows executables** supplied the shortcut-to-image mappings. The numbers do not always mean the same thing: image 64 is *Yin yang* in 5.6 and *Money eyes* in 8.0 and 11.5. For 11.5 the source is the installed `emoticons.xml`. The picker uses Yahoo aliases; network-specific protocol spellings are not added as local Yahoo shortcuts.

Two [documented Yahoo Web extras](https://github.com/chinhodado/ym_emo_fb/blob/beb432ed4aea5c3e46054943cf46012a541e0ea1/script.js) are offered under their own filter: Pirate `:ar!` (still) and Transformer `[..]` (animated). [Exact sources and hashes](web-sources.json). They are **not** counted as desktop assets.

The modern shelf is a separate convenience, not a claim about an XP-era client. It contains **3,944 / 3,944 fully-qualified [Emoji 17.0 sequences](https://www.unicode.org/Public/17.0.0/emoji/emoji-test.txt)** on 99 pages. Every sequence, including multi-codepoint flags, skin tones and ZWJ combinations, maps to a non-empty tile in a local 1,536 × 1,488 atlas. [Twemoji v17.0.3](https://github.com/jdecked/twemoji/tree/v17.0.3) artwork © Twitter, Inc. and other contributors; resized and packed here under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Unicode data © Unicode, Inc. [Artwork license](../../licenses/Twemoji-CC-BY-4.0.txt) · [Unicode license](../../licenses/Unicode.txt). Notices also travel in the offline HTML.

## Check 2 — what survived of the Audible catalog?

The original clients downloaded individual cartoons. An installed `audiblebar.swf` is a user-interface component, **not** the catalog. We combined two different, case-sensitive archives:

| Source | SWFs present |
|---|---:|
| [Yahoo Audibles preservation collection](https://archive.org/details/yahoo-audibles), `Audibles.zip` | 115 |
| [Yahoo Messenger Cache (2004)](https://archive.org/details/yahoomessengercache2004), `cache/audibles.zip` | 46 |

After matching IDs and hashes: **147 catalog entries, 146 distinct recordings**, across 7 locale codes and 34 locale/collection pairs. The US and UK `hot1` IDs point to the same movie. Every SWF member in both ZIPs is accounted for. This is **not every Audible Yahoo ever served**: the surviving menu describes content not in the cache, and the preserver also notes gaps. A [Messenger 10 Audible-shelf capture](https://archive.org/download/yahoo-audibles/yahoo-messenger-10-audibles_qn3s.jpg) helps identify the horizontal picker; it is not presented as a pixel reference for 11.5. The 11.5 skin itself specifies the 75 px dock.

[FFDec 26.6.0](https://github.com/jindrapetrik/jpexs-decompiler/releases/tag/version26.6.0) rendered the Flash timelines without executing their programs. We recovered embedded captions where available. Nine recordings without a usable caption use their original filename labels. Stream and event sounds, including sounds triggered inside nested sprites, were placed against the movie's timeline. The delivered clips use VP9 video and Opus audio. Two damaged sources are explicitly labeled **recovered excerpt**: `base.cn.emotion.1cutybear` ends at 25 of 27 declared frames; `base.cn.emotion.heartmelt` ends at 34 of 56. We didn't invent their endings or replace them with different-language recordings.

The finished files were decoded again: **10,038 video frames**, more than one distinct frame and non-silent audio in every recording. The lowest decoded-vs-assembled waveform correlation was **0.98501**. This checks the encode against our assembly, not against a recording of the old player. [Per-recording evidence](audible-verification.json) · [catalog and captions](audibles.json). Original Yahoo and licensed character artwork, voices and sound belong to their respective owners.

## Check 3 — does it work on screen?

[Packed-file inventory](../../references/conversations/media-inventory.json) verifies the final bytes in both HTML deliveries. Each includes each of the 146 movies **once**, outside executable code. The player creates a short-lived Blob URL only for a selected clip. In the two-edition file, only those bytes are transferred to the active player. No network fetch is needed.

The offline browser tests are separate from the asset checks:

- [Picture alignment, import, crop and Cancel](../../references/conversations/check-pictures.json) · [tab geometry, hidden-item promotion and keyboard](../../references/conversations/check-tabs.json).
- [Every Yahoo and Unicode picker page](../../references/conversations/check-faces.json), including visibly different rendered frames of an actual animated GIF and the reduced-motion still.
- [The Audible library and every movie](../../references/conversations/check-audibles.json): all 147 IDs reachable, all 146 recordings load a first **and a seeked video frame** in Chromium. Representative playback produced changing pixels and a measurable audio signal. Preview, send, stop, replay, mute, minimize, tab changes and reload were exercised.
- [Tight-window fit](../../references/conversations/check-fit.json) with the formatting strip and Audible shelf open **at the same time**; [literal opaque iframe playback](../../references/conversations/check-viewer.json), with real pointer clicks, local storage blocked, network offline and the edition switch exercised. These runs report no external requests or JavaScript errors. Other browsers can have different autoplay and codec policies.

To reproduce the checked build using the supplied assets: `python replica/build.py`. Run `python replica/conversations/media/verify_catalog.py` and `python replica/conversations/media/verify_ui.py` (Playwright Chromium, Pillow, NumPy). Optionally pass the installer extraction directory and original ZIP/cache directory to `verify_catalog.py` to repeat the original-source byte comparisons too. The heavyweight original conversion is not required to build or play anything. Its steps are preserved in `faces.py`, `emoji_atlas.py` and `master_audibles.py`.

**Did we decompile the EXEs?** Yes, selected UI routines in all three; not whole applications. [Native lab notes and screenshots](../native-ui/README.md) distinguish authentically observed windows, stripped dialog templates, local stock-page renders, and the web reconstruction. The earlier Flash recovery is a separate process.
