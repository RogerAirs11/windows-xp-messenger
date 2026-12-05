# Put Friends Messenger on your own Cloudflare account

**Power On edition.** The first visit in a tab shows the ASUS A7N8X-E Deluxe → XP SP2 → Welcome sequence before the private sign-in or invite screen. Esc skips it. Choose Enable sound during startup to hear the XP startup sound. The offline and Friends builds include the same updated console rooms, native-size 11.5 faces and in-thumbnail Audible controls. Neither a Windows password nor a Yahoo password is used here. The boot is a browser reconstruction; no BIOS or OS is installed.


This is a **private web messenger**, not a Yahoo login or a bridge to Yahoo’s retired servers. A 5.6 window can talk to an 8.0 or 11.5 window. The same server backs them all. **Do not upload the single-file offline `index.html` as a Pages site.** Static hosting alone would have no accounts or delivery, and that file exceeds Cloudflare’s per-asset limit.

## Deploy the ready-built ZIP

1. Download **`Friends Messenger - Cloudflare.zip`**, unzip it, and open a terminal **inside `Messenger-Friends`**, next to `wrangler.toml`. Install a current Node.js LTS (22 or later recommended) and use a Cloudflare account on **Workers Free**. No paid plan, R2, KV, D1, custom domain, or third-party chat service is required for this design.
2. If you already use the Worker name `messenger-friends-club`, choose a different `name` in `wrangler.toml` so you don’t update the wrong project. Keep the `CLUBS` binding, `FriendsClub` class and `new_sqlite_classes` migration as supplied.
3. In that directory run:
   ```sh
   npm ci
   npx wrangler login
   npm run deploy
   npx wrangler secret put CLUB_SETUP_KEY
   ```
   Deploying before setting the secret is safe: creating a list is **closed** until the secret exists. At the prompt, paste a **random key of at least 24 characters**; for example, generate one with `openssl rand -hex 32`. Store this in your password manager. **Do not** put it in the source, send it to friends, or paste it into this conversation. Wrangler may ask you to register your free `workers.dev` subdomain the first time.
4. Open the **HTTPS `workers.dev` URL printed by Wrangler**, in its own browser tab. Create a list with your screen name and setup key. Save **your personal recovery key**. Then choose **Create one-use invitation** and send that link directly to one friend. Make a fresh link for the next friend. An unused link expires after 24 hours.
5. Your friend opens the link, chooses a name and Messenger version, and saves *their* recovery key. Double-click their name in your roster to chat. The **Friends** button above Start opens the inbox, version chooser, invitations and account settings. Open a different desktop shortcut to use a different version without changing accounts.

**Three different secrets:** the **setup key** lets the host create a list; an **invitation** admits one new member; a **recovery key** signs its holder in as one particular member. Never share a recovery key as an invitation. You do not need a Yahoo ID, email address, or Yahoo password.

## Local run / source rebuild

- **In the ZIP:** `npm ci` then `npm run preview`. Open the local URL Wrangler prints (normally `http://localhost:8787`). Open invitations in a **different browser profile or private window** to test two identities; ordinary tabs use the same cookie. `npm run deploy` uses the already-built `public/` directory; **no Python or original installers are needed**.
- **In the editable workspace:** from `cloud/`, `npm ci`, `npm run assets`, then `npm run preview`. `prepare.py` builds a temporary standalone from current sources, deduplicates the media, and materializes `dist/`. Alternatively pass `--input /tmp/researched.html --output /path/to/dist`. Keep npm packages, rendered exports and Worker test state outside a size-limited workspace; on your own machine the default paths are convenient. The source-tree `predeploy` hook rebuilds the web assets. This is the same application as in the ZIP.
- The keyless preview flag works only on loopback / Arena sandbox hosts. Never add it to production bindings. Browsers that reject embedded cookies need **Open in new tab**. The Arena preview uses **local** workerd data, can disappear, and is not your permanent friends URL. Use test names/messages there.
- `npx wrangler deploy --dry-run` checks the bundle **without uploading it**. To update an existing deployment, reuse the same Worker name, binding, and migration history. Do not delete or recreate the Durable Object namespace to update the UI.

## What actually travels

| Supported in the club | Behavior |
|---|---|
| Direct messages | Server assigns the sender from their session. Text, permitted formatting, Yahoo faces and Unicode work across versions. No scripted buddy replies. Retry IDs prevent double delivery. |
| Presence and typing | Hibernatable WebSockets push changes. Closing the last device makes the member offline. Invisible masks both presence and status text from peers. Typing expires. |
| Offline messages and history | SQLite retains the **latest 200 messages per pair**. Offline recipients see unread counts and history after reconnecting. Opening a conversation marks it read. |
| Buzz and Audibles | Buzz reaches the other account. Click the picture in the inline strip to send an archived ID. The separate arrow **under** it is private preview/stop, never a send. In the library, select then Send. Each live participant plays the movie once; transcript replay is local, never a resend. Old history is silent. Browser autoplay settings apply. No Flash, CDN or service account. |
| IMVironments | Ten selectable environments: nine scenes with recovered art, plus a reconstructed collaborative Doodle. Select one from any version; both participants see the choice. A pair-scoped SQLite row survives refresh and message pruning. Only allowlisted IDs are accepted. Fish Tank has a bounded current, kelp and bubble response. Remote Garfield typing, sending and Buzz move the cabinet art. Crystal answers inside the orb on both live clients without creating another DM. |
| Doodle | Normalized, bounded crayon strokes and erase travel only between the authenticated pair. In-flight previews use WebSockets. SQLite stores the last 96 strokes (128 points max each) and current erase epoch. A reconnect recovers the page; changing a scene never turns drawing data into chat messages. |
| Files | **1 byte–128 KiB** per file, latest **8 files per pair** (also subject to the 200-message window). Downloads require a signed-in participant in that specific conversation. They download as attachments; the server does not render or scan them. Only accept files you trust. |
| Display pictures and contacts | Stock pictures, or a 192px WebP crop rather than the source photograph. Members see the picture; aliases and groups are private to their owner. Contact Details lets you edit or block a peer. |
| Membership | Up to **32 people per list**. Only its owner can issue/cancel invitations or remove members. Removal ends their sessions and deletes their messages/files in this list. **Friends → Account** replaces a lost recovery key while still signed in and revokes the other devices. No email recovery. |

Conferences, live voice/video, webcam streaming, screen capture/sharing, SMS, PSTN calling, Yahoo Mail and the discontinued plug-in/download services **are not connected**. Some period controls open a local preview or explanation. The music room and old desktop extras are local content. This is not compatible with original Yahoo clients or accounts.

## How it fits Free, and what “private” means

- One Worker serves same-origin assets and routes `/api/*`. **One SQLite Durable Object per private list**, not one global chat room. Stored rows, sender/recipient checks, authenticated downloads and per-member socket tags enforce conversation boundaries. No public directory. No polling loop while the socket is healthy. `acceptWebSocket`, socket attachments and hibernation keep the object from staying billed merely because friends leave a window open.
- Static assets are split into 2,185 files. The largest is **3,716,761 bytes** (the Crash game-night GIF), below **25 MiB per file** and **20,000 files per version** on Free. The browser fetches an Audible movie only on playback.
- Cloudflare’s published Workers Free allowance is **100,000 requests/day** and **10 ms CPU per request**. Durable Objects Free supports SQLite: **100,000 requests/day**, **13,000 GB-s/day**, **5M rows read/day**, **100k rows written/day**, **5 GB stored**. These are account allowances, not per-friend guarantees. Check your dashboard and the current [Workers limits](https://developers.cloudflare.com/workers/platform/limits/), [Durable Objects pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/) and [WebSocket hibernation guidance](https://developers.cloudflare.com/durable-objects/best-practices/websockets/). On Free an exhausted limit can stop operations. No load test or paid capacity guarantee is implied.
- Sessions use **HttpOnly, SameSite=Strict, Secure** cookies over HTTPS (30 days). Capability secrets are random, stored hashed, and not logged by the application. Invitations are carried in URL **fragments**, not sent as request URLs. Mutations and WebSocket upgrades require a matching origin. There are server-side limits on message length, files, invites and posting rate. Private responses and photos are not cacheable. Never enable body/header logging of API requests.
- **Not end-to-end encrypted.** HTTPS protects transport; the service operator with access to the Durable Object can read stored content. Members see other members’ screen names and pictures; only the two participants can fetch a DM through the app. The 32-member model is for people you know, not an open public chat service. Different tabs and saved downloads may keep their own copies of messages/files.
- This is an unaffiliated historical reconstruction. The recovered Yahoo, Windows, music and Flash-era art is not relicensed by this package. Check your rights before publishing or replace assets with ones you can distribute. Twemoji and Unicode notices are included separately. No Yahoo or Windows executable, Flash program, private key, chat database or test session is in the ZIP.

## Verification

`verify-config.mjs` exercises the locked production setup path using a disposable local workerd isolate. `verify.py` (Python Playwright, Pillow and Chromium) uses **two independent browser storage contexts** against `npm run preview`, not a mock transport. It tests cross-edition delivery, typing, no demo replies, offline recovery, uploads/downloads, a third member’s isolation, invitation replay, permission checks, profile pictures, invisible status and removal. It also counts playback events on both devices through the HTTP/WebSocket acknowledgement, checks uninterrupted playback during history refresh, local-only replay, and the shared snowball effect. `verify_doodle.py` checks simultaneous in-flight drawing, recovery on another version, erase during a stroke, idempotence, bounds and isolation with a third member. `verify_contexts.py` additionally checks a 390px sign-in, audible hosted music and Buzz, and an actual cross-site iframe: the invitation survives opening in a new tab, and a newly created member can recover after blocked third-party cookies. [Embedding and audio results](../replica/references/friends/context-checks.json). [Recorded checks](../replica/references/friends/checks.json) are in the workspace; nothing here represents a deployment to a user account.
