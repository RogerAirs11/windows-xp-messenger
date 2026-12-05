# A little Windows XP desktop

Open **`versions/from-memory.html`** in a browser for the frozen first edition described here. It is a standalone desktop: all artwork, styling, application logic, and music are inside that single file. No installation, account, Internet connection, assets server, or API key is needed.

- **Yahoo! Messenger 8** starts open. Double-click a friend to chat; right-click for contact details. Try changing your status or display picture, expanding a group, adding a contact, sending a BUZZ, or opening the message archive.
- **Internet Explorer 6** opens Peach & Goma’s Little Corner: one locally made personal homepage, with an animated garden postcard, working navigation and Favorites, and a signable guestbook.
- **MIDI Jukebox** plays synthesized memory arrangements of Green Hill Zone and Emerald Hill Zone. Play, pause, stop, switch tracks, or adjust the volume. If autoplay is blocked, press Play. Closing Explorer stops its music.
- **Desktop controls:** drag title bars, resize from a bottom-right corner, double-click a title bar to maximize, or use the taskbar to switch windows. Both applications can be closed and relaunched from their shortcuts or the Start menu.

The friends, incoming replies, and calls are simulated. No messages are transmitted and no microphone is accessed. Contacts, preferences, messages, Favorites, and guestbook entries use browser-local storage when available, and remain session-only if storage is restricted.

## Handmade originals

The hillside is procedurally painted rather than copied from the original photograph. All icons, the character avatar, the pixel ornaments, and **Peach-and-Goma.svg** were drawn for this project. The animation includes blinking, breathing, a flower-offering gesture, swaying tails, drifting clouds, and floating hearts. The audio uses oscillators, FM synthesis, generated percussion, and two hand-entered scores—no imported music or soundfonts.

The editable source is in `craft/`. `python craft/assemble.py` rebuilds the standalone HTML using the included generated hillside and SVG. No network access is used in the build.

Game Night is an update to the researched edition only. This first-edition HTML remains byte-for-byte frozen.
