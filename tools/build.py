#!/usr/bin/env python3
"""Build the generated pages of zodyatarot.app.

    python3 tools/build.py

- tarot-card-meanings/: a hub and 78 card pages from data/tarot-cards.json (tools/import_app.py writes it from the app)
- zodiac-signs/: a hub and 12 sign pages, zodiac-compatibility/: the compatibility chart (tools/zodiac.py)
- faq/: the FAQ with FAQPage JSON-LD (tools/faq.py)
- best-tarot-apps/ (tools/comparison.py), labyrinthos-alternative/ and co-star-alternative/ (tools/alternatives.py)
- sitemap.xml and llms.txt from the list of pages

GitHub Pages serves the repository as it is, so the output is committed. Never edit generated pages by hand.
"""
import datetime, hashlib, html, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import alternatives, cards, comparison, config, zodiac, faq, layout  # noqa: E402
from config import SITE, DEFINITION, APP_STORE, PLAY, STORE_NAME  # noqa: E402

e = html.escape
HAND_WRITTEN = ["index.html", "contact.html", "privacy.html", "terms.html"]


def write(path, text):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def load_cards():
    data = json.loads((ROOT / "data" / "tarot-cards.json").read_text(encoding="utf-8"))
    return sorted(data["cards"], key=cards.sort_key)


def card_label(c):
    if c["arcana"] == "Major":
        return f"Major Arcana, card {c['number']} ({c['numeral']})" if c["number"] else "Major Arcana, card 0"
    return f"Minor Arcana, suit of {c['suit']}"


def card_page(c, deck):
    i = deck.index(c)
    prev_c, next_c = deck[i - 1], deck[(i + 1) % len(deck)]
    name = c["name"]
    facts = [("Arcana", "Major Arcana" if c["arcana"] == "Major" else "Minor Arcana")]
    if c["arcana"] == "Major":
        facts.append(("Number", f"{c['number']} ({c['numeral']})" if c["number"] else "0"))
    else:
        facts += [("Suit", c["suit"]), ("Element", c["element"])]
    if c["zodiac"]:
        facts.append(("Zodiac sign", f'<a href="../../zodiac-signs/{c["zodiac"].lower()}/">{c["zodiac"]}</a>'))
    facts.append(("Yes or no", e(c["verdict"])))
    dl = "\n".join(f"                    <div><dt>{k}</dt><dd>{v if k in ('Zodiac sign',) else e(v)}</dd></div>" for k, v in facts)
    qa = [(f"What does {name} mean upright?", c["upright"]), (f"What does {name} mean reversed?", c["reversed"]),
          (f"What does {name} mean in love?", c["love"]),
          (f"Is {name} a yes or no card?", f"{c['verdict']}. {c['yesNo']}")]
    intro = (f"{name} is a card of the {card_label(c)}. Here is what it means upright, reversed, in love and as a "
             f"yes or no answer, from the card guide in the Zodya app.")
    body = f"""        <article class="container article card-article">
            <nav class="crumbs" aria-label="Breadcrumb"><a href="../../">Home</a> / <a href="../">Tarot card meanings</a> / <span>{e(name)}</span></nav>
            <div class="card-head">
                <figure class="card-figure">
                    <img src="../../Assets/cards/{c['slug']}.webp" alt="{e(name)} tarot card from the Zodya deck" width="300" height="493">
                </figure>
                <div class="card-intro">
                    <h1 class="article-title">{e(name)} tarot card meaning</h1>
                    <p class="lede">{e(intro)}</p>
                    <dl class="facts">
{dl}
                    </dl>
                </div>
            </div>
            <section class="meaning" id="upright">
                <h2>What does {e(name)} mean upright?</h2>
                <p>{e(c['upright'])}</p>
            </section>
            <section class="meaning meaning-reversed" id="reversed">
                <h2><img class="flip-thumb" src="../../Assets/cards/{c['slug']}.webp" alt="" width="28" height="46">What does {e(name)} mean reversed?</h2>
                <p>{e(c['reversed'])}</p>
            </section>
            <section class="meaning" id="love">
                <h2>What does {e(name)} mean in love?</h2>
                <p>{e(c['love'])}</p>
            </section>
            <section class="meaning" id="yes-or-no">
                <h2>Is {e(name)} a yes or no card?</h2>
                <p><strong class="verdict">{e(c['verdict'])}.</strong> {e(c['yesNo'])}</p>
            </section>{layout.store_cta(2, "tarot-card", "Draw a card in Zodya", "Get a daily card, yes or no answers and full tarot spreads read for your question.")}
            <nav class="pager" aria-label="More cards">
                <a href="../{prev_c['slug']}/" rel="prev">Previous: {e(prev_c['name'])}</a>
                <a href="../">All 78 cards</a>
                <a href="../{next_c['slug']}/" rel="next">Next: {e(next_c['name'])}</a>
            </nav>
        </article>"""
    path = f"tarot-card-meanings/{c['slug']}/"
    trail = [("Home", ""), ("Tarot card meanings", "tarot-card-meanings/"), (name, path)]
    desc = f"{name} tarot card meaning upright and reversed, in love and as a yes or no answer: " + c["upright"]
    desc = desc if len(desc) <= 155 else desc[:152].rsplit(" ", 1)[0] + "..."
    return path, layout.page(path=path, depth=2, title=f"{name} Tarot Card Meaning | Zodya", description=desc, body=body,
                             blocks=[layout.breadcrumbs(trail), layout.faq_block(qa)], image=f"Assets/cards/{c['slug']}.webp",
                             current="tarot-card-meanings/")


def cards_hub(deck):
    groups = [("Major Arcana", [c for c in deck if c["arcana"] == "Major"],
               "The 22 trump cards, from The Fool (0) to The World (21). They stand for the big themes and turning points in a reading.")]
    for suit, element in cards.SUITS.items():
        groups.append((f"Suit of {suit}", [c for c in deck if c["suit"] == suit],
                       f"14 cards, Ace to King. The {suit} belong to the element of {element}."))
    sections = []
    for title, members, blurb in groups:
        items = "\n".join(
            f'                    <li><a href="{c["slug"]}/"><img src="../Assets/cards/{c["slug"]}.webp" alt="" width="300" height="493" loading="lazy"><span>{e(c["name"])}</span></a></li>'
            for c in members)
        anchor = title.lower().replace(" ", "-")
        sections.append(f"""            <section class="deck-group" id="{anchor}">
                <h2>{e(title)}</h2>
                <p>{e(blurb)}</p>
                <ul class="deck-grid">
{items}
                </ul>
            </section>""")
    body = f"""        <div class="container article">
            <nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a> / <span>Tarot card meanings</span></nav>
            <h1 class="article-title">Tarot card meanings</h1>
            <p class="lede">All 78 tarot cards with their upright, reversed, love and yes or no meanings, from the card guide in the Zodya app. A tarot deck has 22 Major Arcana cards and 56 Minor Arcana cards in four suits: Wands, Cups, Swords and Pentacles.</p>
{chr(10).join(sections)}{layout.store_cta(1, "tarot-hub", "Learn the cards with Zodya", "Card lessons and quizzes, a daily card and full readings on iPhone and Android.")}
        </div>"""
    path = "tarot-card-meanings/"
    item_list = {"@context": "https://schema.org", "@type": "ItemList", "name": "Tarot card meanings",
                 "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": c["name"], "url": SITE + f"tarot-card-meanings/{c['slug']}/"} for i, c in enumerate(deck)]}
    return path, layout.page(path=path, depth=1, title="Tarot Card Meanings: All 78 Cards | Zodya",
                             description="What every tarot card means: all 78 cards of the Major and Minor Arcana, upright and reversed, in love and as a yes or no answer.",
                             body=body, blocks=[layout.breadcrumbs([("Home", ""), ("Tarot card meanings", path)]), item_list],
                             current="tarot-card-meanings/")


def sign_page(s, deck):
    name, slug = s["name"], zodiac.slug(s)
    card = next(c for c in deck if c["key"] == s["card"])
    rows = []
    order = ["trine", "sextile", "opposite", "neutral", "square"]
    for kind in order:
        others = [o for o in zodiac.SIGNS if o is not s and zodiac.compatibility(s, o) == kind]
        links = ", ".join(f'<a href="../{zodiac.slug(o)}/">{o["name"]}</a>' for o in others)
        rows.append(f"                    <tr><th scope=\"row\">{zodiac.LABELS[kind]}</th><td>{links}</td></tr>")
    facts = [("Dates", s["dates"]), ("Symbol", f"{zodiac.glyph(s)} {s['symbol']}"), ("Element", s["element"]),
             ("Modality", s["modality"]), ("Ruling planet", s["ruler"].capitalize() if s["ruler"].startswith("the") else s["ruler"])]
    dl = "\n".join(f"                    <div><dt>{k}</dt><dd>{e(v)}</dd></div>" for k, v in facts)
    li = lambda xs: "\n".join(f"                    <li>{e(x)}</li>" for x in xs)
    qa = [(f"What are the dates of {name}?", f"{name} runs from {s['dates']}."),
          (f"What is {name}'s element?", f"{name} is a {s['modality'].lower()} {s['element'].lower()} sign ruled by {s['ruler']}."),
          (f"Which signs are most compatible with {name}?", "Traditionally the easiest matches are " + " and ".join(o["name"] for o in zodiac.SIGNS if zodiac.compatibility(s, o) == "trine") + ", the other signs of the same element.")]
    body = f"""        <article class="container article">
            <nav class="crumbs" aria-label="Breadcrumb"><a href="../../">Home</a> / <a href="../">Zodiac signs</a> / <span>{e(name)}</span></nav>
            <p class="sign-glyph" aria-hidden="true">{zodiac.glyph(s)}</p>
            <h1 class="article-title">{e(name)}: traits, dates and compatibility</h1>
            <p class="lede">{e(s['summary'])}</p>
            <dl class="facts">
{dl}
            </dl>
            <section class="meaning">
                <h2>{e(name)} strengths</h2>
                <ul class="plain-list">
{li(s['strengths'])}
                </ul>
                <h2>{e(name)} challenges</h2>
                <ul class="plain-list">
{li(s['challenges'])}
                </ul>
            </section>
            <section class="meaning">
                <h2>{e(name)} in love</h2>
                <p>{e(s['love'])}</p>
                <table class="compat-table">
                    <caption>{e(name)} compatibility by the traditional element rule (<a href="../../zodiac-compatibility/">how it works</a>)</caption>
                    <tbody>
{chr(10).join(rows)}
                    </tbody>
                </table>
            </section>
            <section class="meaning">
                <h2>{e(name)} in tarot</h2>
                <p>In the Golden Dawn tradition that most modern decks follow, {e(name)} is linked to <a href="../../tarot-card-meanings/{card['slug']}/">{e(card['name'])}</a>.</p>
            </section>
            <section class="meaning quick-answers">
                <h2>Quick answers about {e(name)}</h2>
{chr(10).join(f"                <h3>{e(q)}</h3>{chr(10)}                <p>{e(a)}</p>" for q, a in qa)}
            </section>{layout.store_cta(2, "zodiac-sign", f"Your {name} horoscope in Zodya", "A daily horoscope for your sign, plus tarot, palm and coffee cup readings.")}
        </article>"""
    path = f"zodiac-signs/{slug}/"
    trail = [("Home", ""), ("Zodiac signs", "zodiac-signs/"), (name, path)]
    return path, layout.page(path=path, depth=2, title=f"{name} Zodiac Sign: Traits, Dates, Compatibility | Zodya"[:65].rstrip(),
                             description=f"{name} ({s['dates']}) is a {s['element'].lower()} sign ruled by {s['ruler']}. Its traits, strengths, love life and best matches.",
                             body=body, blocks=[layout.breadcrumbs(trail), layout.faq_block(qa)], current="zodiac-signs/")


def signs_hub():
    rows = "\n".join(
        f'                <li><a href="{zodiac.slug(s)}/"><span class="hub-glyph" aria-hidden="true">{zodiac.glyph(s)}</span><span class="hub-name">{s["name"]}</span><span class="hub-meta">{s["dates"]}, {s["element"].lower()}</span></a></li>'
        for s in zodiac.SIGNS)
    body = f"""        <div class="container article">
            <nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a> / <span>Zodiac signs</span></nav>
            <h1 class="article-title">The 12 zodiac signs</h1>
            <p class="lede">Dates, elements, traits and love matches for every sign, from Aries to Pisces. Your sun sign is the sign the Sun was in on the day you were born.</p>
            <ul class="sign-list">
{rows}
            </ul>
            <p>Want to know how two signs get along? See the <a href="../zodiac-compatibility/">zodiac compatibility chart</a>.</p>{layout.store_cta(1, "zodiac-hub", "Daily horoscopes in Zodya", "A daily horoscope for your sign, plus tarot, palm and coffee cup readings.")}
        </div>"""
    path = "zodiac-signs/"
    return path, layout.page(path=path, depth=1, title="The 12 Zodiac Signs: Dates, Elements and Traits | Zodya",
                             description="All 12 zodiac signs with their dates, elements, ruling planets, traits and most compatible signs, from Aries to Pisces.",
                             body=body, blocks=[layout.breadcrumbs([("Home", ""), ("Zodiac signs", path)])], current="zodiac-signs/")


def compatibility_page():
    head = "".join(f'<th scope="col"><a href="../zodiac-signs/{zodiac.slug(s)}/" title="{s["name"]}">{zodiac.glyph(s)}<span class="sr-only"> {s["name"]}</span></a></th>' for s in zodiac.SIGNS)
    rows = []
    for a in zodiac.SIGNS:
        cells = "".join(f'<td class="c-{zodiac.compatibility(a, b)}" title="{a["name"]} and {b["name"]}: {zodiac.LABELS[zodiac.compatibility(a, b)]}">{zodiac.LABELS[zodiac.compatibility(a, b)]}</td>' for b in zodiac.SIGNS)
        rows.append(f'                        <tr><th scope="row"><a href="../zodiac-signs/{zodiac.slug(a)}/">{zodiac.glyph(a)} {a["name"]}</a></th>{cells}</tr>')
    legend = "\n".join(f'                <li><span class="swatch c-{k}"></span><strong>{zodiac.LABELS[k]}</strong>: {t}</li>' for k, t in [
        ("trine", "four signs apart and the same element, such as Aries and Leo."),
        ("sextile", "two signs apart, fire with air or earth with water, such as Aries and Gemini."),
        ("opposite", "across the wheel from each other, such as Aries and Libra: a strong pull and different needs."),
        ("neutral", "one or five signs apart, with elements that don't share much. It can still work."),
        ("square", "three signs apart, with the same pace but clashing elements, such as Aries and Cancer.")])
    qa = [("Which zodiac signs are most compatible?", "By the traditional element rule, signs of the same element match most easily: Aries, Leo and Sagittarius (fire); Taurus, Virgo and Capricorn (earth); Gemini, Libra and Aquarius (air); Cancer, Scorpio and Pisces (water). Fire also gets along with air, and earth with water."),
          ("Which zodiac signs are least compatible?", "Signs three apart on the wheel (a square), such as Aries and Cancer or Taurus and Leo, share a pace but have clashing elements, so they tend to have the most friction.")]
    answers = chr(10).join(f"                <h3>{e(q)}</h3>{chr(10)}                <p>{e(a)}</p>" for q, a in qa)
    body = f"""        <div class="container article article-wide">
            <nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a> / <span>Zodiac compatibility</span></nav>
            <h1 class="article-title">Zodiac compatibility chart</h1>
            <p class="lede">How well do two signs get along? Most astrologers start from the elements: fire and air signs feed each other, earth and water signs steady each other, and signs of the same element understand each other most easily. This chart shows that traditional rule for every pair of sun signs. A full synastry reading also looks at the Moon, Venus and the rest of both birth charts.</p>
            <ul class="legend">
{legend}
            </ul>
            <div class="table-scroll" tabindex="0" role="region" aria-label="Compatibility of every pair of signs">
                <table class="compat-grid">
                    <thead><tr><td></td>{head}</tr></thead>
                    <tbody>
{chr(10).join(rows)}
                    </tbody>
                </table>
            </div>
            <section class="meaning quick-answers">
                <h2>Quick answers</h2>
{answers}
            </section>{layout.store_cta(1, "compatibility", "Check your love match in Zodya", "The Love Meter in Zodya compares two people, and its tarot love spreads look at the relationship itself.")}
        </div>"""
    path = "zodiac-compatibility/"
    return path, layout.page(path=path, depth=1, title="Zodiac Compatibility Chart for All 12 Signs | Zodya",
                             description="A zodiac compatibility chart for every pair of sun signs, with the traditional element rule explained: which signs match best and which clash.",
                             body=body, blocks=[layout.breadcrumbs([("Home", ""), ("Zodiac compatibility", path)]), layout.faq_block(qa)],
                             current="zodiac-signs/")


def faq_page():
    items = "\n".join(f"""            <details class="faq-item"{" open" if i == 0 else ""}>
                <summary><h2>{e(q)}</h2></summary>
                <p>{e(a)}</p>
            </details>""" for i, (q, a) in enumerate(faq.FAQ))
    body = f"""        <div class="container article">
            <nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a> / <span>FAQ</span></nav>
            <h1 class="article-title">Zodya questions and answers</h1>
            <p class="lede">Answers to the questions people ask most about Zodya: what it does, what it costs, how it uses AI and your photos, and how to delete your account.</p>
{items}
            <p>Still have a question? <a href="../contact.html">Contact us</a>.</p>{layout.store_cta(1, "faq")}
        </div>"""
    path = "faq/"
    return path, layout.page(path=path, depth=1, title="Zodya FAQ: Tarot and Astrology App Questions",
                             description="What Zodya is, which readings it has, what it costs, how it uses AI and your photos, and how to delete your account.",
                             body=body, blocks=[layout.breadcrumbs([("Home", ""), ("FAQ", path)]), layout.faq_block(faq.FAQ)], current="faq/")


def app_entry(key, campaign, more=""):
    """One app from tools/comparison.py as a box: name, maker, summary, store links and an optional extra line."""
    a = comparison.APPS[key]
    ours = a.get("ours", False)
    ios = APP_STORE if ours else a["ios"]
    play = config.PLAY_FROM_SITE.format(campaign=campaign) if ours else a["play"]
    rel = "" if ours else ' rel="noopener"'
    return f"""                <article class="app-entry{' app-entry-ours' if ours else ''}" id="{key}">
                    <h3>{e(a['name'])}</h3>
                    <p class="app-maker">By {e(a['maker'])}</p>
                    <p>{e(a['summary'])}</p>
                    <p class="app-links">iPhone and Android, free to download with in-app purchases: <a href="{e(ios)}"{rel}>App Store</a>, <a href="{e(play)}"{rel}>Google Play</a></p>{more}
                </article>"""


def alternative_page(slug):
    """<app>-alternative/: Zodya next to one well-known app, from both store listings (tools/alternatives.py)."""
    p = alternatives.PAGES[slug]
    path, name = f"{slug}/", p["name"]
    rows = "\n".join(f"""                        <tr><th scope="row">{e(label)}</th><td>{e(ours)}</td><td>{e(other)}</td></tr>"""
                     for label, other, ours in p["rows"])
    reasons = lambda items: "\n".join(f"                    <li>{e(i)}</li>" for i in items)
    questions = "\n".join(f"""                <h3>{e(q)}</h3>
                <p>{e(a)}</p>""" for q, a in p["faq"])
    body = f"""        <div class="container article">
            <nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a> / <a href="../best-tarot-apps/">Best tarot apps</a> / <span>{e(name)} alternative</span></nav>
            <h1 class="article-title">{e(p['h1'])}</h1>
            <p class="lede">{e(p['lede'])}</p>
            <section class="guide-section" id="compare">
                <h2>Zodya and {e(name)} side by side</h2>
                <div class="table-scroll" tabindex="0" role="region" aria-label="Zodya and {e(name)} side by side">
                    <table class="versus-table">
                        <thead><tr><td></td><th scope="col">Zodya</th><th scope="col">{e(name)}</th></tr></thead>
                        <tbody>
{rows}
                        </tbody>
                    </table>
                </div>
                <p class="section-lede versus-note">We make Zodya, so this page is not neutral. The facts about {e(name)} come from its own App Store and Google Play listings, checked on {alternatives.CHECKED_TEXT}. Zodya is not affiliated with {e(name)}.</p>
            </section>
            <section class="guide-section" id="choose-zodya">
                <h2>Choose Zodya if</h2>
                <ul class="reasons">
{reasons(p['choose_zodya'])}
                </ul>
            </section>
            <section class="guide-section" id="choose-other">
                <h2>Stay with {e(name)} if</h2>
                <ul class="reasons">
{reasons(p['choose_other'])}
                </ul>
                <p class="app-links">{e(name)}: <a href="{e(comparison.APPS[p['app']]['ios'])}" rel="noopener">App Store</a>, <a href="{e(comparison.APPS[p['app']]['play'])}" rel="noopener">Google Play</a></p>
            </section>{layout.store_cta(1, slug)}
            <section class="guide-section" id="others">
                <h2>Other apps like {e(name)}</h2>
                <p class="section-lede">Descriptions are our summaries of each app's own store listing, checked on {comparison.CHECKED_TEXT}. More in our <a href="../best-tarot-apps/">guide to tarot and astrology apps</a>.</p>
{chr(10).join(app_entry(k, slug) for k in p['others'])}
            </section>
            <section class="quick-answers">
                <h2>Common questions</h2>
{questions}
            </section>
        </div>"""
    return path, layout.page(path=path, depth=1, title=p["title"], description=p["description"], body=body, current=None,
                             blocks=[layout.breadcrumbs([("Home", ""), ("Best tarot apps", "best-tarot-apps/"), (f"{name} alternative", path)]),
                                     layout.faq_block(p["faq"])])


def comparison_page():
    """best-tarot-apps/: apps grouped by what they do best, from their own store listings (tools/comparison.py)."""
    path = "best-tarot-apps/"
    versus = {p["app"]: f"""
                    <p class="app-links"><a href="../{slug}/">See {e(p['name'])} and Zodya side by side</a></p>""" for slug, p in alternatives.PAGES.items()}

    sections = "\n".join(f"""            <section class="guide-section" id="{sid}">
                <h2>{e(heading)}</h2>
                <p class="section-lede">{e(intro)}</p>
{chr(10).join(app_entry(k, "comparison", versus.get(k, "")) for k in keys)}
            </section>""" for sid, heading, intro, keys in comparison.SECTIONS)
    quick = "\n".join(f"""                <h3>{e(q)}</h3>
                <p>{e(a)}</p>""" for q, a in comparison.QUICK)
    body = f"""        <div class="container article">
            <nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a> / <span>Best tarot apps</span></nav>
            <h1 class="article-title">Best tarot and astrology apps: which one fits you</h1>
            <p class="lede">We make Zodya, so this guide is not neutral. It groups well-known tarot and astrology apps by what each one does best, using each app's own App Store and Google Play listing, checked on {comparison.CHECKED_TEXT}. The apps are not ranked.</p>
            <section class="quick-answers">
                <h2>Quick answers</h2>
{quick}
            </section>
{sections}
            <section class="guide-section" id="how-we-chose">
                <h2>How we chose these apps</h2>
                <p>These are the apps that AI assistants and review sites named most often when we asked them for tarot and astrology app recommendations in December 2026, plus Zodya. Each description is our summary of the app's own store listing. Prices and features change, so check the listing before you subscribe.</p>
            </section>{layout.store_cta(1, "comparison")}
        </div>"""
    item_list = {"@context": "https://schema.org", "@type": "ItemList", "name": "Tarot and astrology apps by what they do best",
                 "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": comparison.APPS[k]["name"],
                                      "url": APP_STORE if comparison.APPS[k].get("ours") else comparison.APPS[k]["ios"]}
                                     for i, k in enumerate(k for _, _, _, keys in comparison.SECTIONS for k in keys)]}
    return path, layout.page(path=path, depth=1, title="Best Tarot and Astrology Apps in 2026: Which One Fits You",
                             description="Tarot and astrology apps grouped by what they do best: learning tarot, birth charts, live readers and coffee cup readings. A guide by the makers of Zodya.",
                             body=body, blocks=[layout.breadcrumbs([("Home", ""), ("Best tarot apps", path)]), item_list,
                                                layout.faq_block(comparison.QUICK)], current=None)


def update_lastmod(manifest, contents, today):
    """Keep a page's date while its content is unchanged; changed and new pages get today.

    Dates live in data/lastmod.json rather than coming from git, so rebuilding on a later day
    (or after a squash merge) gives the same sitemap and CI's rebuild-is-clean check holds."""
    out = {}
    for rel, text in contents.items():
        sha = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
        old = manifest.get(rel)
        out[rel] = old if old and old.get("sha") == sha else {"sha": sha, "date": today}
    return out


def file_for(path):
    return "index.html" if path == "" else (path + "index.html" if path.endswith("/") else path)


def sitemap(paths, dates):
    rows = "\n".join(f"  <url><loc>{e(SITE + p)}</loc><lastmod>{dates[file_for(p)]['date']}</lastmod></url>" for p in paths)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}\n</urlset>\n'


def llms(deck):
    major = ", ".join(f"[{c['name']}]({SITE}tarot-card-meanings/{c['slug']}/)" for c in deck if c["arcana"] == "Major")
    versus = "\n".join(f"- [{p['name']} alternative]({SITE}{slug}/): Zodya and {p['name']} side by side, when to choose each one, and other apps like {p['name']}."
                       for slug, p in alternatives.PAGES.items())
    signs = ", ".join(f"[{s['name']}]({SITE}zodiac-signs/{zodiac.slug(s)}/)" for s in zodiac.SIGNS)
    return f"""# Zodya

> {DEFINITION}

Zodya ("{STORE_NAME}" on the App Store) is free to download, with a subscription for some readings and features. It also has a birth chart with your Sun, Moon and rising sign. Readings are written by AI and are for entertainment and self-reflection. This site has the app's guide to the 78 tarot card meanings, profiles of the 12 zodiac signs, a zodiac compatibility chart and an FAQ.

Zodya is published by App Skies Software Limited and lives at zodyatarot.app. It is a different app from the Zodya horoscope app at zodya.co.

## The app
- [App Store (iPhone)]({APP_STORE})
- [Google Play (Android)]({PLAY})
- [Home]({SITE}): what Zodya does
- [FAQ]({SITE}faq/): readings, price, AI, photos, languages, account deletion
- [Contact]({SITE}contact.html)
- [Privacy Policy]({SITE}privacy.html)
- [Terms of Service]({SITE}terms.html)

## Tarot card meanings
- [All 78 tarot card meanings]({SITE}tarot-card-meanings/): upright, reversed, love and yes or no meaning of every card
- Major Arcana: {major}
- Minor Arcana: 56 cards in four suits (Wands, Cups, Swords, Pentacles), each at {SITE}tarot-card-meanings/<card>/ (for example [Ace of Cups]({SITE}tarot-card-meanings/ace-of-cups/))

## Astrology
- [The 12 zodiac signs]({SITE}zodiac-signs/): dates, element, ruling planet, traits and best matches
- Signs: {signs}
- [Zodiac compatibility chart]({SITE}zodiac-compatibility/): every pair of sun signs by the traditional element rule

## Choosing an app
- [Best tarot and astrology apps]({SITE}best-tarot-apps/): well-known apps grouped by what they do best (learning tarot, birth charts, live readers, coffee cup readings), from their own store listings. Written by the makers of Zodya.
{versus}
"""


def home_jsonld():
    """The JSON-LD of the home page: the app, its publisher and the site. No aggregateRating: the page shows the
    App Store rating but not its count, and a rating in structured data must match what the page shows."""
    org = {"@context": "https://schema.org", "@type": "Organization", "@id": SITE + "#organization", "name": config.PUBLISHER,
           "url": SITE, "logo": SITE + "Assets/zodya-tarot-coffee-reading-ai.png", "brand": {"@type": "Brand", "name": "Zodya"},
           "sameAs": [APP_STORE, PLAY]}
    app = {"@context": "https://schema.org", "@type": "MobileApplication", "@id": SITE + "#app", "name": "Zodya",
           "alternateName": STORE_NAME, "description": DEFINITION, "url": SITE,
           "image": SITE + "Assets/zodya-tarot-coffee-reading-ai.png", "applicationCategory": "EntertainmentApplication",
           "operatingSystem": f"iOS {config.IOS_MIN} or later, Android", "downloadUrl": [APP_STORE, PLAY], "sameAs": [APP_STORE, PLAY],
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": {"@id": SITE + "#organization"}}
    site = {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "#website", "name": "Zodya", "url": SITE,
            "publisher": {"@id": SITE + "#organization"}}
    return layout.jsonld(org, app, site)


def write_home_jsonld():
    p = ROOT / "index.html"
    text = p.read_text(encoding="utf-8")
    start, end = "<!-- build:jsonld (tools/build.py writes this block) -->", "<!-- /build:jsonld -->"
    i, j = text.index(start) + len(start), text.index(end)
    p.write_text(text[:i] + home_jsonld() + "\n    " + text[j:], encoding="utf-8")


ANALYTICS_START, ANALYTICS_END = "<!-- build:analytics (tools/build.py writes this block) -->", "<!-- /build:analytics -->"
HAND_WRITTEN = ("index.html", "contact.html", "privacy.html", "terms.html")


def write_analytics_block(p):
    """Put the analytics beacon in a hand-written page, between markers, just before </body>."""
    text = p.read_text(encoding="utf-8")
    block = f"{ANALYTICS_START}\n    {layout.beacon()}\n    {ANALYTICS_END}"
    if ANALYTICS_START in text:
        i, j = text.index(ANALYTICS_START), text.index(ANALYTICS_END) + len(ANALYTICS_END)
        text = text[:i] + block + text[j:]
    else:
        k = text.rindex("</body>")
        text = text[:k] + "    " + block + "\n" + text[k:]
    p.write_text(text, encoding="utf-8")


def main():
    write_home_jsonld()
    for name in HAND_WRITTEN:
        write_analytics_block(ROOT / name)
    deck = load_cards()
    if len(deck) != 78:
        raise SystemExit(f"expected 78 cards, found {len(deck)}")
    pages = [card_page(c, deck) for c in deck] + [cards_hub(deck)]
    pages += [sign_page(s, deck) for s in zodiac.SIGNS] + [signs_hub(), compatibility_page(), faq_page(), comparison_page()]
    pages += [alternative_page(slug) for slug in alternatives.PAGES]
    for path, text in pages:
        write(file_for(path), text)
    order = ["", "faq/", "tarot-card-meanings/", "zodiac-signs/", "zodiac-compatibility/", "best-tarot-apps/", *(f"{slug}/" for slug in alternatives.PAGES), "contact.html", "privacy.html", "terms.html"]
    order += [p for p, _ in pages if p not in order]
    manifest_path = ROOT / "data" / "lastmod.json"
    old = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    contents = {file_for(p): (ROOT / file_for(p)).read_text(encoding="utf-8") for p in order}
    dates = update_lastmod(old, contents, datetime.date.today().isoformat())
    write("data/lastmod.json", json.dumps(dates, indent=1, sort_keys=True) + "\n")
    write("sitemap.xml", sitemap(order, dates))
    write("llms.txt", llms(deck))
    print(f"built {len(pages)} pages, sitemap with {len(order)} URLs")


if __name__ == "__main__":
    main()
