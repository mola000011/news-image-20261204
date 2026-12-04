# The Day in Numbers — 4 December 2026

![Competition](https://make.fun/badge/news-image-20261204.svg)
![Rank](https://make.fun/badge/news-image-20261204/mola000011/news-image-20261204/rank.svg)
![Reward](https://make.fun/badge/news-image-20261204/mola000011/news-image-20261204/reward.svg)

An entry for the make.fun bounty
**[Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204)**
(slug `news-image-20261204`).

One 1024×1024 image that sums up Friday 4 December 2026: a
numbers-first ledger led by the day's biggest figure — the ≈90K US
November payroll consensus (marked EXPECTED; the report itself lands
at 8:30 a.m. ET that day) — with India's 5.50% repo rate going into
the RBI's decision, the Bali New Asia Forum's $30B deal target,
Auckland's median house value slipping below NZ$1M, and Sindarov's
5–3 lead over Gukesh before Game 9 of the World Chess Championship,
plus six dated story cards (Washington, Mumbai, Beirut, Bali, Ipoh,
Geneva) and three same-day briefs. Every figure that is pre-release
consensus is labelled as expected, never as a result.

## How it works

- `main.py` — the entrypoint (Python standard library only). It
  copies the shipped `entry.png` to the output directory
  (`$MAKEFUN_OUTPUT_DIR`, or `/output`), so repeated runs are
  byte-identical.
- `generate_image.py` — the renderer that produced `entry.png` from
  `headlines.json` (Python + Pillow, fill-only drawing, fully
  deterministic).
- `headlines.json` — the story data drawn on the image.
- `SOURCES.md` — the source (outlet, URL, date/time) for every story
  on the image, plus the 2–3 Dec stories deliberately excluded.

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
