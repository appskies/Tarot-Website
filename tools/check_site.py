#!/usr/bin/env python3
"""Checks every page of zodyatarot.app before it ships. Exit 1 on any problem.

    python3 tools/check_site.py [--root DIR]

- one <h1>, a <title> of at most 65 characters and a meta description of 50 to 165 characters on every page
- a canonical URL equal to the page's own address; no hreflang alternate that points at a ?lang= URL (those served
  English static HTML under an Arabic label)
- an absolute og:image
- every local href and src points at a file that exists
- every JSON-LD block is valid JSON with an @context; every FAQPage question is visible on the page; no aggregateRating
- the static English text of every data-i18n element equals its value in locales/en.json (crawlers and AI assistants
  don't run js/i18n.js, so the static HTML is all they read)
- sitemap.xml lists exactly the indexable pages; robots.txt allows everything and names the sitemap
- llms.txt exists and every link to this site in it points at a page that exists
"""
import argparse, html.parser, json, pathlib, re, sys, urllib.parse

SITE = "https://zodyatarot.app/"


class Page(html.parser.HTMLParser):
    """Collects what the checks need from one HTML file."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1, self.title, self.meta, self.og, self.canonical = 0, "", {}, {}, None
        self.links, self.alternates, self.jsonld, self.text = [], [], [], []
        self.i18n = []          # (key, static text)
        self._in, self._buf, self._stack = None, [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self._in, self._buf = "title", []
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._in, self._buf = "jsonld", []
        elif tag == "meta" and "name" in a:
            self.meta[a["name"]] = a.get("content", "")
        elif tag == "meta" and "property" in a:
            self.og[a["property"]] = a.get("content", "")
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href")
        elif tag == "link" and a.get("rel") == "alternate" and "hreflang" in a:
            self.alternates.append(a.get("href", ""))
        for key in ("href", "src"):
            if a.get(key) and not (tag == "link" and a.get("rel") in ("canonical", "alternate")):
                self.links.append(a[key])
        if tag in ("br", "img", "input", "meta", "link", "hr", "source"):
            return
        self._stack.append([tag, a.get("data-i18n"), []])

    def handle_endtag(self, tag):
        if self._in == "title" and tag == "title":
            self.title, self._in = "".join(self._buf).strip(), None
        elif self._in == "jsonld" and tag == "script":
            self.jsonld.append("".join(self._buf))
            self._in = None
        while self._stack:
            t, key, buf = self._stack.pop()
            txt = "".join(buf)
            if self._stack:
                self._stack[-1][2].append(txt)
            if key:
                self.i18n.append((key, " ".join(txt.split())))
            if t == tag:
                break

    def handle_data(self, data):
        if self._in:
            self._buf.append(data)
            return
        self.text.append(data)
        if self._stack:
            self._stack[-1][2].append(data)


def parse(path):
    p = Page()
    p.feed(path.read_text(encoding="utf-8"))
    return p


def page_files(root):
    """Indexable pages: every .html outside tools/ and .git/, except anything marked noindex."""
    out = []
    for p in sorted(root.rglob("*.html")):
        rel = p.relative_to(root).as_posix()
        if rel.startswith((".git/", "tools/", ".worktrees/", ".playwright-mcp/")) or "/." in "/" + rel:
            continue
        if 'name="robots" content="noindex' in p.read_text(encoding="utf-8"):
            continue
        out.append(rel)
    return out


def url_for(rel):
    if rel == "index.html":
        return SITE
    if rel.endswith("/index.html"):
        return SITE + rel[: -len("index.html")]
    return SITE + rel


def en_value(en, key):
    cur = en
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def i18n_problems(page, en):
    """Static text that differs from locales/en.json. Lists and objects are rendered by i18n.js itself; skip them."""
    out = []
    for key, static in page.i18n:
        value = en_value(en, key)
        if value is None:
            out.append(f"data-i18n key {key} is missing from locales/en.json")
        elif isinstance(value, str):
            plain = " ".join(re.sub(r"<[^>]+>", "", value).split())
            plain = html.parser.unescape(plain) if hasattr(html.parser, "unescape") else __import__("html").unescape(plain)
            if plain != static:
                out.append(f"static text of {key} differs from en.json: {static[:60]!r} vs {plain[:60]!r}")
    return out


def check(root):
    problems = []
    files = page_files(root)
    en_path = root / "locales" / "en.json"
    en = json.loads(en_path.read_text(encoding="utf-8")) if en_path.exists() else {}
    for rel in files:
        path = root / rel
        p = parse(path)
        say = lambda msg: problems.append(f"{rel}: {msg}")
        if p.h1 != 1:
            say(f"{p.h1} <h1> elements")
        if not p.title or len(p.title) > 65:
            say(f"title missing or longer than 65 characters ({len(p.title)})")
        d = p.meta.get("description", "")
        if not 50 <= len(d) <= 165:
            say(f"meta description is {len(d)} characters (50-165)")
        if p.canonical != url_for(rel):
            say(f"canonical {p.canonical!r} is not {url_for(rel)!r}")
        for alt in p.alternates:
            if "?lang=" in alt:
                say(f"hreflang alternate points at a ?lang= URL: {alt}")
        img = p.og.get("og:image")
        if img and not img.startswith("https://"):
            say(f"og:image is not absolute: {img}")
        for link in p.links:
            u = urllib.parse.urlparse(link)
            if u.scheme or link.startswith(("#", "mailto:", "//")):
                continue
            target = (path.parent / urllib.parse.unquote(u.path)).resolve() if not u.path.startswith("/") else (root / u.path.lstrip("/")).resolve()
            if u.path in ("", "/") and link.startswith("/"):
                target = root / "index.html"
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                say(f"broken link {link}")
        visible = " ".join(" ".join(p.text).split())
        for block in p.jsonld:
            try:
                data = json.loads(block)
            except json.JSONDecodeError as err:
                say(f"invalid JSON-LD: {err}")
                continue
            if "@context" not in data:
                say("JSON-LD without @context")
            if "aggregateRating" in json.dumps(data):
                say("JSON-LD has aggregateRating; the page doesn't show a rating count")
            if data.get("@type") == "FAQPage":
                for q in data["mainEntity"]:
                    if " ".join(q["name"].split()) not in visible:
                        say(f"FAQPage question not visible on the page: {q['name']}")
        problems += [f"{rel}: {m}" for m in i18n_problems(p, en)]
    sitemap = root / "sitemap.xml"
    if not sitemap.exists():
        problems.append("sitemap.xml is missing")
    else:
        listed = set(re.findall(r"<loc>([^<]+)</loc>", sitemap.read_text(encoding="utf-8")))
        pages = {url_for(r) for r in files}
        for u in sorted(pages - listed):
            problems.append(f"sitemap.xml misses {u}")
        for u in sorted(listed - pages):
            problems.append(f"sitemap.xml lists {u}, which is not an indexable page")
    robots = root / "robots.txt"
    if not robots.exists():
        problems.append("robots.txt is missing")
    else:
        r = robots.read_text(encoding="utf-8")
        if f"Sitemap: {SITE}sitemap.xml" not in r:
            problems.append("robots.txt doesn't name the sitemap")
        if re.search(r"^\s*Disallow:\s*/\s*$", r, flags=re.M):
            problems.append("robots.txt disallows the whole site for some crawler")
    llms = root / "llms.txt"
    if not llms.exists():
        problems.append("llms.txt is missing")
    else:
        for u in re.findall(r"\((https://zodyatarot\.app/[^)\s]*)\)", llms.read_text(encoding="utf-8")):
            rel = u[len(SITE):]
            target = root / (rel + "index.html" if rel == "" or rel.endswith("/") else rel)
            if not target.exists():
                problems.append(f"llms.txt links to {u}, which doesn't exist")
    return problems, len(files)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parent.parent))
    root = pathlib.Path(ap.parse_args().root).resolve()
    problems, n = check(root)
    for p in problems:
        print(p)
    print(f"{n} pages checked, {len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
