# Release-specific clients

`window.js`, `actions.js`, `lists.js`, `im.js` and `desktop.js` are packed into one lexical module by `../build.py`. The 5.6 roster uses a Luna non-client window. The 11.5 caption, Me panel, search strip, tabs, plugin and conversation areas are separately composed; a screenshot is never used as the operative UI. State is stored under distinct per-release keys. The 8.0 client remains in `../client.js` and `../polish/`.

**Every asset needed to build is already present.** Run `python replica/build.py` at the project root. No installer, network access, Windows VM or resource extraction is needed to use or rebuild the desktop.

### Optional evidence and reproduction tools

- `static_members.py INPUT_DIRECTORY five|eight|eleven` accepts only the three documented packages. It expects `five.bin`, `eight.bin`, or `eleven.bin`, checks their SHA-256 before static extraction and only writes members from CRC-verified DEFLATE streams. It maps their old `%MAINDIR%` paths to local files; it never launches a legacy executable. Run once per package in a temporary working directory with hard-link support.
- `static_resources.py INPUT_DIRECTORY` reads the recovered main executables and resource libraries with `pefile`, producing bitmap/PNG, highest-colour-depth ICO representations and unmodified native menu arrays. `harvest.py --source INPUT_DIRECTORY` prepares the two clients' display assets and menu subset used by the project. `maverick.py PATH_TO_MAVERICK_DIRECTORY` cuts 8.0's optional native skin; it is not a fourth Messenger client.
- `compare_eras.py` produces the 5.6 and 11.5 comparison sheets, measured component positions, and initial desktop screenshot in `../references/eras/`. Historical images remain separate from live captures. Both small screenshots are evidence of the **release family** rather than proof of an exact patch level. The executable version information establishes the patch level.
- `verify_trio.py` exercises offline standalone HTML, the two-edition container, and the restricted opaque iframe. `verify_cards.py` decodes each GIF, checks the four original disc loops and fixed player panels, the three new story props across 80 distinct frames each, and byte-identical ZIP contents. `../polish/verify_clocks.py` tests audio-loop boundaries in real time. No legacy program is needed for any test.

`../ASSET-NOTES.md` records sources, exact versions, limitations and measurements. In the offline HTML, accounts and replies are simulated. The 11.5 banner is now a noninteractive PAC-MAN crop from the adjacent period reference, not a live ad; the chat dock uses the body color of the active skin. The separately packaged [Cloudflare Friends Edition](../../cloud/README.md) replaces the local accounts, roster and IM delivery with a live backend.

The dedicated IM pass lives in `../conversations/`. `im.js` still owns 5.6 and 11.5 IM state. `../conversations/eight.js` now owns the researched 8.0 conversation, independent of the from-memory client.

The current desktop starts each fresh edition at local sign-in. See [the login / sound recovery notes](../encore/README.md) for the 245/565 vs 929 dialogs and original rendered media.
