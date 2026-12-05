# At the Controls · Game Night IV

This is a focused revision of **Power On**. Open the combined `index.html`, or add `#audibles` to its address to go straight to the strip. Open Internet Explorer → **Our dance cards** for the live Music Room and its **Save GIF** action. The two downloads are `Dance Cards/green-hill-after-school.gif` and `Dance Cards/one-more-crate.gif`.

## What changed in the room

Four seated silhouettes replace the mirrored upright pair. In the afternoon Goma's hips stay on the cushion while his back and neck lean into the loop; Peach folds her feet and keeps the Genesis lower. At night Peach leans over a raised knee to play Crash while Goma sits back with one foot extended. The back, head, thumb roll, elbow, tail and pad each have different motion; a jump button is pressed in anticipation rather than being mirrored by both players on every beat. The asymmetric ear line, small visible cheek and upward turn of the head keep attention on the CRT.

The two hands are **not** a single hand image pasted onto the hardware. The pads turn into the room, not away from it. Each two-segment arm meets its own grip; fingers cup the lower plastic and the top paw follows the photographed D-pad or face buttons. On the original digital PlayStation pad Peach moves from Cross towards Square to spin. The hip contact stays planted; the cable is drawn from the transformed strain relief to the existing port. The CRT, furniture, game-film poses, photographed hardware and music clock are carried forward from Power On.

Both silent GIFs are 600×306, 224 distinct frames, 13.82 seconds and loop indefinitely. The renderer uses a fixed palette with local shades for fur/plastic and a stationary ordered pattern to avoid large flat bands or frame-to-frame palette changes. The frozen Memory desktop and seven other GIFs have not been remastered.

## What changed in Audibles

The original square archive stages contain blank margins. For example, the lossless first frame of `base.cn.emotion.1ganbade` has **28 empty bottom rows**. Positioning a button inside that square does not put it over the cartoon. The previous single-result library also used a three-row-sized white pane.

`conversations/media/frame_thumbnails.py` measures all 146 lossless posters and 10,038 decoded movie frames. `audible-framing.json` holds the presentation bounds and a badge position over ink. The browser renders each thumbnail at its artwork aspect ratio. Movies keep a constant magnification over a clip and compensate for the unpainted bottom of a frame; detached details, text and the complete recording remain in the original media. The WebMs, posters, captions and soundtracks are byte-for-byte unchanged. The results area and the library window shrink to the number of rows. No space is reserved for the control.

**Strip:** click the picture to send; the Play/Stop button previews locally. **Library:** one click on a picture selects; the overlaid button previews; Send or a double-click on the same picture sends. The badge appears on hover or keyboard focus; touch does not depend on hover. The larger selected preview and transcript replay use the same framing.

## Reproduce and check

- To **use or rebuild** the desktop, the finished media are already included. Run `python replica/build.py` (Python 3 and Pillow). `--standalone /path/to/researched.html` also writes the single-edition export. `python replica/conversations/studio/archive_project.py --cards` repacks all nine stored GIFs deterministically.
- Optional **remaster:** `python replica/polish/master_cards.py --games-only`; Node, Pillow, NumPy, lxml, Cairo/librsvg and optionally gifsicle are required. This release used gifsicle 1.92 for lossless delta optimization. `YM_CARD_OUTPUT_DIR` and `YM_CARD_STILLS_DIR` allow non-destructive staging. `python replica/conversations/media/frame_thumbnails.py` regenerates thumbnail measurements using ffmpeg (or imageio-ffmpeg), NumPy and Pillow.
- `verify_seats.py [trusted prior game-night.js]` checks both wrists and joint geometry in **every** pose. `poweron/verify_grips.py` raster-tests the moving head/torso against the opaque pad pixels. `finishing/verify_arcade.py` clicks Save in a browser, decodes the actual file and compares it to the stage at the same beat. Set `YM_STANDALONE`; optional `YM_ARCADE_PROOF`, `YM_GRIP_PROOF` keep receipts separate. `eras/verify_cards.py` checks all distinct decoded frames, loop timing and the ZIP. Set `YM_CARD_ZIP` for an external ZIP.
- `python replica/conversations/media/verify_framing.py` tests the final combined file offline in real Chromium. It measures idle screenshot pixels under the future badge, bottom blank rows, the actual single-result panel, real playback, mouse leave, keyboard and touch. `verify_ui.py audibles` and `verify_ui.py viewer` exercise both real clients, movie/audio decoding and the literal opaque iframe. No runtime network or Flash is required.
- Current receipts are in `replica/references/at-the-controls/`. Power On's guide, PDF and earlier release receipts describe **that archived build**, not a fresh full-system certification or a new server deployment.
- For the separate local download page, run `python replica/at-the-controls/prepare_shelf.py /path/outside/project`, then `python replica/at-the-controls/serve.py /path/outside/project 8083`. These scripts serve only the stamped, matching files, not the workspace directory.
