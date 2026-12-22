"""The shared frame (head, navbar, footer) of the generated English pages.

Generated pages are English only and don't load js/i18n.js: that script would switch the page to right-to-left for an
Arabic browser without having any translated text to show. They load js/main.js for the mobile menu.
"""
import html, json
from config import SITE, APP_STORE, PLAY_FROM_SITE, CF_BEACON_TOKEN

e = html.escape

NAV = [("tarot-card-meanings/", "Tarot cards"), ("zodiac-signs/", "Zodiac signs"), ("faq/", "FAQ"), ("contact.html", "Contact")]
FOOTER = [("tarot-card-meanings/", "Tarot card meanings"), ("zodiac-signs/", "Zodiac signs"),
          ("zodiac-compatibility/", "Zodiac compatibility"), ("best-tarot-apps/", "Best tarot apps"), ("faq/", "FAQ"), ("privacy.html", "Privacy Policy"),
          ("terms.html", "Terms of Service"), ("contact.html", "Contact")]


def url(path):
    """Absolute URL of a site path such as 'faq/' or '' for the home page."""
    return SITE + path


def jsonld(*blocks):
    return "".join(f'\n    <script type="application/ld+json">{json.dumps(b, ensure_ascii=False, separators=(",", ":"))}</script>' for b in blocks)


def breadcrumbs(trail):
    """BreadcrumbList JSON-LD from [(name, path), ...], home first."""
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": url(p)} for i, (n, p) in enumerate(trail)]}


def faq_block(pairs):
    """FAQPage JSON-LD from [(question, answer_text), ...]. The same Q&A must be visible on the page."""
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}


def store_cta(depth, campaign, title="Get a reading with Zodya", text="Tarot, daily horoscopes, palm and coffee cup readings on iPhone and Android."):
    up = "../" * depth
    return f"""
        <aside class="page-cta" aria-label="Download Zodya">
            <h2 class="page-cta-title">{e(title)}</h2>
            <p>{e(text)}</p>
            <div class="page-cta-badges">
                <a href="{e(APP_STORE)}" class="app-store-link"><img src="{up}Assets/whiteAppleBadge.svg" alt="Download on the App Store" class="app-store-badge" width="150" height="50"></a>
                <a href="{e(PLAY_FROM_SITE.format(campaign=campaign))}" class="app-store-link"><img src="{up}Assets/googlePlayBadge.png" alt="Get it on Google Play" class="app-store-badge" width="168" height="50"></a>
            </div>
        </aside>"""


def beacon():
    """Cloudflare Web Analytics: no cookies, no fingerprinting, aggregated counts only."""
    return ("<script type=\"module\" src=\"https://static.cloudflareinsights.com/beacon.min.js\" "
            "data-cf-beacon='{\"token\": \"%s\"}'></script>" % CF_BEACON_TOKEN)


def page(*, path, depth, title, description, body, blocks=(), image="Assets/zodya-tarot-coffee-reading-ai.png", current=None):
    """A whole HTML page. path is the page's site path ('faq/'), depth its folder depth for relative links."""
    up = "../" * depth
    nav = "\n".join(
        f'                <a href="{up}{href}" class="navbar-link{" active" if href == current else ""}"'
        f'{" aria-current=\"page\"" if href == current else ""}>{e(label)}</a>' for href, label in NAV)
    footer = "\n".join(f'                    <a href="{up}{href}">{e(label)}</a>' for href, label in FOOTER)
    return f"""<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{e(title)}</title>
    <meta name="description" content="{e(description)}">
    <link rel="canonical" href="{e(url(path))}">
    <meta property="og:type" content="article">
    <meta property="og:site_name" content="Zodya">
    <meta property="og:url" content="{e(url(path))}">
    <meta property="og:title" content="{e(title)}">
    <meta property="og:description" content="{e(description)}">
    <meta property="og:image" content="{e(url(image))}">
    <meta name="twitter:card" content="summary">
    <link rel="icon" type="image/png" href="{up}Assets/zodya-tarot-coffee-reading-ai.png">
    <link rel="apple-touch-icon" href="{up}Assets/zodya-tarot-coffee-reading-ai.png">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="{up}css/style.css">{jsonld(*blocks)}
</head>
<body class="content-body">
    <nav class="navbar">
        <div class="container navbar-container">
            <a href="{up or './'}" class="navbar-brand">
                <img src="{up}Assets/zodya-tarot-coffee-reading-ai.png" alt="Zodya logo" class="navbar-logo" width="40" height="40">
                <span class="navbar-name">Zodya</span>
            </a>
            <div class="navbar-menu" id="navbarMenu">
{nav}
            </div>
            <button class="navbar-toggle" id="navbarToggle" aria-label="Toggle menu" aria-controls="navbarMenu" aria-expanded="false">
                <span class="navbar-toggle-icon"></span>
            </button>
        </div>
    </nav>
    <main class="content-main">
{body}
    </main>
    <footer class="footer">
        <div class="container">
            <div class="footer-content">
                <div class="footer-brand">
                    <img src="{up}Assets/zodya-tarot-coffee-reading-ai.png" alt="Zodya logo" class="footer-logo" width="40" height="40">
                    <span class="footer-name">Zodya</span>
                </div>
                <nav class="footer-links" aria-label="Footer">
{footer}
                </nav>
                <p class="footer-copyright">&copy; 2026 App Skies Software Limited. Tarot and astrology content is for entertainment and self-reflection.</p>
            </div>
        </div>
    </footer>
    <script src="{up}js/main.js"></script>
    {beacon()}
</body>
</html>
"""
