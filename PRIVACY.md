# Bubbles for G2: privacy policy

Last updated: 2026-12-08

Bubbles for G2 has **no servers that see your messages**. The app on your phone talks only to the gateway you install on
**your own Mac**, over **your own private Tailscale network**. The developer never receives your messages, contacts, audio
or usage. The one exception to "no other host" is the optional Dashboard Widget redirect described below, which never
sees message content.

## Permissions the app requests

| Permission | Why | Where the data goes |
|---|---|---|
| **Network** (`*.ts.net`, plus `scores.noirgroup.org` for the widget) | Fetch conversations, send messages, transcribe dictation; refresh the optional Dashboard Widget | Conversations, sending and audio go only to the gateway URL you enter (your own Mac on your Tailscale network). The widget redirect host only tells your phone where your gateway is; see below. |
| **Glasses microphone** | Dictating replies and new messages, and only while you hold to talk or choose "Dictate" | The recording is sent to your own Mac, transcribed there on-device (Parakeet / Whisper), then discarded. It is never stored or sent anywhere else. |

## Data handled on your Mac

- **Messages and contacts** are read from your Mac's Messages database through BlueBubbles Server, shaped for the
  glasses display, and returned to your phone. The gateway keeps no copy beyond a few seconds of in-memory cache.
- **Sending:** text you confirm is passed to Messages on your Mac, which sends it as iMessage or SMS.
- **Logs** (`~/Library/Logs/BubblesG2.log`) record events and sizes only, never message text, contact details,
  passwords or tokens.
- **Favorites** you pick on the phone are saved on your Mac (`config/favorites.json`, readable only by your user).
- **Secrets** (BlueBubbles password, gateway tokens) live in a file readable only by your macOS user.

## Optional Dashboard Widget

If you add the Bubbles widget to your glasses Dashboard, the Even App refreshes it about once a minute. Widget
addresses are fixed in the app package, but every user's Mac has a different address, so the Even App first asks
`scores.noirgroup.org` (operated by the developer, NOIR Group LLC), sending your gateway's address and a **read-only
widget key**. That server checks the address is a private Tailscale (`*.ts.net`) HTTPS address and replies only with a
redirect to it; it fetches nothing, stores nothing and never receives message content. Your phone then fetches the
widget text (unread count and your newest conversations) **directly from your own Mac**. The widget key is derived from
your gateway token, unlocks only this summary, and changes whenever you rotate the token. Standard web-server logs on
the redirect host may briefly record request metadata such as IP address and time. Remove the widget from the
Dashboard to stop these requests.

## Data on your phone

The Even App stores the gateway URL, token and widget key locally, so you don't re-enter them. Demo mode uses built-in
made-up conversations, stays on the phone and sends nothing.

## Third parties

- **Even Realities** (Even App, glasses) and **Tailscale** (network) handle data under their own privacy policies.
- If you enable the optional **Even AI** integration, Even's speech recognition transcribes what you say before it
  reaches your gateway. The gateway's Even AI handling is rule-based and uses no external AI service.
- Bubbles for G2 contains no analytics, ads or tracking.

## Removing your data

Run `uninstall.sh` on the Mac to delete the gateway, its tokens, certificate and model. Remove the app in the Even App to
clear the saved URL and token.

Contact: open an issue at https://github.com/whtrbt7/bubbles-for-g2/issues
