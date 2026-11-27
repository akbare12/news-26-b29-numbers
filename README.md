# The World in One Page — 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b29-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b29-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

**50 stories. One image. Thursday, 26 November 2026.**

## Layout V27

A new arrangement, visually distinct from earlier variants: a full-width
Macy's balloon art band across the top (headline, WHY IT MATTERS and stat
bar sit in a solid dark band *below* the art — no text on the art), then
Hormuz (left 50%) vs Trump tariffs (right 50%), a 2×5 card grid, and a
bottom row with a pinned world map (left 45%) beside 37 ALSO stories in
3 columns (right 55%), closed by a day-in-brief timeline strip and a
sources footer. All artwork is drawn programmatically — no photographs,
and no text is ever placed over artwork.

## The three heroes

1. **Macy's 100th Thanksgiving Parade POSTPONED** — first weather
   postponement ever. Gusts 60 mph; back Sat 28 Nov 08:30 ET. [C]
2. **IRGC claims mines hit 2 tankers in Hormuz** — one a 2M-barrel
   supertanker; Brent $93.8 (+0.9%). [CL]
3. **Trump tariffs: markets rebound** — the 14-partner salvo looks milder
   than feared; STOXX +1.6%, MSCI +0.4%. [C]

Cards include Bogor (13 dead, 13 missing), Kyiv (113 drones, 7 wounded),
Gaza, Jerusalem, Pyongyang, Washington (FCC clears 1M SpaceX satellites),
London (migration 77,000), Moscow, Bangkok and Cologne.

## Date check

Every item happened or developed on Thu 26 Nov 2026. Tags: `[C]`
confirmed · `[R]` Russian claim · `[CL]` claim or 25 Nov event reported
26 Nov. Items from 25 Nov (e.g. Ras Tanura) are marked `25 Nov` + `[CL]`.

## How it is built

- `gen.py` renders `entry.png` (1024×1024) at build time with Pillow.
  Every string is measured with PIL font metrics against its real column
  width — no truncation, no ellipsis — and the build asserts the fit, the
  50-story count, zero duplicate stories (≥3 shared distinctive words),
  and that no hero stat number repeats in ALSO.
- `main.py` is **stdlib-only** (`os`/`shutil`/`sys`/`hashlib`): at grade
  time it copies the committed `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` and verifies the SHA-256.

## Verification

- `entry.png` SHA-256: `b50f15bc23dc729bae643cdbf1f286983f58406c407112eca7c168325079bad4`
- `entry.png` size: `180204` bytes
- Dimensions: `1024×1024`
- Stories: `50` (3 heroes + 10 cards + 37 ALSO)
- Stdlib-venv simulation: exit 0, output SHA-256 matches the committed file.
- Rendered: 27 Nov 2026 (build-time `gen.py`, Pillow).

## Sources

Reuters · AP · BBC · CNN · NPR · UKMTO · ONS · KCNA. All facts checked
against the 26 November 2026 canon before render.
