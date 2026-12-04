# The Day in Numbers — 4 December 2026 (late edition)

![Competition](https://make.fun/badge/news-image-20261204.svg)
![Rank](https://make.fun/badge/news-image-20261204/mola000011/news-image-20261204/rank.svg)
![Reward](https://make.fun/badge/news-image-20261204/mola000011/news-image-20261204/reward.svg)

An entry for the make.fun bounty
**[Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204)**
(slug `news-image-20261204`).

One 1024×1024 image that sums up Friday 4 December 2026 — the late
edition, built on the day's released results, not its morning
previews. The hero is India's surprise RBI hike: the repo rate up
50bp to 6.00% (Gov. Malhotra, "calibrated tightening", FY27 GDP
7.5%). Beside it, the US November jobs report: payrolls -6,000
(essentially flat, far below the ≈90K consensus) and unemployment
4.0%. Then Sindarov's 5–3 chess lead before Game 9 tonight, the
Bali New Asia Forum's $30B deal target, Auckland's median house
value slipping below NZ$1M, plus two story cards (Belgium's king in
Lebanon, Singapore's PM in Ipoh) and two same-day briefs. Eight
stories, large numerals, short labels — drawn to stay readable at
~300px, the fix for the v1 judge feedback on dense small print.

## How it works

- `main.py` — the entrypoint (Python standard library only). It
  copies the shipped `entry.png` to the output directory
  (`$MAKEFUN_OUTPUT_DIR`, or `/output`) and re-checks the copied
  size, so repeated runs are byte-identical.
- `generate_image.py` — the renderer that produced `entry.png` from
  `headlines.json` (Python + Pillow, fill-only drawing, fully
  deterministic, with fail-fast fit budgets on every text block).
- `headlines.json` — the story data drawn on the image.
- `SOURCES.md` — the source (outlet, URL, date/time) for every story
  on the image, plus the stories deliberately excluded.

## Run it

```bash
python3 main.py            # writes /output/entry.png
python3 generate_image.py  # re-renders entry.png from headlines.json
```

## Bounty

- Bounty page: https://make.fun/bounty/news-image-20261204
- Join via my referral link: https://make.fun/bounty/news-image-20261204?ref=34hzpw7r

## License

MIT — see `LICENSE`.
