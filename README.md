# Hamster vs. Croissant: The Wordless Rescue

[![make.fun · u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![rank](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/glenbergk-commits/hamster-croissant/rank.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![reward](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/glenbergk-commits/hamster-croissant/reward.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)

An entry for the make.fun bounty
[Hamster vs. Croissant: The Wordless Rescue](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f).

## The picture

The rescue is underway and nobody is helping. A tiny hamster --
cheek pouch already stuffed, brow set, one sweat drop earned --
has roped a croissant several times its size and is dragging it
across the kitchen counter toward home: a little crate house
with a round door and an empty bowl waiting in front of it.
Behind the croissant, a buttery sheen and a trail of crumbs mark
the long road from the bakery basket it was stolen from. No
words anywhere; the strain, the scale gap and the trail tell
the whole story.

## How it is made

- `artwork.py` paints the scene with Pillow from fixed
  coordinates only, so every run produces a byte-identical
  PNG that can be regenerated and compared at any time. The
  scene is painted at twice its final size and downscaled
  once, which keeps the edges smooth. Translucent work (the
  window glow, the soft shadows, the drag trail's sheen, the
  pastry highlights) is painted on its own layers and
  composited, so it blends instead of overwriting.
- `entry.png` is the finished picture, 1024 by 1024 pixels.
- `main.py` is the program the grader runs. Using nothing but
  the standard library, it copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`) and
  verifies the copy byte for byte.

## Regenerating the picture

```sh
pip install pillow
python3 artwork.py entry.png
```

## License

MIT — see `LICENSE`.
