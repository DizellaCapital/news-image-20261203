# The World in One Day — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/DizellaCapital/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/DizellaCapital/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Bounty: [make.fun/bounty/news-image-20261203](https://make.fun/bounty/news-image-20261203)

A newspaper front page that sums up the world's news of Thursday
3 December 2026 in one image: 31 stories from 12 regions, 13
scenes drawn in code, a world map with numbered pins, an IN NUMBERS
strip, a timeline of the day, and a date-check strip that keeps
1 December news out of the day's record.

Lead story: Russian strikes kill 24 across Ukraine and damage the
German embassy in Kyiv — 10 dead in the capital, 6 at a bus station
in Kharkiv, more than 90 hurt. Also on the page: a migrant boat
capsizes off Mauritania (224 dead, 171 saved); Kim Jong Un ends his
first state visit to China and heads home by train; November is the
first month ever past 2C above pre-industrial (2.05C, Copernicus);
NASA's Europa Clipper swings past Earth at 20:14 UTC; South Korea's
Supreme Court upholds a five-year term for ex-first lady Kim Keon Hee
(nine years total); a storm swamps 20,000 tents in Gaza; Nepal
declares 3,915 missing in the August glacier surge dead; Brent holds
$95.53; debris from an intercepted Houthi missile hits a Riyadh
tower, 4 hurt; Salvadoran troops land in Haiti; a M5.3 quake shakes
Mackay, Queensland; Los Angeles cleans up after the storm.

## How it is made

`main.py` (Python 3.13, standard library only: os, struct, zlib)
draws the page with a hand-built 5x7 bitmap font and a small PNG
encoder, and writes `entry.png` (1024x1024, under 1 MiB) to
`$MAKEFUN_OUTPUT_DIR`. No network, no outside files. Two runs write
byte-identical output. Every story on the page carries a source and a
verification badge (CONFIRMED / REPORTED / OFFICIAL / CLAIM /
FORECAST); facts were checked against wire and agency reporting on
3 December 2026.

Run it:

```
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
