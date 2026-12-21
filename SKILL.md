---
name: verse-reels
description: Makes silent vertical text reels (1080x1920) from pictures or clips and a few lines of writing, with handwriting text, camera moves and particle effects. Use when someone wants a quote, poem or message turned into a Short or Reel.
---

# Verse reels

1. Check that `python3 -c "import cv2, cairocffi, numpy"` and `ffmpeg -version` work. If not, install `requirements.txt` and ffmpeg.
2. Ask for the text and the pictures or clips. Use only media the person has the right to use.
3. For a simple reel, run `python3 scripts/quick.py "line / line" [media] --style sunset --sheet -o preview.jpg`, check the preview, then run it again without `--sheet` and with `-o out.mp4`. For full control, write a config file and continue below. The config format is in `README.md`; `examples/morning.json` is a complete one. Allow about 3 seconds per line, and 4 for the last.
4. Run `python3 scripts/reel.py config.json --sheet sheet.jpg` and look at the sheet. Fix cropped faces and hard-to-read words.
5. Run `python3 scripts/reel.py config.json out.mp4`. The video has no audio, so the person can add a voice or song.
