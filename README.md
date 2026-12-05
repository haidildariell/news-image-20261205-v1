# The World in One Image — Saturday, 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/haidildariell/news-image-20261205-v1/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/haidildariell/news-image-20261205-v1/reward.svg)](https://make.fun/bounty/news-image-20261205)

[make.fun bounty: news-image-20261205](https://make.fun/bounty/news-image-20261205)

A one-page newspaper front page summing up the world's news of
Saturday, 5 December 2026, drawn entirely in code: a dawn scene at
Fort Hood for the day's lead story — the first US military execution
in 65 years, by firing squad — plus eleven illustrated story cards
from every region (Kim's China visit, Gaza floods, the Sarov blast,
Kyiv strikes, an F-16 down over Hormuz, NVIDIA's missed SEC filing,
India's rate hike and women's quota, Gukesh's title-match draw, the UN's
$2.8B Horn of Africa appeal, and the Pakistan miners killings), a timeline strip, a
day-in-numbers strip, and an also-today strip.

## How it works

`main.py` (Python 3.13, standard library only) draws the whole
1024x1024 image from scratch: an embedded 5x7 pixel font, hand-rolled
drawing primitives (rectangles, lines, triangles, discs), and its own
PNG encoder (zlib + struct). No network, no external files, no
randomness — two runs write byte-identical output.

Run it:

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

It writes `entry.png` (1024x1024, under 1 MiB) to the output directory.
