# Verse Reels

Turn a few lines of text and some pictures into a silent vertical video for Shorts, Reels or TikTok. One Python script, one JSON file, no video editor.

![Frames from the example reel](examples/preview.jpg)

- 1080x1920, 30 fps, H.264, no audio track, so you can add your own voice or music
- Handwriting-style text that appears word by word, with gold highlights
- Slow camera moves over pictures or video clips
- Ten particle effects and eight colour looks

## Install

You need Python 3.9+, [ffmpeg](https://ffmpeg.org) and the cairo library.

```bash
# Ubuntu / Debian
sudo apt install ffmpeg libcairo2
# macOS
brew install ffmpeg cairo

pip install -r requirements.txt
```

The example uses the free font [Great Vibes](https://fonts.google.com/specimen/Great+Vibes). Download and install it first, or set `font` to one you already have. If a font is missing, the script warns you and uses another one.

## Quick start

No config and no pictures needed. Separate lines with `/` and put `*stars*` around gold words:

```bash
python3 scripts/quick.py "The day lets go / and the *sky* stays" --style sunset -o reel.mp4
```

![The six ready-made styles](examples/styles.jpg)

- **Styles:** `sunset`, `night`, `snow`, `rain`, `rose`, `ember`
- **Your own pictures or clips:** add them after the text: `quick.py "Line one / Line two" photo1.jpg photo2.jpg --style rain`
- **Quick look first:** add `--sheet` to save a preview picture instead of a video
- **Fine-tune later:** add `--save-config my-reel.json` when using your own media, then edit that file and run `reel.py`

## Full control with a config

```bash
python3 examples/make_media.py
python3 scripts/reel.py examples/morning.json --sheet sheet.jpg   # quick preview
python3 scripts/reel.py examples/morning.json morning.mp4         # full video
```

There is a second example, `examples/snowfall.json`, with the square layout, snow and the night look:

![Frames from the snowfall example](examples/preview-snowfall.jpg)

## Config

Media paths are relative to the config file. The config is checked before rendering, and mistakes such as a missing file or a misspelled effect are listed in plain words.

| Key | Meaning |
|---|---|
| `length` | Video length in seconds (required) |
| `layout` | `square`, `full`, `tall` or `wide` |
| `font`, `italic`, `size` | Installed font name, `true` for italic, size (about 130) |
| `text_y` | Height of the text, 0 (top) to 1 (bottom) |
| `word_step` | Seconds between words |
| `seed` | Changes the particle pattern |

**`shots`**, in order:

| Key | Meaning |
|---|---|
| `at` | Start time in seconds. The first shot starts at 0 |
| `src` | Picture or video file |
| `from`, `to` | Camera start and end as `[x, y, zoom]` |
| `fx` | `rain`, `glow`, `stars`, `dust`, `embers`, `snow`, `petals`, `redpetals`, `leaves`, `wheat`, or a list |
| `look` | `gold`, `dusk`, `rose`, `mist`, `cold`, `night`, `ember`, `mono` |
| `amount` | Strength of the look, 0 to 1 |
| `t`, `speed` | Video only: where to start, and playback speed |
| `flip` | Mirror the shot |

**`lines`**: `at`, `until`, `rows` (a list of text rows) and optional `y`. Put `*stars*` around a word to turn it gold.

## Use it as a Claude skill

`SKILL.md` lets Claude write the config and run the script for you.

## Test

```bash
python3 tests/test_render.py
python3 tests/test_config.py
python3 tests/test_quick.py
```

## Contributing

Bug reports, new effects and new examples are welcome. Open an issue first for bigger changes, and run the tests before sending a pull request. Only add media you have the right to share.

## Licence

Code: MIT. Fonts are not included and have their own licences.
