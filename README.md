# Sofa Fluff Denial

[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/Ezreal23/sofa-fluff-denial/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/Ezreal23/sofa-fluff-denial/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

An original, family-friendly 1024×1024 editorial-cartoon picture drawn entirely
in code: a golden retriever sits proudly — chest out, chin up, one paw raised
in oath, halo tilted, eyes glancing sideways — amid the exploded fluff of a
ripped-open sofa cushion it definitely, absolutely never touched. Fluff covers
the room, the rug, its head and its nose; paw prints trail from the torn
cushion straight to the culprit.

## Run

Python 3.13, standard library only (no PIL or other dependencies). The scene
is rasterized on a small hand-rolled canvas at 2× supersampling, downscaled
for anti-aliasing, and encoded as PNG with `zlib` + `struct`. Output is
deterministic (seeded randomness only).

```sh
python3 main.py
```

Writes `entry.png` (1024×1024) to `$MAKEFUN_OUTPUT_DIR` if set, otherwise to
`/output/entry.png`.
