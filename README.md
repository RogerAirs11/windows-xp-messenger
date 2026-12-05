# Windows XP Messenger

[**Open the Windows XP Messenger desktop**](https://rogerairs11.github.io/windows-xp-messenger/) · [Build and browser checks](https://github.com/RogerAirs11/windows-xp-messenger/actions/workflows/desktop.yml)

In Arena, open **Windows XP Messenger · :8080 · `/`**. It is the same app, not a gallery. Reload that preview if you had it open already. To keep an **offline copy**, download `/downloads/desktop.html` from the Arena server, or build `index.html` with the two commands below. You need only that HTML to run both desktops. No assets folder, account or plugin is required.

| In that same XP desktop | How to get there |
| --- | --- |
| Boot sequence | Open `/` with no fragment. It boots the researched edition even if Memory was selected before. Watch the ASUS splash, Award BIOS POST, XP loading bar and Welcome. **Start → Replay computer startup** runs it again without closing your chats. **Enable sound** opts into the original startup chime. Esc skips. |
| Audibles in a conversation | **Start → Audibles**, or click the Audibles icon above the typing box in Messenger 8.0 / 11.5. Hover a thumbnail, or Tab to it, to reveal a thin full-width Play rail on its bottom edge. Play/Stop previews; clicking above it sends. On touch, tap once to reveal the rail, then tap the rail to listen or tap the art again to send. Sent art has no play overlay; click it to replay. In the Library a tile selects and the detail picture previews. |
| Genesis and original PlayStation | **Start → Dance Cards**, choose *Green Hill after school* or *One more crate*, then Save. For live song-synced performances, **Start → Peach & Goma’s Music Room → Our dance cards**, then **Sonic** or **Crash**. Both exports use the same player drawings as the live scene. |
| Historical Memory edition | Switch with **1 · Memory / 2 · Replica** on the taskbar, or use `#memory` explicitly. `#audibles` / `#ims` are optional direct views that skip startup. |

### In this build

- The **sender strip** is one row. On a normal chat it is 40 px high, including the two borders: 38 px of actual artwork, no button row or reserved band. In short chats the art steps down to 34, 30 or 27 px. The category and Library controls live beside the film. The original 146 recordings and all 147 catalog entries are unchanged.
- **Power on** now sends period graphics through a simulated CRT display: 80×25 nine-dot VGA text, 640×480 board and loader graphics, then an 800×600 Welcome screen. The display preserves 4:3, resolves the source pixel grid before fractional scaling, and applies restrained phosphor bloom and density-aware scan lines. Mode changes settle briefly. Reduced motion suppresses settling, the grille and the moving loader. This is a staged reconstruction, not an emulator or captured boot.
- **Both game cards** use new integrated seated bodies and faces built from observing Peach & Goma gaming and sitting, with the Music Room’s original crown, ear shapes, swatches and ink. Short forepaws curve in from opposite sides of the lap; the rump and tucked feet stay planted. Sonic, the crate and the chase still drive the performances. The PS1 is a new, left-side-visible console photograph fitted to the attic camera. The seven other GIFs are bit-identical. [Pose study and hardware credit](replica/poweron/SEATED-PLAYERS.md).

[Messenger 11.5 window](replica/references/main-desktop/chat-11.webp) · [8.0 sender strip](replica/references/main-desktop/strip-8.webp) · [VGA POST](replica/references/main-desktop/post.webp) · [XP loader](replica/references/main-desktop/startup.webp) · [main-port browser results](replica/references/main-desktop/preview.json).

### Build, test and publish

```sh
python -m pip install Pillow
python replica/build.py
python tools/serve_desktop.py --port 8080
```

For browser QA: install `tools/requirements-ci.txt` with pip, run `python -m playwright install chromium` (use `--with-deps` on a fresh Linux runner), then `python tools/check_desktop.py --url http://127.0.0.1:8080/ --all-posters`. Without `--url`, the test serves the built file at a **repository-prefixed** path in a temporary HTTP server. It tests the main file's bytes, cold boot, replay, all sender-strip posters, independent playback vs. send, and the GIF downloads from inside XP.

**GitHub:** Actions builds `index.html` from source and exercises the real desktop on pushes and pull requests. A successful push to the default branch stages **only the tested HTML** for GitHub Pages; pull requests do not deploy. A manual workflow run can also publish with the **Publish** checkbox. Pages source must be **GitHub Actions**. For a development preview in Codespaces, run `python tools/serve_desktop.py` and use forwarded port 8080. The generated desktop and export ZIPs are deliberately not committed to Git. The original from-memory document is frozen in `versions/from-memory.html`.

Pages serves the simulated, local desktop. For **real messaging between users**, `cloud/` contains the separate Worker and Durable Object service; see [Friends setup](cloud/README.md). Neither a running Codespace nor Pages is a substitute for that production backend.

**Workspace budget:** run `python tools/workspace_budget.py` for regular-file bytes AND allocated disk bytes, checked against **120,000,000**. Keep duplicate exports, source ZIPs, test images, browser binaries, dependency installs and Git's object store outside this limited workspace. The [archived offline booklets and PDF](Archived%20offline%20booklets.txt) are preserved on Drive. To pack a checkout without the generated desktop: `python replica/conversations/studio/archive_project.py /absolute/path/outside/project/GitHub-project.zip`.

**Older releases (not the main preview):** [At the Controls](https://drive.google.com/drive/folders/196G_ri08yxkHR-wNRypFGa07NMAwkn-Y) · [Power On](https://drive.google.com/drive/folders/1RCOXrqoqWC4x3yE-iG3QqrXgOgiEOtwD) · [Aquarium & Arcade](https://drive.google.com/drive/folders/1ZzIaS5ydiKsyQf8moeAr8fZJ2r7dGUUV). The historical instructions and receipts in those packages refer to their own builds, not the active desktop. Unofficial historical UI recreation; not affiliated with Microsoft, Yahoo, Sega or Sony. See [asset and research notes](replica/ASSET-NOTES.md).

## The three running clients

| Desktop shortcut | Build | What to try |
|---|---|---|
| Yahoo! Messenger 5.6 | **5.6.0.1358** · YPager | Open the **Login** menu, use the Message / Chat / Mobile / Add bitmap toolbar, or switch the narrow content bar from Friends to Stocks. Two IMs open in two windows. |
| Yahoo! Messenger 8.0 | **8.0.0.716** · with Voice | This is the previous researched client. **Indigo** is its default; **Messenger → Change Skin** also offers the shipping **Maverick Blue**. The ad is hidden; the music player and plug-ins start collapsed. Click **Plug-ins** to open the panel or show the banner again. |
| Yahoo! Messenger 11.5 | **11.5.0.228** | Edit the status beneath the display name, switch to **Y! Updates**, and double-click two people. Their conversations appear in **bottom tabs**, with separate drafts. The title-bar marble opens the seven-thumbnail picker for 18 original named skins. |

**Double-click** a desktop shortcut (single tap on touch). All three have their own task buttons, About box, sign-in state, friend list and message archive. No version switch is needed to use them together. **Right-click the desktop → Arrange Messenger Windows**, or press **Alt+Shift+T**, to reopen and arrange all three. On spacious screens they sit side by side; on portrait phones they cascade. Each release is also listed under **Start → All Programs**.

[Clean desktop screenshot](replica/references/eras/three-clients.webp) · [5.6 reference comparison](replica/references/eras/classic-comparison.png) · [11.5 reference comparison](replica/references/eras/eleven-comparison.png) · [8.0 comparison](replica/references/loupe/indigo-top.png).

## Inspect the conversation windows

**Right-click empty wallpaper → Compare IM Windows** or press **Alt+Shift+I**. This opens a working chat in each signed-in client and arranges them without replacing the buddy lists. On a wide screen the three chats sit side by side. `index.html#ims` or `versions/researched.html#ims` opens directly in this view. Double-click any other buddy to test a different conversation.

- **5.6:** Send File / Webcam / Voice / Invite / Ignore, editable **To**, **Send As**, native bitmap lettering, font family/size/color controls and an IMVironment chooser. **Friend → Buzz Friend** or **Ctrl+G**.
- **8.0:** the separate **Call / Plug-In / Webcam / Games / Send File / Photos / Conference** strip, recipient information and Yahoo Search field. BUZZ and Emoticons live by the editor, not in the top toolbar. **F7 / F8** toggle the two images independently. The sender’s picture and Indigo/Maverick skin changes apply to open chats.
- **11.5:** 480 × 564 default tab host; equal 96px right-side portraits in a 102px rail where space permits; the Send button is *inside* the white input box. Use **T** for text formatting. Resize the editor by dragging its splitter. **Ctrl+Tab** cycles open conversations, **Ctrl+W** closes just the selected tab, and **F7** toggles display images for that conversation.

**Enter** sends, **Shift+Enter** inserts a line break, and **F2** toggles timestamps. In 8.0 and 11.5, reopen a conversation and press **F3** to expand/collapse old messages without opening another window. Files, voice, webcam and online catalogs do not use Yahoo servers. [Illustrated IM window study (PDF)](https://drive.google.com/file/d/1HkgFJ9bRMEFAiJMdte8FMBafxdQ2g81J/view) · [evidence and limitations](replica/conversations/README.md).

## Pictures, tabs, smileys and Audibles

- **8.0 and 11.5 put both pictures on the right at the same large size by default.** Click your own picture to choose a stock one or crop a file. Right-click a picture/rail for the optional space-saving layouts. The 5.6 IM has no portrait rail.
- **11.5 tabs:** up to seven 26px tabs inside the 27px bottom dock. No permanent overflow button. The eighth conversation reveals the list; choosing a hidden tab brings it into slot seven. Hover a tab to close it; right-click for Close Others, or drag to reorder. Drafts stay with their contacts.
- **Click the smiley** for the release's period interface: 35 pictures in 5.6, 54 in 8.0, and three pages (40/40/37) of 11.5 tiles with animated cells and enlarged hover previews. Right-click 11.5’s smiley for the optional original narrow search field. **Shift-click** or **Ctrl+Shift+E** for the modern extended shelf: all 64/88/117 installed GIFs, two web extras, and 3,944 Unicode emoji.
- [Open the inline Audible strip](index.html#audibles) or use the speech bubble beside the 8.0/11.5 smiley. Listen, send, and replay the original animation and sound. 147 recovered IDs, 146 distinct movies; two are explicitly marked excerpts.

[Native decompilation and offline original-client captures](replica/conversations/native-ui/README.md) · [Illustrated study](https://drive.google.com/file/d/1HkgFJ9bRMEFAiJMdte8FMBafxdQ2g81J/view) · [Media sources](replica/conversations/media/README.md).

## Also on the desktop

- **Compare the chrome.** Open Start, then Internet Explorer. Hover and hold the title buttons, maximize and restore. The Windows frame is **Luna Blue**; Messenger **8.0** uses its own **Indigo** skin. Both use the original artwork at native control sizes.
- **Compare the roster.** In Messenger choose **Help → 2006 Reference Notes → Use June window size**. It reproduces the 227 × 589 period layout; drag any edge to resize. Double-click a buddy’s name to chat or click Peach’s status link to visit the homepage. Close Messenger and double-click its desktop shortcut to relaunch it. Enter opens a selected shortcut; touch is single-tap.
- **Use the 8.0 menus.** **Messenger → Show/Hide** independently controls six panels. **Ctrl+Shift+A** opens the two-stage contact wizard; **Ctrl+Shift+F8** opens the stock display-picture picker. Try the contact context menu, Add/Move Group, Address Book, plug-in detach/reattach, Phone Out, and the World Cup IMVironment.
- **Open Internet Explorer → Our dance cards.** Choose the four original dances or **Pancakes**, **Air mail**, **Fireflies**, **Sonic**, and **Crash**. The partners share the song’s beat but have different cues, steps and landings. Raised forepaws stay in front of both jawlines. In Earphones the buds sit inside the outer ears and the two leads meet at one plug. The larger CD player has a rotating label and tracks under a fixed clear lid, with a stationary hinge, display and controls. The live illustration follows the selected recording’s audio position—not an independent GIF timer. Pause to hold a pose; change the track in the jukebox to change the tempo. Press Play if your browser does not allow autoplay.
- **Keep the GIFs.** Use **Save GIF**, open **Start → My Pictures**, or pack the current nine with the source tools. The nine silent GIFs loop at the Emerald Hill tempo. The Web page also has a diary, navigation history, favorites and a signable guestbook.

| | 1 · Memory | 2 · Replica |
|---|---|---|
| Desktop | Painted hillside and hand-drawn icons | Registered 2400 × 1800 Bliss, native Luna bitmaps and 32-bit shell icons |
| Messenger | From-memory friend list and chat | Three simultaneously running local clients: classic 5.6, 8.0 with Voice and tabbed 11.5 |
| Web page | Little Corner, with the daisy-offering garden loop | Music Room, with nine beat-driven dances and stories |
| Music | Locally synthesized memory arrangements | Local original-game recordings of Emerald Hill (1992) and Green Hill (1991) |

## Files

- `index.html`: both desktops, including the images, fonts, music, GIFs and playable Audible movie data; no companion files needed to run it.
- `versions/from-memory.html`: untouched original, SHA-256 `ea180f352de6fcb6ca0262fc70e9294778e4c3cec640997727c535762056a7c2`.
- `versions/researched.html`: space-saving local launcher for the researched desk, without comparison controls. Keep it beside `../index.html`. For a current standalone export use `--standalone` with a destination outside the project.
- `Peach-and-Goma.svg`: first-edition garden illustration. `Peach-and-Goma-Music-Room.svg`: new script-free animated earphone postcard.
- `Dance Cards/`: nine 600 × 306 animated GIFs. Use **Save GIF** inside XP, or run `python replica/conversations/studio/archive_project.py --cards /path/outside/project/cards.zip` to package the current nine.
- `replica/ASSET-NOTES.md`: sources, what was reconstructed, pixel measurements and animation timing. `replica/references/loupe/`: enlarged comparisons.
- `craft/`: first-edition sources. `replica/`, `replica/eras/` and `replica/polish/`: researched client sources, per-release resource tables, local assets, verification and animation mastering tools.

In the two standalone offline HTML editions, all conversations, status changes, profiles, calls, searches and plug-ins are local simulations. The separate Workers edition instead uses real authenticated conversations; see its [feature matrix](cloud/README.md). Neither edition runs a legacy executable or uses your microphone or a real telephone connection. No Yahoo account is used.

## Build and checks

`python replica/build.py` rebuilds only the two-edition `index.html`. For a second fully independent replica file, use `python replica/build.py --standalone /path/outside/workspace/researched.html`. Set `YM_STANDALONE` to that complete export when running the browser tests. It reads, but never writes, the first standalone edition. `python replica/polish/master_cards.py` optionally re-renders all nine GIFs, the standalone SVG and ZIP from the same rig as the live performance (Node, Pillow, lxml, librsvg/Cairo; optional gifsicle). `python replica/polish/compare_pixels.py` remeasures the controls in Chromium with Playwright, Pillow, NumPy and OpenCV. The standalone HTML application has no package or network dependencies.

Checked in offline Chromium, including a 390 × 844 viewport and an opaque `sandbox="allow-scripts"` preview: window/shortcut behavior, Start, native menu states and shortcuts, contact creation, search and grouping, pictures, IM/reply/BUZZ, detachable plug-ins, IE, guestbook, the dances and story cards, reduced motion, both music tracks and their actual loop crossings, plus state/audio preservation across edition switches. No remote runtime requests or application-script errors were observed.

`python replica/eras/verify_trio.py` tests the window lifecycles, release-specific menus, isolated IMs, responsive arrangements and opaque offline preview (Playwright + Chromium). `python replica/eras/verify_cards.py` checks the shared pose loop, disc movement, static player panel and ZIP/GIF parity. `python replica/eras/compare_eras.py` rebuilds the release comparison sheets and geometry measurements.

For the dedicated conversation pass, run `python replica/conversations/verify.py`, `python replica/conversations/measure.py`, and `python replica/conversations/make_study.py`. Run `replica/conversations/media/verify_catalog.py` and `replica/conversations/media/verify_ui.py` before regenerating the illustrated study. Together they produce source, browser, period-thumbnail and media checks; none is needed to open the app.
