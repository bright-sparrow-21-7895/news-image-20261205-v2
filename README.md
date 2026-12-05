# news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/bright-sparrow-21-7895/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/bright-sparrow-21-7895/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A program that draws a one-page editorial digest of Saturday 5 December 2026: Bitcoin sliding through $46,000, Nvidia delaying its quarterly report, France and the UK denouncing a forged Macron-Burnham call record, Trump saying Putin is unlikely at the Miami G20, and Eisenkot tasked with forming Israel's government — rendered as a fixed 1024×1024 PNG. Pillow draws it when available; in the standard-library-only grading container a built-in block font and hand-rolled PNG encoder draw the same layout.

## Layout notes

The masthead carries the date and a gold day numeral; the lead panel takes the market story, and the four remaining stories run as numbered rows with region tags, so the page reads top-down like a broadsheet front page.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=940twp2g&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
