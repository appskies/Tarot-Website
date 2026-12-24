"""Unit tests for the site tools. Run: python3 -m unittest discover -s tools -p 'test_*.py'"""
import json, pathlib, re, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import cards, zodiac, import_app, check_site  # noqa: E402


class StringsParser(unittest.TestCase):
    def test_escapes_and_comments(self):
        text = '/* c */\n"a" = "say \\"hi\\"";\n// line\n"b" = "two\\nlines";\n'
        self.assertEqual(import_app.parse_strings(text), {"a": 'say "hi"', "b": "two\nlines"})


class YesNoVerdicts(unittest.TestCase):
    SWIFT = '''
        YesNoCards(name: K.CardScreen.cardNamePentaclesTwo,
                   yesNoMeaning: K.CardScreen.cardYesNoMeaningPentaclesTwo,
                   yesNoMaybeAgain: "Ask again"),

        YesNoCards(name: K.CardScreen.cardNameHermit,
                   yesNoMeaning: K.CardScreen.cardYesNoMeaningHermit,
                   yesNoMaybeAgain: "Maybe"),
    '''

    def test_verdict_with_a_space_does_not_swallow_the_next_card(self):
        # Regression: a loose regex gave Pentacles Two the Hermit's "Maybe" and lost the Hermit.
        self.assertEqual(import_app.yes_no_verdicts(self.SWIFT), {"PentaclesTwo": "Ask again", "Hermit": "Maybe"})

    def test_duplicate_card_is_refused(self):
        with self.assertRaises(SystemExit):
            import_app.yes_no_verdicts(self.SWIFT + self.SWIFT)


class CardFacts(unittest.TestCase):
    def test_major_arcana_numbers(self):
        self.assertEqual(cards.facts("Fool")["number"], 0)
        self.assertEqual(cards.facts("Tower")["numeral"], "XVI")
        self.assertEqual(cards.facts("World")["number"], 21)
        self.assertEqual(cards.facts("Star")["zodiac"], "Aquarius")
        self.assertIsNone(cards.facts("Sun")["zodiac"])

    def test_minor_arcana(self):
        f = cards.facts("CupsAce")
        self.assertEqual((f["arcana"], f["suit"], f["element"], f["number"]), ("Minor", "Cups", "Water", 1))
        self.assertEqual(cards.facts("SwordsKing")["number"], 14)
        self.assertEqual(cards.facts("WandsPage")["element"], "Fire")

    def test_unknown_key(self):
        with self.assertRaises(ValueError):
            cards.facts("CupsEleven")

    def test_slug(self):
        self.assertEqual(cards.slug("The High Priestess"), "the-high-priestess")
        self.assertEqual(cards.slug("Ace of Cups"), "ace-of-cups")

    def test_deck_order(self):
        deck = [cards.facts(k) | {"key": k} for k in ["CupsAce", "WandsKing", "World", "Fool", "WandsAce"]]
        self.assertEqual([c["key"] for c in sorted(deck, key=cards.sort_key)], ["Fool", "World", "WandsAce", "WandsKing", "CupsAce"])


class ImportedData(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "data" / "tarot-cards.json").read_text(encoding="utf-8"))
        self.cards = self.data["cards"]

    def test_full_deck(self):
        self.assertEqual(len(self.cards), 78)
        self.assertEqual(len({c["slug"] for c in self.cards}), 78)
        self.assertEqual(sum(c["arcana"] == "Major" for c in self.cards), 22)
        self.assertEqual(len(self.data["source"]["commit"]), 40)

    def test_every_card_has_text_image_and_verdict(self):
        for c in self.cards:
            for field in ("upright", "reversed", "love", "yesNo"):
                self.assertGreater(len(c[field]), 40, f"{c['name']} {field}")
            self.assertIn(c["verdict"], {"Yes", "No", "Maybe", "Ask again"})
            self.assertTrue((ROOT / "Assets" / "cards" / f"{c['slug']}.webp").exists(), c["slug"])

    def test_each_major_zodiac_card_links_to_a_sign(self):
        linked = sorted(c["zodiac"] for c in self.cards if c["zodiac"])
        self.assertEqual(linked, sorted(s["name"] for s in zodiac.SIGNS))


class Compatibility(unittest.TestCase):
    def test_symmetric(self):
        for a in zodiac.SIGNS:
            for b in zodiac.SIGNS:
                self.assertEqual(zodiac.compatibility(a, b), zodiac.compatibility(b, a))

    def test_follows_the_element_rule(self):
        for a in zodiac.SIGNS:
            for b in zodiac.SIGNS:
                kind = zodiac.compatibility(a, b)
                if kind in ("same", "trine"):
                    self.assertEqual(a["element"], b["element"])
                if kind == "sextile":
                    self.assertIn(b["element"], zodiac.FRIENDLY[a["element"]])
                    self.assertNotEqual(a["element"], b["element"])
                if kind == "square":
                    self.assertEqual(a["modality"], b["modality"])
                    self.assertNotIn(b["element"], zodiac.FRIENDLY[a["element"]])

    def test_known_pairs(self):
        g = zodiac.by_name
        self.assertEqual(zodiac.compatibility(g("Aries"), g("Leo")), "trine")
        self.assertEqual(zodiac.compatibility(g("Aries"), g("Libra")), "opposite")
        self.assertEqual(zodiac.compatibility(g("Aries"), g("Cancer")), "square")
        self.assertEqual(zodiac.compatibility(g("Pisces"), g("Aries")), "neutral")

    def test_every_sign_has_four_trines_or_sextiles(self):
        for a in zodiac.SIGNS:
            n = sum(zodiac.compatibility(a, b) in ("trine", "sextile") for b in zodiac.SIGNS)
            self.assertEqual(n, 4, a["name"])


class SiteChecks(unittest.TestCase):
    PAGE = """<!DOCTYPE html><html lang="en"><head><title>A page about tarot</title>
<meta name="description" content="A description that is long enough to pass the length check here.">
{canonical}{extra}</head><body><h1 data-i18n="t.h">{static}</h1></body></html>"""

    def site(self, static="Hello", canonical=True, extra=""):
        root = pathlib.Path(tempfile.mkdtemp())
        (root / "locales").mkdir()
        (root / "locales" / "en.json").write_text(json.dumps({"t": {"h": "Hello"}}))
        can = '<link rel="canonical" href="https://zodyatarot.app/">' if canonical else ""
        (root / "index.html").write_text(self.PAGE.format(canonical=can, extra=extra, static=static))
        (root / "sitemap.xml").write_text("<urlset><url><loc>https://zodyatarot.app/</loc></url></urlset>")
        (root / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: https://zodyatarot.app/sitemap.xml\n")
        (root / "llms.txt").write_text("# Zodya\n- [Home](https://zodyatarot.app/)\n")
        return root

    def test_clean_site_passes(self):
        self.assertEqual(check_site.check(self.site())[0], [])

    def test_static_text_must_match_en_json(self):
        problems = check_site.check(self.site(static="Stale copy"))[0]
        self.assertTrue(any("static text of t.h" in p for p in problems), problems)

    def test_missing_canonical(self):
        self.assertTrue(any("canonical" in p for p in check_site.check(self.site(canonical=False))[0]))

    def test_lang_query_alternate_is_refused(self):
        alt = '<link rel="alternate" hreflang="ar" href="https://zodyatarot.app/?lang=ar">'
        self.assertTrue(any("?lang=" in p for p in check_site.check(self.site(extra=alt))[0]))

    def test_aggregate_rating_is_refused(self):
        block = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"MobileApplication","aggregateRating":{"ratingValue":4.4}}</script>'
        self.assertTrue(any("aggregateRating" in p for p in check_site.check(self.site(extra=block))[0]))

    def test_invisible_faq_question_is_refused(self):
        block = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":"Is this shown?","acceptedAnswer":{"@type":"Answer","text":"No"}}]}</script>'
        self.assertTrue(any("not visible" in p for p in check_site.check(self.site(extra=block))[0]))

    def test_disallow_all_is_refused(self):
        root = self.site()
        (root / "robots.txt").write_text("User-agent: GPTBot\nDisallow: /\n\nSitemap: https://zodyatarot.app/sitemap.xml\n")
        self.assertTrue(any("disallows" in p for p in check_site.check(root)[0]))

    def test_llms_txt_dead_link(self):
        root = self.site()
        (root / "llms.txt").write_text("- [Gone](https://zodyatarot.app/nope/)\n")
        self.assertTrue(any("llms.txt links" in p for p in check_site.check(root)[0]))


class BuildRecords(unittest.TestCase):
    def strings(self, key="Fool", name="The Fool"):
        return {f"cardName{key}": name, f"cardMeaning{key}": " up ", f"cardReversedMeaning{key}": "rev",
                f"cardLoveMeaning{key}": "love", f"cardYesNoMeaning{key}": "yn"}

    def test_record_fields(self):
        r = import_app.build_records(["Tower", "Fool"], self.strings("Tower", "The Tower") | self.strings(), {"Fool": "Yes", "Tower": "No"})
        self.assertEqual([x["image"] for x in r], [1, 2])  # the app's image for card i is i + 1
        fool = r[1]
        self.assertEqual((fool["name"], fool["slug"], fool["upright"], fool["reversed"], fool["love"], fool["yesNo"], fool["verdict"]),
                         ("The Fool", "the-fool", "up", "rev", "love", "yn", "Yes"))
        self.assertEqual((fool["arcana"], fool["number"], fool["key"]), ("Major", 0, "Fool"))

    def test_missing_or_blank_string_stops_the_import(self):
        s = self.strings()
        s["cardLoveMeaningFool"] = "   "
        with self.assertRaises(SystemExit):
            import_app.build_records(["Fool"], s, {"Fool": "Yes"})
        with self.assertRaises(SystemExit):
            import_app.build_records(["Fool"], self.strings(), {})

    def test_card_order(self):
        swift = "CardInfo(name: K.CardScreen.cardNameFool,\n x\nCardInfo(name:   K.CardScreen.cardNameCupsAce,"
        self.assertEqual(import_app.card_order(swift), ["Fool", "CupsAce"])


class FullFacts(unittest.TestCase):
    def test_major_dict(self):
        self.assertEqual(cards.facts("Emperor"), {"arcana": "Major", "number": 4, "numeral": "IV", "suit": None, "rank": None,
                                                  "element": None, "zodiac": "Aries"})

    def test_minor_dict(self):
        self.assertEqual(cards.facts("PentaclesQueen"), {"arcana": "Minor", "number": 13, "numeral": None, "suit": "Pentacles",
                                                         "rank": "Queen", "element": "Earth", "zodiac": None})

    def test_sort_key_values(self):
        self.assertEqual(cards.sort_key(cards.facts("Sun")), (0, 0, 19))
        self.assertEqual(cards.sort_key(cards.facts("SwordsTwo")), (1, 2, 2))

    def test_slug_trims(self):
        self.assertEqual(cards.slug("  Wheel of Fortune! "), "wheel-of-fortune")


class ZodiacHelpers(unittest.TestCase):
    def test_slug_and_glyph(self):
        s = zodiac.by_name("Sagittarius")
        self.assertEqual(zodiac.slug(s), "sagittarius")
        self.assertEqual(zodiac.glyph(s), "♐\ufe0e")

    def test_every_distance(self):
        g = zodiac.by_name
        self.assertEqual([zodiac.compatibility(g("Aries"), s) for s in zodiac.SIGNS],
                         ["same", "neutral", "sextile", "square", "trine", "neutral", "opposite", "neutral", "trine", "square", "sextile", "neutral"])


class MoreSiteChecks(SiteChecks):
    def problems(self, root):
        return check_site.check(root)[0]

    def test_counts_pages(self):
        self.assertEqual(check_site.check(self.site())[1], 1)

    def test_title_description_and_h1(self):
        root = self.site()
        t = (root / "index.html").read_text()
        (root / "index.html").write_text(t.replace("A page about tarot", "x" * 66).replace("A description that is long enough to pass the length check here.", "short").replace("</h1>", "</h1><h1>two</h1>"))
        p = self.problems(root)
        self.assertTrue(any("title" in x for x in p), p)
        self.assertTrue(any("meta description is 5" in x for x in p), p)
        self.assertTrue(any("2 <h1>" in x for x in p), p)

    def test_title_and_description_limits_are_inclusive(self):
        root = self.site()
        t = (root / "index.html").read_text()
        (root / "index.html").write_text(t.replace("A page about tarot", "x" * 65).replace("A description that is long enough to pass the length check here.", "d" * 50))
        self.assertEqual(self.problems(root), [])
        (root / "index.html").write_text(t.replace("A description that is long enough to pass the length check here.", "d" * 165))
        self.assertEqual(self.problems(root), [])
        (root / "index.html").write_text(t.replace("A description that is long enough to pass the length check here.", "d" * 166))
        self.assertTrue(self.problems(root))

    def test_broken_and_good_local_links(self):
        root = self.site(extra='<link rel="stylesheet" href="css/missing.css"><a href="faq/">x</a><a href="https://x.y/">y</a><a href="#top">z</a><a href="mailto:a@b.c">m</a>')
        (root / "faq").mkdir()
        (root / "faq" / "index.html").write_text("")
        p = self.problems(root)
        self.assertTrue(any("broken link css/missing.css" in x for x in p), p)
        broken = [x for x in p if "broken link" in x]
        self.assertEqual(broken, ["index.html: broken link css/missing.css"], p)

    def test_relative_og_image(self):
        p = self.problems(self.site(extra='<meta property="og:image" content="Assets/a.png">'))
        self.assertTrue(any("og:image" in x for x in p), p)
        self.assertEqual(self.problems(self.site(extra='<meta property="og:image" content="https://zodyatarot.app/a.png">')), [])

    def test_bad_json_ld(self):
        p = self.problems(self.site(extra='<script type="application/ld+json">{not json}</script><script type="application/ld+json">{"@type":"Thing"}</script>'))
        self.assertTrue(any("invalid JSON-LD" in x for x in p), p)
        self.assertTrue(any("without @context" in x for x in p), p)

    def test_visible_faq_question_passes(self):
        block = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":"Hello","acceptedAnswer":{"@type":"Answer","text":"x"}}]}</script>'
        self.assertEqual(self.problems(self.site(extra=block)), [])

    def test_missing_en_key(self):
        root = self.site()
        (root / "locales" / "en.json").write_text("{}")
        self.assertTrue(any("missing from locales/en.json" in x for x in self.problems(root)))

    def test_en_html_in_value_is_compared_as_text(self):
        root = self.site(static="Hello world")
        (root / "locales" / "en.json").write_text(json.dumps({"t": {"h": "Hello <span class=\"x\">world</span>"}}))
        self.assertEqual(self.problems(root), [])

    def test_sitemap_differences(self):
        root = self.site()
        (root / "sitemap.xml").write_text("<urlset><url><loc>https://zodyatarot.app/old/</loc></url></urlset>")
        p = self.problems(root)
        self.assertTrue(any("misses https://zodyatarot.app/" in x for x in p), p)
        self.assertTrue(any("lists https://zodyatarot.app/old/" in x for x in p), p)

    def test_missing_files(self):
        root = self.site()
        for f in ("sitemap.xml", "robots.txt", "llms.txt"):
            (root / f).unlink()
        p = self.problems(root)
        for f in ("sitemap.xml is missing", "robots.txt is missing", "llms.txt is missing"):
            self.assertIn(f, p)

    def test_robots_without_sitemap(self):
        root = self.site()
        (root / "robots.txt").write_text("User-agent: *\nAllow: /\n")
        self.assertIn("robots.txt doesn't name the sitemap", self.problems(root))

    def test_noindex_and_tools_pages_are_skipped(self):
        root = self.site()
        (root / "tools").mkdir()
        (root / "tools" / "x.html").write_text("<html></html>")
        (root / "draft.html").write_text('<meta name="robots" content="noindex">')
        self.assertEqual(check_site.page_files(root), ["index.html"])

    def test_url_for(self):
        self.assertEqual(check_site.url_for("index.html"), "https://zodyatarot.app/")
        self.assertEqual(check_site.url_for("faq/index.html"), "https://zodyatarot.app/faq/")
        self.assertEqual(check_site.url_for("privacy.html"), "https://zodyatarot.app/privacy.html")

    def test_llms_txt_good_links(self):
        root = self.site()
        (root / "privacy.html").write_text("")
        (root / "llms.txt").write_text("- [Home](https://zodyatarot.app/) [P](https://zodyatarot.app/privacy.html)\n")
        self.assertFalse(any("llms.txt" in x for x in self.problems(root)))

    def test_broken_image_src(self):
        p = self.problems(self.site(extra='<img src="Assets/gone.webp" alt="">'))
        self.assertIn("index.html: broken link Assets/gone.webp", p)

    def test_plain_script_is_not_json_ld(self):
        self.assertEqual(self.problems(self.site(extra='<script>var x = 1;</script>')), [])

    def test_other_link_tags_do_not_replace_the_canonical(self):
        root = self.site(extra='<link rel="stylesheet" href="https://fonts.example/css"><link rel="alternate" hreflang="en" href="https://zodyatarot.app/">')
        self.assertEqual(self.problems(root), [])


class Lastmod(unittest.TestCase):
    def test_unchanged_page_keeps_its_date(self):
        import build
        old = build.update_lastmod({}, {"a.html": "x", "b/index.html": "y"}, "2026-12-01")
        new = build.update_lastmod(old, {"a.html": "x", "b/index.html": "y2", "c.html": "z"}, "2026-12-22")
        self.assertEqual(new["a.html"]["date"], "2026-12-01")
        self.assertEqual(new["b/index.html"]["date"], "2026-12-22")
        self.assertEqual(new["c.html"]["date"], "2026-12-22")
        self.assertNotEqual(new["b/index.html"]["sha"], old["b/index.html"]["sha"])

    def test_removed_pages_leave_the_manifest(self):
        import build
        old = build.update_lastmod({}, {"a.html": "x", "gone.html": "y"}, "2026-12-01")
        self.assertEqual(set(build.update_lastmod(old, {"a.html": "x"}, "2026-12-22")), {"a.html"})

    def test_sitemap_uses_manifest_dates(self):
        import build
        xml = build.sitemap(["", "faq/"], {"index.html": {"sha": "1", "date": "2026-12-01"}, "faq/index.html": {"sha": "2", "date": "2026-12-05"}})
        self.assertIn("<loc>https://zodyatarot.app/</loc><lastmod>2026-12-01</lastmod>", xml)
        self.assertIn("<loc>https://zodyatarot.app/faq/</loc><lastmod>2026-12-05</lastmod>", xml)


class CheckGaps(SiteChecks):
    def problems(self, root):
        return check_site.check(root)[0]

    def test_root_absolute_links(self):
        root = self.site(extra='<a href="/">h</a><a href="/faq/">f</a><a href="/missing/">m</a>')
        (root / "faq").mkdir()
        (root / "faq" / "index.html").write_text("")
        broken = [x for x in self.problems(root) if "broken link" in x]
        self.assertEqual(broken, ["index.html: broken link /missing/"])

    def test_a_skipped_link_does_not_stop_the_scan(self):
        p = self.problems(self.site(extra='<a href="#x">a</a><a href="mailto:a@b.c">m</a><a href="//cdn.example/x.js">c</a><a href="gone.html">b</a>'))
        self.assertIn("index.html: broken link gone.html", p)

    def test_multi_word_faq_question_split_across_tags_is_visible(self):
        block = ('<p>How <b>are</b>\n you</p><script type="application/ld+json">{"@context":"https://schema.org","@type":"FAQPage",'
                 '"mainEntity":[{"@type":"Question","name":"How are  you","acceptedAnswer":{"@type":"Answer","text":"x"}}]}</script>')
        self.assertEqual(self.problems(self.site(extra=block)), [])

    def test_llms_link_to_a_folder_without_index(self):
        root = self.site()
        (root / "faq").mkdir()
        (root / "llms.txt").write_text("- [FAQ](https://zodyatarot.app/faq/)\n")
        self.assertTrue(any("llms.txt" in x and "faq/" in x for x in self.problems(root)), self.problems(root))


class Comparison(unittest.TestCase):
    def test_every_app_is_sourced_from_its_store_listings(self):
        import comparison
        self.assertRegex(comparison.CHECKED, r"^\d{4}-\d{2}-\d{2}$")
        for key, a in comparison.APPS.items():
            self.assertRegex(a["ios"], r"^https://apps\.apple\.com/us/app/[\w-]+/id\d+$", key)
            self.assertRegex(a["play"], r"^https://play\.google\.com/store/apps/details\?id=[\w.]+$", key)
            self.assertTrue(a["name"] and a["maker"] and a["summary"], key)
            self.assertFalse({"rating", "ratings", "stars", "score"} & set(a), key)

    def test_each_app_is_in_exactly_one_section(self):
        import comparison
        placed = [k for _, _, _, keys in comparison.SECTIONS for k in keys]
        self.assertEqual(sorted(placed), sorted(comparison.APPS))

    def test_only_zodya_is_ours_and_it_says_so(self):
        import comparison
        self.assertEqual([k for k, a in comparison.APPS.items() if a.get("ours")], ["zodya"])
        self.assertTrue(comparison.APPS["zodya"]["summary"].startswith("Our app."))

    def test_page_discloses_and_lists_every_app(self):
        import build, comparison
        path, html = build.comparison_page()
        self.assertEqual(path, "best-tarot-apps/")
        self.assertIn("We make Zodya", html)
        self.assertIn(comparison.CHECKED_TEXT, html)
        for a in comparison.APPS.values():
            self.assertIn(a["ios"], html)
        self.assertNotIn("aggregateRating", html)
        self.assertNotIn("\u2014", html)

    def test_page_has_an_item_list_of_all_apps(self):
        import build, comparison, json, re
        _, html = build.comparison_page()
        blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html)]
        lists = [b for b in blocks if b.get("@type") == "ItemList"]
        self.assertEqual(len(lists), 1)
        self.assertEqual(len(lists[0]["itemListElement"]), len(comparison.APPS))


if __name__ == "__main__":
    unittest.main()


class HomePrivacyClaim(unittest.TestCase):
    """The home page must not promise more than privacy.html does (Workr 14EB99BE).

    privacy.html lists the services that receive data (AI, attribution, analytics),
    so "we never share ... with third parties" is false. "Never sell" is what it promises."""

    def texts(self):
        en = json.loads((ROOT / "locales" / "en.json").read_text(encoding="utf-8"))
        ar = json.loads((ROOT / "locales" / "ar.json").read_text(encoding="utf-8"))
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        return en["whyZodya"]["private"]["description"], ar["whyZodya"]["private"]["description"], html

    def test_no_never_share_claim(self):
        en, ar, html = self.texts()
        for text in (en, html):
            self.assertNotIn("never share your personal information", text)
            self.assertNotIn("completely confidential", text)
        self.assertNotIn("لا نشارك معلوماتك الشخصية مع أطراف ثالثة", ar)

    def test_claims_match_the_policy(self):
        en, ar, html = self.texts()
        policy = (ROOT / "privacy.html").read_text(encoding="utf-8")
        self.assertIn("never sell", en)
        self.assertIn("Privacy Policy", en)
        self.assertIn("do not sell", policy.lower())
        self.assertIn("encrypted", policy)
        self.assertIn(en, html)
        self.assertIn("لا نبيع", ar)


class RtlMobileMenu(unittest.TestCase):
    """Arabic mobile menu must stack vertically (Workr 🐞 RTL menu).

    The desktop rule [dir="rtl"] .navbar-menu { flex-direction: row-reverse } is more
    specific than the mobile .navbar-menu { flex-direction: column }, so without an RTL
    override inside the mobile media query the open menu became one row wider than the
    panel and the closed menu showed the Google Play badge at the left edge."""

    def test_rtl_mobile_menu_is_a_column(self):
        css = (ROOT / "css" / "style.css").read_text(encoding="utf-8")
        found = False
        for block in re.split(r"@media", css)[1:]:
            if "max-width: 768px" not in block.split("{", 1)[0]:
                continue
            for m in re.finditer(r'\[dir="rtl"\] \.navbar-menu\s*\{([^}]*)\}', block):
                if "left: -100%" in m.group(1):
                    found = True
                    self.assertIn("flex-direction: column", m.group(1))
        self.assertTrue(found, "RTL mobile .navbar-menu rule not found")


class LlmsDisambiguation(unittest.TestCase):
    """AI engines mix us up with another app called Zodya (zodya.co, Play co.zodya);
    see the GEO baseline of 2026-12-22. llms.txt names our publisher and says they differ."""

    def test_llms_txt_separates_us_from_zodya_co(self):
        text = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("App Skies Software Limited", text)
        self.assertIn("different app from the Zodya horoscope app at zodya.co", text)


class SearchConsoleVerification(unittest.TestCase):
    """Google Search Console verifies zodyatarot.app with a meta tag on the home page.
    Removing it un-verifies the property (sitemaps and indexing reports stop)."""

    def test_home_has_google_site_verification(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertRegex(html, r'<meta name="google-site-verification" content="[A-Za-z0-9_-]{20,}">')

    def test_home_has_bing_site_verification(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertRegex(html, r'<meta name="msvalidate.01" content="[A-Za-z0-9_-]{16,}">')


class FooterCopyright(unittest.TestCase):
    """Hand-written pages and both locales carry the same owner and year as the generated pages."""

    HAND = ("index.html", "contact.html", "privacy.html", "terms.html")

    def generated_year_and_owner(self):
        text = (ROOT / "faq" / "index.html").read_text(encoding="utf-8")
        m = re.search(r'class="footer-copyright">&copy; (\d{4}) (App Skies Software Limited)', text)
        self.assertIsNotNone(m)
        return m.group(1), m.group(2)

    def test_hand_written_pages_match_generated_footer(self):
        year, owner = self.generated_year_and_owner()
        for name in self.HAND:
            html = (ROOT / name).read_text(encoding="utf-8")
            line = re.search(r'class="footer-copyright">(.*?)</p>', html).group(1)
            self.assertIn(f"{year} {owner}", line, name)
            self.assertNotIn("2024", line, name)

    def test_locales_match_generated_footer(self):
        year, owner = self.generated_year_and_owner()
        for lang in ("en", "ar"):
            text = json.loads((ROOT / "locales" / f"{lang}.json").read_text(encoding="utf-8"))["footer"]["copyright"]
            self.assertTrue(text.startswith(f"{year} {owner}"), (lang, text))
class WebAnalytics(unittest.TestCase):
    """Cloudflare Web Analytics (cookieless) on every page, from one token in config.py,
    and the privacy policy says so. Lets us see chatgpt.com / perplexity.ai referrals."""

    BEACON = "https://static.cloudflareinsights.com/beacon.min.js"

    def pages(self):
        rel = lambda p: p.relative_to(ROOT).parts
        return [p for p in ROOT.rglob("*.html") if ".worktrees" not in rel(p) and "tools" not in rel(p)
                and not p.name.startswith("google")]

    def test_token_is_configured(self):
        import config
        self.assertRegex(config.CF_BEACON_TOKEN, r"^[0-9a-f]{32}$")

    def test_every_page_has_exactly_one_beacon_with_the_config_token(self):
        import config
        pages = self.pages()
        self.assertGreater(len(pages), 90)
        for p in pages:
            html = p.read_text(encoding="utf-8")
            self.assertEqual(html.count(self.BEACON), 1, p)
            self.assertIn('"token": "%s"' % config.CF_BEACON_TOKEN, html, p)

    def test_privacy_policy_names_the_website_analytics(self):
        html = (ROOT / "privacy.html").read_text(encoding="utf-8")
        self.assertIn("Cloudflare Web Analytics", html)
        self.assertIn("does not set cookies", html)

    def test_hand_written_block_is_idempotent(self):
        import build
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "x.html"
            f.write_text("<html><body>\n<p>x</p>\n</body></html>\n", encoding="utf-8")
            build.write_analytics_block(f)
            once = f.read_text(encoding="utf-8")
            build.write_analytics_block(f)
            self.assertEqual(once, f.read_text(encoding="utf-8"))
            self.assertEqual(once.count(self.BEACON), 1)


class NoInventedTestimonials(unittest.TestCase):
    """The home page must not show quotes from named people we cannot point to (FTC 16 CFR 465, UK DMCC Act).
    Social proof comes from the real store rating block instead."""

    def test_home_has_no_testimonial_cards(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("testimonial-card", html)
        for name in ("Sarah M.", "Elif K.", "James L.", "Maria G.", "David R."):
            self.assertNotIn(name, html)

    def test_locales_have_no_testimonials(self):
        for lang in ("en", "ar"):
            data = json.loads((ROOT / "locales" / f"{lang}.json").read_text(encoding="utf-8"))
            self.assertNotIn("testimonials", data, lang)

    def test_real_rating_block_stays_and_matches_hero(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        block = re.search(r'class="rating-score">(\d\.\d)', html)
        self.assertIsNotNone(block)
        hero = re.search(r'class="stat-value">(\d\.\d)<', html)
        self.assertIsNotNone(hero)
        self.assertEqual(hero.group(1), block.group(1))

    def test_rating_block_names_only_the_app_store(self):
        """4.4 is the App Store average (1,355 ratings over all storefronts, 2026-12-22). Google Play has its own."""
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        shown = re.search(r'data-i18n="rating.basedOn">([^<]+)<', html).group(1)
        self.assertEqual(shown, "1,300+ App Store ratings worldwide")
        for lang in ("en", "ar"):
            text = json.loads((ROOT / "locales" / f"{lang}.json").read_text(encoding="utf-8"))["rating"]["basedOn"]
            self.assertIn("1,300", text, lang)
            self.assertNotIn("Google Play", text, lang)

    def test_stars_are_filled_to_the_score(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        score = float(re.search(r'class="rating-score">(\d\.\d)', html).group(1))
        full = re.search(r'class="stars-full">(⭐+)<', html)
        self.assertIsNotNone(full)
        part = re.search(r'class="star-fill" style="width: (\d+)%"', html)
        self.assertIsNotNone(part)
        self.assertAlmostEqual(len(full.group(1)) + int(part.group(1)) / 100, score)

    def test_no_most_trusted_claim(self):
        """A superlative needs proof; the page states the country count instead."""
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn(">Trusted in 100+ countries<", html)
        self.assertNotIn("most trusted", html.lower())
        ar = json.loads((ROOT / "locales" / "ar.json").read_text(encoding="utf-8"))
        self.assertIn("100", ar["whyZodya"]["sectionSubtitle"])
        self.assertNotIn("الأكثر موثوقية", ar["whyZodya"]["sectionSubtitle"])

    def test_slider_code_is_gone(self):
        js = (ROOT / "js" / "main.js").read_text(encoding="utf-8")
        css = (ROOT / "css" / "style.css").read_text(encoding="utf-8")
        self.assertNotIn("initTestimonialSlider", js)
        self.assertNotIn(".testimonial", css)
        self.assertNotIn(".slider-", css)


class AlternativePages(unittest.TestCase):
    """labyrinthos-alternative/ and co-star-alternative/: sourced, disclosed, and useful to a reader who came for the other app."""

    def pages(self):
        import alternatives, build
        return {slug: build.alternative_page(slug) for slug in alternatives.PAGES}

    def test_both_pages_exist_with_their_own_path(self):
        self.assertEqual({p for p, _ in self.pages().values()}, {"labyrinthos-alternative/", "co-star-alternative/"})

    def test_page_discloses_us_the_check_date_and_no_affiliation(self):
        import alternatives, comparison
        for slug, (_, html) in self.pages().items():
            self.assertIn("We make Zodya", html, slug)
            self.assertIn(alternatives.CHECKED_TEXT, html, slug)
            self.assertIn("not affiliated with", html, slug)
            self.assertIn(comparison.APPS[alternatives.PAGES[slug]["app"]]["ios"], html, slug)
            self.assertNotIn("aggregateRating", html, slug)
            self.assertNotIn("\u2014", html, slug)

    def test_page_says_when_the_other_app_is_the_better_choice(self):
        import alternatives
        for slug, p in alternatives.PAGES.items():
            self.assertGreaterEqual(len(p["choose_other"]), 2, slug)
            self.assertGreaterEqual(len(p["choose_zodya"]), 2, slug)

    def test_every_table_row_has_both_answers(self):
        import alternatives
        for slug, p in alternatives.PAGES.items():
            for row in p["rows"]:
                self.assertEqual(len(row), 3, slug)
                self.assertTrue(all(cell.strip() for cell in row), slug)

    def test_other_options_are_known_apps_and_never_the_two_compared(self):
        import alternatives, comparison
        for slug, p in alternatives.PAGES.items():
            self.assertTrue(p["others"], slug)
            for key in p["others"]:
                self.assertIn(key, comparison.APPS, slug)
                self.assertNotIn(key, ("zodya", p["app"]), slug)

    def test_faq_json_ld_matches_the_page(self):
        import alternatives, json, re
        for slug, (_, html) in self.pages().items():
            blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html)]
            faqs = [b for b in blocks if b.get("@type") == "FAQPage"]
            self.assertEqual(len(faqs), 1, slug)
            self.assertEqual([q["name"] for q in faqs[0]["mainEntity"]], [q for q, _ in alternatives.PAGES[slug]["faq"]], slug)

    def test_guide_and_llms_txt_link_to_both_pages(self):
        import build
        _, guide = build.comparison_page()
        llms = build.llms(build.load_cards())
        for path, _ in self.pages().values():
            self.assertIn(f'href="../{path}"', guide)
            self.assertIn(f"https://zodyatarot.app/{path}", llms)


class BirthChartFact(unittest.TestCase):
    """The app has a birth chart on both platforms (natalChartEnabled and natalChartEnabledAndroid, on since 2026-10);
    the site must say so, and must not promise more than Sun, Moon and rising sign."""

    def test_faq_answers_the_birth_chart_question(self):
        import faq
        answers = [a for q, a in faq.FAQ if "birth chart" in q.lower()]
        self.assertEqual(len(answers), 1)
        for word in ("Sun", "Moon", "rising"):
            self.assertIn(word, answers[0])

    def test_guide_and_llms_txt_mention_it(self):
        import build, comparison
        self.assertIn("birth chart", comparison.APPS["zodya"]["summary"])
        self.assertIn("birth chart with your Sun, Moon and rising sign", build.llms(build.load_cards()))
