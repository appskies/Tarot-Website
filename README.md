# Zodya, landing site

Marketing and legal website for **Zodya** (App Store: "Zodya: Tarot AI & Horoscope", Google Play: `com.skiestech.tarot`), served by GitHub Pages at https://zodyatarot.app/ (custom domain in `CNAME`). Push to `main` to deploy.

## Hand-written pages

`index.html`, `contact.html`, `privacy.html`, `terms.html`, with English and Arabic through `js/i18n.js` and `locales/{en,ar}.json`. Crawlers and AI assistants don't run JavaScript, so the static English text in the HTML must equal `locales/en.json` (`tools/check_site.py` checks it). The home page's JSON-LD block is written by the build.

## Generated pages (never edit by hand)

- `tarot-card-meanings/`: a hub and 78 card pages. The upright, reversed, love and yes or no texts, the yes/no verdicts and the card images come from the Zodya iOS app at a git ref: `python3 tools/import_app.py --app <path to the Zodya iOS repo> [--ref origin/main]` writes `data/tarot-cards.json` and `Assets/cards/`. Run it again after the app changes a card text.
- `zodiac-signs/` and `zodiac-compatibility/`: the copy and the traditional element rule are in `tools/zodiac.py` (the app has no per-sign profile text).
- `faq/`: `tools/faq.py`. Every app fact there must be true of the current release.
- `best-tarot-apps/`: `tools/comparison.py`. Every fact about another app comes from its own App Store and Google Play listing; re-check all entries and update `CHECKED` before changing the page. No ratings or rankings.
- `labyrinthos-alternative/` and `co-star-alternative/`: `tools/alternatives.py`, same sourcing rule as `best-tarot-apps/`.
- `sitemap.xml`, `llms.txt` and the JSON-LD of `index.html`.
- Site-wide facts (store links, publisher, the one-sentence definition) live in `tools/config.py`.

```bash
python3 tools/build.py                                   # regenerate everything
python3 -m unittest discover -s tools -p 'test_*.py'     # unit tests
python3 tools/check_site.py                              # titles, canonicals, links, JSON-LD, static English, sitemap, robots.txt, llms.txt
```

CI (`.github/workflows/site-check.yml`) runs the tests, rebuilds and fails if the committed pages differ, then runs the checks.

## Search and AI crawlers

`robots.txt` allows every crawler and names the AI search and assistant crawlers explicitly. `3f6b716a8c66ec7ba27d7834592d95f9.txt` is the IndexNow key; after a deploy, submit changed URLs with it to https://api.indexnow.org/indexnow.
