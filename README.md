# The Daily Oracle — 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/DizellaCapital/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/DizellaCapital/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Bounty: [make.fun/bounty/news-image-20261203](https://make.fun/bounty/news-image-20261203)

A newspaper front page that sums up the world's news of Thursday
3 December 2026 in one image.

Lead story: Warren Buffett, the Oracle of Omaha, has died at 96.
Berkshire Hathaway announced on 1 December that he passed away
peacefully; tributes poured in from Omaha to Wall Street through
3 December. Born 30 August 1930, he took control of Berkshire in
1965 and built it from a $20 million textile mill into a
$1.2 trillion empire. He was CEO until the end of 2025
and chairman until September 2026; Greg Abel succeeded him.

Also today: Kim Jong Un arrives in Beijing for his first state visit
to China in 15 years; the U.S. House votes to force the release of
more Epstein files; Brent crude passes $96 a barrel; Los Angeles
warns of life-threatening deluge; Russian strikes kill 24
across Ukraine; Oxford names "slopaganda" its Word of the Year 2026.

## How it is made

`main.py` (Python 3.13, standard library only) draws the page with a
hand-built 5x7 bitmap font and a small PNG encoder, and writes
`entry.png` (1024x1024) to `$MAKEFUN_OUTPUT_DIR`. No network, no
outside files. Two runs write byte-identical output.

Run it:

```
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
