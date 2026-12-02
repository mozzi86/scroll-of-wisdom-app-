# Wisdom

![The popup showing one word, lined up on its focus letter](docs/screenshot.png)

Select text in any program and press **Ctrl + Alt + W**. A small popup appears
at the pointer and shows the selection one word at a time, each word lined up
on the same focus letter, so your eyes never have to move.

This is the Linux reader for [Scroll of Wisdom](../../README.md),
with the same reading rules as its macOS and Windows readers: full stops,
commas and paragraphs get a short extra pause, and long words stay a little
longer.

It reads Wayland's primary selection directly, so nothing is copied and the
clipboard stays as it was. The popup closes two seconds after the last word.

## Keys

| Key | What it does |
|---|---|
| `Esc` or `Q` | Close |
| `Space` | Pause or continue |
| `R` | Read again from the start |
| `↑` / `↓` | Faster or slower, 1 to 27 words per second (remembered) |
| `←` / `→` | Previous or next sentence |
| `?` | Show the keys |

## Install

```sh
bin/install
```

Then bind a key in `~/.config/hypr/bindings.lua`:

```lua
o.bind("CTRL + ALT + W", "Read selection", "wisdom")
```

`wisdom some text` reads the given text instead, and `wisdom -` reads standard
input.

## Requirements

A Wayland compositor with layer-shell (Hyprland, Sway, KDE), `wl-clipboard`
and `layer-shell-qt`. The popup follows the pointer on Hyprland and sits in
the middle of the screen elsewhere.

## Develop

```sh
bin/build   # build/wisdom
bin/test    # Qt Test, offscreen
```

MIT licensed.
