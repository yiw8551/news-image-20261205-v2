# A Firing Squad at Fort Hood, a Jet Down, Bitcoin's Crash — 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/yiw8551/news-image-20261205-v2/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/yiw8551/news-image-20261205-v2/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

Entry for the make.fun bounty
[Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205)
($100, top 50 paid; entries close 7 December 2026, 08:00 CST).

One image sums up Saturday 5 December 2026: **40 verified stories across
11 regions and 6 continents** — the Fort Hood firing squad, a US F-16 down
in the Strait of Hormuz amid friendly-fire claims, a Fujian tunnel fire
that killed 26, the Reko Diq siege ending with 8 hostages dead, Bitcoin
crashing below $42,000, China's Tianwen-2 sampling an asteroid, The Gambia
voting with marbles, and more. This is the late-window rebuild: the first
version was built from the morning news pool, this one from the full day.

Layout follows the newspaper front-page pattern: masthead and lede, a
six-part UTC timeline, a six-number strip, 13 numbered scene cards (3 big
with "Why it matters"), a world map with matching numbered pins, 27 further
briefs with sources, and honest DATE CHECK and HOW SURE boxes.

## How it works

`render.py` (pure Python standard library, no PIL) draws the page with a
5x7 bitmap font defined in code, hand-drawn scenes and a coarse world map,
and writes `entry.png` (1024x1024). `main.py` copies that image to the
output directory. Both runs write byte-identical output.

```sh
python3 render.py   # writes entry.png
python3 main.py /output
```

## Verification

Every story was checked against at least one named reputable source on
5 December 2026; the verified list is in the build notes. Stories from
other dates are flagged in the image's DATE CHECK box, never passed off
as 5 December news. All scenes are hand-drawn, not photographs.

## License

MIT — see LICENSE.
