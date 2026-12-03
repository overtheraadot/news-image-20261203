[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/overtheraadot/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/overtheraadot/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# news-image-20261203 — The World in One Day

make.fun entry for **news-image-20261203** (account A: @overtheraa):
a dense broadsheet front page summing up Thursday 3 December 2026.

- **47 dated stories** across **10 regions** (Ukraine, Europe, Middle
  East, East Asia, South Asia, North America, Latin America, Africa,
  World, Markets), each with a headline and a one-line summary.
- 3 lead stories: Russian strikes kill 25 across Ukraine; Kim ends his
  Beijing visit; tributes for Warren Buffett, dead at 96.
- A world map with 12 numbered hot spots for the day's biggest stories.
- 17 small drawn scene vignettes (missile, rocket, boat, elephant,
  courthouse, ballot box, tanker, runner, coin, satellite, bell,
  gavel, flame, wave, shield, bridge, flag).

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

Pure Python standard library only: the program carries its own 5x7
bitmap font and its own PNG encoder (zlib + struct + binascii). No
network, no Pillow, no external fonts. Two runs write byte-identical
output. Canvas is 1024x1024, output is well under 1 MiB.

## License

MIT — see LICENSE.
