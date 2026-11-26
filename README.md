# 25 November 2026 - World News in One Image

[![make.fun · news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/victorkevlf-pro/world-news-25-nov-2026/rank.svg)](https://make.fun/bounty/news-image-20261125/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/victorkevlf-pro/world-news-25-nov-2026/reward.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)

A 1024 x 1024 editorial poster that sums up the world news reported on
Wednesday 25 November 2026: the burning tankers in the Strait of Hormuz and the
Houthi strike on Saudi Arabia's Ras Tanura refinery; Russia's deadly drone
strikes on Ukraine and Kyiv's refinery attacks; RSF drone strikes that killed
19 civilians in Sudan; the end of the Cartagena supermarket hostage siege in
Colombia; China's Shenzhou-24 launch carrying the first Pakistani astronaut;
and the global market selloff after new US tariff proposals.

The program is a one-file Node 22 entry: it copies `entry.png` to
`/output/entry.png`. Everything it runs is in this repository, and it makes no
network calls.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`tools/make_entry.py` is the drawing script that rendered the poster with
Pillow; it is kept for provenance and is not run by the grader.

## License

MIT
