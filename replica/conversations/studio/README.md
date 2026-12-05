# IMVironments · the five earlier cache scenes

The **Game Night update** adds Falling Hearts, Doodle, Garfield, Magic Crystal Ball and Precious Moments. The picker now has ten scenes plus None. See the [recovery record](../../encore/README.md) for the additions, the corrected Ding/doorbell mapping and drawing limits.

In any researched client, open a conversation and choose **IMVironment → a scene**. **None** removes it; choosing a scene does not erase the transcript or the draft. In the offline app the choice is saved separately for each buddy and release. In Friends Messenger it belongs to the two participants and follows their conversation across 5.6, 8.0 and 11.5. A blocked contact cannot change it. Scene choices send a small ID, never a file or a URL.

| Picker | What was recovered | What to try |
|---|---|---|
| Fish Tank | Original tank, waterline, floor, three plants, four fish, bubbles and contemporary preview | Watch fish cross on different paths. Type or Buzz to stir the tank. |
| Falling Leaves | Tree, six leaf sprites, original `wind.wav` audio and preview | Watch the drifting leaves; Buzz starts a gust. |
| Snowflakes | Clouds, four flakes, ground, the ten-frame snowman, a splat image, `splat.wav` and preview | Buzz to throw a snowball. |
| Peanuts | Original sky and grass, logos/credit and 37-frame Charlie Brown mailbox timeline | Buzz to animate the mailbox. |
| Chococat | Art from the cache’s `hellokitty` directory: fishing and catch timelines, nested water/duck sprites and 19 themed face GIFs | Send `:)`, then Buzz to see the fishing reaction. |

**Original media ≠ original runtime.** The online service no longer supplies these. We used the [preserved cache](https://archive.org/details/yahoomessengercache2004) and its [original `imv.zip`](https://archive.org/download/yahoomessengercache2004/cache/imv.zip). The first three gallery thumbnails crop the scene area from the cache’s own launcher previews; the complete previews are preserved alongside them. The other two thumbnails are composed from their recovered graphics. Local filenames in [`scenes-manifest.json`](scenes-manifest.json) identify the exact archive member or timeline, conversion and checksum. The [period description](https://www.dqweek.com/yahoo-message-window-with-much-masala/) describes swimming fish, themed emoticons and Buzz snowballs; it does not document exact velocities or timings.

The GIF layers are unchanged cache bytes. Character movies were exported with FFDec, preserving timeline order and 12 fps; root-stage white mattes were removed and rendered media encoded as alpha WebP. The idle snowman is frame 10 of the original GIF. Two original sounds are encoded as Vorbis. Placement, movement paths, reactions, picker, and synchronization are new browser code. The encoded `.imv` control files were not executed or fully interpreted. Not every track or archived theme is ported. The FIFA banner’s separate color mock-up is not one of these five. No Flash runtime, old browser, plug-in, or remote catalog is needed.

The original art is not relicensed by the reconstruction. Peanuts, Sanrio, Yahoo and the other marks/artwork remain their rights holders’ material. For public hosting, verify rights or substitute assets.

## Reproduction and checks

The finished browser assets are in `replica/assets/imv/`. Rebuilding HTML does not require the original archive or FFDec. Optional: `master_scenes.py CACHE_ZIP FFD_EXPORT_DIR FFMPEG_PATH` remasters the selected inert graphics (Pillow, NumPy, SciPy). Keep the extraction and render frames outside the workspace. `verify_studio.py` uses Playwright to check actual pixels, input, replay, persistence, geometry, sound decoding and the new dance-card downloads. Supply the temporary complete HTML via `YM_STANDALONE`.
