[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/harryypotterzz/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/harryypotterzz/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# Saturday, 5 December 2026 — The World's News in One Image

A program that draws one newspaper front page — the whole of Saturday 5
December 2026's world news in a single 1024×1024 image. The day's lead: a
grenade blast wounding soldiers amid Hezbollah protests in Lebanon, with
Bitcoin falling below $50,000, John Bolton jailed and the Fort Hood
execution cleared, Kim Jong Un ending his state visit to China, the WMO
warning El Niño may last into 2027, and winter rains flooding Gaza's camps
filling the rest of the page.

## Run it

```sh
python3 main.py
```

Writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (default `/output`). Python 3.13
standard library only — no network, no third-party packages, no external
fonts or images. The 5×7 bitmap font, the layout, and the PNG encoder are all
written from scratch in `main.py`. Run it twice and the two files are
byte-identical (same SHA-256).

## Layout

- **Masthead** — "THE WORLD IN ONE IMAGE" with the day in large type:
  SATURDAY 5 DECEMBER 2026.
- **Lead story** — the Lebanon grenade blast, with a drawn illustration:
  a city skyline under a blast burst.
- **Two big cards** — Bitcoin below $50,000 on encryption-security fears
  (gold coin), and Bolton jailed with the Fort Hood execution cleared
  (prison bars).
- **Three more stories** — Kim ends his state visit to China, the WMO's
  El Niño warning into 2027, and winter rains flooding Gaza's camps.
- **Footer briefs** — India's women's-reservation bill, Gukesh's draw in
  Game 9 of the World Chess Championship, Norway ousting its Nobel
  committee chair, and the fire that killed five at Russia's Sarov centre.

## Story list (summary)

1. Lebanon — grenade blast wounds soldiers amid Hezbollah protests; the
   prime minister calls off a trip to Qatar as unrest grows.
2. Bitcoin — falls below $50,000 on mounting encryption-security concerns;
   crypto fear at a record low.
3. United States — ex-Trump adviser John Bolton jailed for mishandling
   classified material; the Supreme Court will not stop the Fort Hood
   shooter's execution, set for 5 December.
4. Asia — Kim Jong Un concludes his state visit to China after meeting
   Xi Jinping in Beijing.
5. Climate — WMO warns a powerful El Niño could continue into 2027,
   raising the risk of extreme heat, floods and droughts.
6. Gaza — torrential winter rains flood displacement camps, worsening
   living conditions for displaced families.
7. India — Parliament passes the women's reservation and delimitation bills.
8. Chess — Gukesh vs Sindarov, Game 9 of the World Championship ends in a
   draw; Sindarov holds the lead.
9. Nobel — Norway declines to reappoint Jørgen Watne Frydnes as chair of
   the Nobel Peace Prize committee, a first in the prize's 125-year history.
10. Russia — fire at the Sarov nuclear research centre kills five employees.

Full facts and sources: see [NEWS.md](NEWS.md).
