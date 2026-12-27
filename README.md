<p align="center">
  <img src="docs/logo-256.png" width="128" height="128" alt="Scroll of Wisdom logo: a papyrus scroll with the Eye of Horus">
</p>

<h1 align="center">Scroll of Wisdom</h1>

<p align="center">
  <b>Read with your eyes held still.</b><br>
  One word at a time, at a fixed point, from 1 to 27 words per second.<br>
  A 42-chapter scroll of human knowledge in English, German and Arabic, plus a reader for any text you select.
</p>

<p align="center">
  <a href="https://github.com/mozzi86/scroll-of-wisdom-app-/releases/latest"><b>Download</b></a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#apps">Apps</a> ·
  <a href="#build-it-yourself">Build</a> ·
  <a href="#deutsch">Deutsch</a>
</p>

---

## How it works

Normal reading spends much of its time moving the eyes from word to word. Scroll of Wisdom shows each word on the same spot, aligned on one letter slightly left of its middle, so your eyes never have to move.

```
        │
    wis d om
        │
```

- **Focus letter.** Every word is lined up on a highlighted letter between two tick marks, the point where the eye recognises a word fastest.
- **Coloured letters.** Consonants, vowels and the focus letter each have their own colour, chosen separately for light and dark mode.
- **Natural rhythm.** Full stops, commas and new paragraphs get a short extra pause, and long words stay a little longer.
- **Your pace.** 1 to 27 words per second. *Climb* raises the speed by one word per second every 150 words, to find where meaning starts to fall apart.

| Words per second | What it feels like |
|---:|---|
| 4–5 | Normal reading speed |
| 8–12 | Most people still follow easy prose with the eyes held still |
| ~15 | Words are recognised, but stop joining into sentences you remember |
| 27 | The top speed of the reader |

## The scroll

Forty-two short chapters, about 7,300 words, each written to be read in under a minute.

| | Chapters |
|---|---|
| **The world** | Where you are · Numbers and proof · Matter and energy · Space, time and light · Atoms and bonds · The Earth |
| **Life** | What you are · The living cell · Evolution · The web of life · The body · Medicine and germs · The mind and behaviour |
| **People** | The human story · Language and writing · How economies work · Machines and energy · Information and computers · Law and justice · Living together |
| **Meaning** | Art and beauty · Music and story · The great questions · Faith and the sacred · Time and endings |
| **Living well** | How to know · How to think · The weather of the mind · How to treat others · Love and belonging · Work and craft · Money and enough · Habits and change · Courage and fear · Speaking and conflict · Learning how to learn · Solitude and stillness · Luck, risk and uncertainty · Leading and following · Growing old · The short version |

Available in **English**, **Deutsch** and **العربية** (right-to-left, with Arabic letters kept joined).

The German and Arabic texts are translations that no native speaker has reviewed yet. Corrections are welcome.

## Book feed

A second view, **Books**, shows a vertical card feed of short insights. Each card is one idea in about 60 to 140 words, with the book, author, topic, a free legal source badge, deck progress, and a reading-time estimate.

- **Smart Read** opens that card in the same ORP reader.
- **Read Deck** plays every card of the book in order.
- Save and Mark read stay in the browser (`localStorage`).
- Filter by topic, book, saved, or unread.
- **Add / Import** stores private notes or a JSON deck on this device only.
- The feed is endless: scrolling near the bottom appends the next batch, unread cards first, then a fresh shuffle of the local library. When the network allows it, the page may also add public-domain passages from Wikisource. Gutendex is supported as a public-domain catalogue, but browsers often block it with CORS, so a failed request falls back to Wikisource and then to the local stream.

The curated library has 16 books and 70 cards in English and German. Arabic keeps the rest of the app and shows the English cards. Sources are Project Gutenberg, Projekt Gutenberg-DE, Wikisource, and OpenStax (CC BY), plus two original takeaway decks. The cards are original explanations, not copied book text.

Decks live in [`content/books/`](content/books/). Rebuild the single-file page with:

```bash
python3 content/books.py          # validate and inline the decks
python3 content/books.py --check  # validate only
python3 content/merge.py          # chapters, then books
```

## Apps

| Platform | What it does | Get it |
|---|---|---|
| **Web** | The full scroll, book feed, and reader in one HTML file. Works offline. | [`index.html`](index.html) |
| **Android** | The scroll as an app, with full-screen mode. Select text in any app, tap **Scroll of Wisdom**, and it is read out at 5 words per second. | `ScrollOfWisdom-Android.apk` from [Releases](https://github.com/mozzi86/scroll-of-wisdom-app-/releases/latest) |
| **iPhone / iPad** | The scroll as an app. Select text, **Share › Scroll of Wisdom**. | Build from [`ios/`](ios) with Xcode (see below) |
| **macOS** | Select text anywhere and press **⌃ ⌥ W**. A small window follows the mouse and shows the words. **↑ ↓** change the speed, **Space** pauses, **← →** jump by sentence, **R** starts again, **?** shows the keys, **Esc** closes it. Lives in the menu bar. | `ScrollOfWisdomReader-Mac.zip` from [Releases](https://github.com/mozzi86/scroll-of-wisdom-app-/releases/latest) |
| **Windows** | Select text anywhere and press **Ctrl + Alt + W**. Same window at the mouse, with the same keys. Lives in the notification area and starts with Windows. | `ScrollOfWisdomReader.exe` from [Releases](https://github.com/mozzi86/scroll-of-wisdom-app-/releases/latest) |
| **Linux** | Select text anywhere and press **Ctrl + Alt + W**. A small popup at the pointer shows the words, with keys for speed, pause and sentences. **Esc** closes it. For Wayland desktops such as Hyprland. | Build from [`desktop/linux/`](desktop/linux) (see below) |

### First start

- **Android:** allow installing from this source when asked. Requires Android 10 or newer.
- **macOS:** the app is not notarised by Apple. Right-click it › **Open** › **Open** the first time. For ⌃⌥W, allow it once under *System Settings › Privacy & Security › Accessibility*.
- **Windows:** the exe is not signed. If SmartScreen appears: **More info** › **Run anyway**.
- **Linux:** bind a key to the `wisdom` command in your compositor; [`desktop/linux/README.md`](desktop/linux/README.md) has the line for Hyprland.

The macOS and Windows readers copy your selection with a simulated copy command and put your previous clipboard text back afterwards. Images on the clipboard are not restored. The Linux reader reads the selection directly and leaves the clipboard alone.

## Build it yourself

Everything builds from the command line, without opening an IDE.

```bash
# Android: needs JDK 17 and the Android SDK (build-tools 34, platform 34) in ~/Library/Android
android/build.sh <versionCode> <versionName>

# macOS: needs the Xcode command line tools; "install" also copies it to ~/Applications
desktop/mac/build.sh install

# Windows, built on a Mac: needs the .NET 8 SDK in ~/Library/dotnet8
desktop/windows/build-on-mac.sh
# or on Windows itself, with the compiler that ships with Windows:
desktop/windows/build.bat

# Linux: needs Qt 6 (base, declarative, wayland), layer-shell-qt and wl-clipboard
desktop/linux/bin/build      # or bin/install, which builds an Arch package and installs it

# iPhone: needs Xcode, your Apple team ID in ios/team.local, and the phone connected
ios/build.sh device
```

The Android build creates its own signing key on first run (`android/release.keystore`). Keep it: updates only install over an app signed with the same key. It is excluded from the repository on purpose.

## Run it on every device

`index.html` is self-contained. Open it directly in a browser and the scroll, book feed, and Smart Reader work offline, including from `file://`.

For phones, Macs, and Windows PCs on the same network or Tailscale, serve the folder from the Omarchy / Arch laptop. Python 3 is enough; there are no extra packages.

```bash
# from the repository root
bin/serve
# defaults: HOST=0.0.0.0 PORT=8787
HOST=127.0.0.1 PORT=9000 bin/serve
```

The script prints:

- `http://127.0.0.1:8787/` for the laptop itself
- LAN addresses for other machines on the same Wi-Fi
- Tailscale addresses when `tailscale` is installed

Then:

| Device | How to open it |
|---|---|
| **Omarchy / Arch laptop** | `bin/serve`, then the local URL. Optional: copy [`desktop/linux/scroll-of-wisdom-web.service`](desktop/linux/scroll-of-wisdom-web.service) to `~/.config/systemd/user/`, edit the paths if the clone is not `~/scroll-of-wisdom-app-`, then `systemctl --user enable --now scroll-of-wisdom-web`. |
| **Phone (Android or iPhone)** | Open the Tailscale or LAN URL in the browser. Add to Home Screen for a standalone window. The existing Android and iPhone apps still wrap the same `index.html`. |
| **Mac or Windows PC** | Open the Tailscale or LAN URL in any current browser. The desktop selection readers are unchanged. |

The page includes a web app manifest and mobile viewport tags so a phone can pin it from the Omarchy server. Those tags do not change `file://` use, and the Android / iOS build scripts still wrap `index.html` the same way.

Binding to `0.0.0.0` makes the page reachable from other devices. Use `HOST=127.0.0.1` if you want the server on the laptop only.

### Project layout

```
index.html          the whole web app: scroll text, book feed, reader, three languages
content/            chapter JSON, book decks, and the scripts that merge them into index.html
bin/serve           zero-dependency local server (Python http.server)
manifest.webmanifest  PWA manifest for Add to Home Screen
android/            WebView wrapper with full-screen mode and the "process text" action
ios/                SwiftUI + WKWebView app with a share extension
desktop/mac/        menu bar reader (Swift, AppKit)
desktop/windows/    tray reader (C#, WinForms, .NET Framework 4.8)
desktop/linux/      popup reader for Wayland, plus a sample systemd user unit for the web app
logo/               the logo, drawn from code, and every icon size the apps need
```

## License

[MIT](LICENSE). The scroll's text is part of this project and shares the same license.

---

## Deutsch

**Scroll of Wisdom** zeigt Text Wort für Wort an einer festen Stelle, damit die Augen stillhalten können. Enthalten ist eine Schriftrolle mit 42 Kapiteln über Wissen und Lebensweisheit, auf Deutsch, Englisch und Arabisch, dazu ein Bücher-Feed mit kurzen Karten, die derselbe Leser abspielen kann.

Lokal starten: `bin/serve` (Standard `0.0.0.0:8787`). Die Seite bleibt eine einzige `index.html` und läuft auch offline.

- **Handy (Android, iPhone):** die Schriftrolle als App, mit Vollbild. Text in einer anderen App markieren und *Scroll of Wisdom* wählen (Android im Markier-Menü, iPhone über *Teilen*).
- **Mac:** Text markieren, **Control + Option + W**. Ein kleines Fenster folgt der Maus, 5 Wörter pro Sekunde, **Pfeil hoch / runter** ändert das Tempo (1 bis 27), **Leertaste** pausiert, **Pfeil links / rechts** springt satzweise, **R** beginnt von vorn, **?** zeigt die Tasten, **Escape** schließt.
- **Windows:** Text markieren, **Strg + Alt + W**. Gleiches Fenster und gleiche Tasten, startet mit Windows.
- **Linux (Wayland):** Text markieren, **Strg + Alt + W**. Kleines Fenster am Mauszeiger; Pfeiltasten ändern das Tempo, **Escape** schließt. Wird aus [`desktop/linux/`](desktop/linux) gebaut.

Die fertigen Apps für Android, Mac und Windows liegen unter [Releases](https://github.com/mozzi86/scroll-of-wisdom-app-/releases/latest).
