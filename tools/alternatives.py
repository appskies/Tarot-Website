"""The "<app> alternative" pages (labyrinthos-alternative/, co-star-alternative/).

Same rules as tools/comparison.py: every fact about another app comes from that app's own App Store (US) and Google
Play listing, no ratings or rankings, and each page says that we make Zodya and when the other app is the better
choice. Facts about Zodya must be true of the current release on both platforms. Re-check the listings before changing
CHECKED.
"""

CHECKED = "2026-12-24"
CHECKED_TEXT = "December 24, 2026"

ZODYA_PRICE = "Free to download, with a subscription for some readings"
ZODYA_LANGUAGES = "More than 30"
NOT_LISTED = "Not mentioned in its store listings"

# slug: app (key in comparison.APPS), name (short), title, description, h1, lede, rows (label, other app, Zodya),
# choose_zodya and choose_other (reasons), others (keys in comparison.APPS), faq (question, answer)
PAGES = {
    "labyrinthos-alternative": {
        "app": "labyrinthos", "name": "Labyrinthos",
        "title": "Labyrinthos Alternative: Tarot Apps to Try in 2026",
        "description": "Looking for an app like Labyrinthos? See how Zodya compares for AI tarot, horoscopes, palm and coffee cup readings, plus other tarot apps to try.",
        "h1": "Labyrinthos alternative: tarot, horoscopes and palm readings in one app",
        "lede": "Zodya is the alternative to try if you want more than tarot cards: AI tarot readings, a daily horoscope, your birth chart, and palm and coffee cup readings from a photo, all in one app for iPhone and Android.",
        "rows": [
            ("Best for", "Learning tarot and logging readings from your own deck", "Getting many kinds of readings in one app"),
            ("Tarot readings", "More than 50 spreads", "A daily card, yes or no, love spreads and your own questions"),
            ("AI readings", "Yes, as an optional purchase", "Yes, every reading is written for you by AI"),
            ("Card lessons", "Yes, with quizzes, for tarot, lenormand and runes", "Yes, with quizzes, for all 78 tarot cards"),
            ("Daily horoscope", "Mentioned in its Google Play listing", "Yes, for your sign"),
            ("Birth chart", NOT_LISTED, "Your Sun, Moon and rising sign"),
            ("Palm reading from a photo", NOT_LISTED, "Yes"),
            ("Coffee cup reading from a photo", NOT_LISTED, "Yes"),
            ("Languages (App Store)", "English", ZODYA_LANGUAGES),
            ("Price", "Free to download, with optional purchases", ZODYA_PRICE),
        ],
        "choose_zodya": [
            "You want a written answer to your own question, without learning a spread first.",
            "You want tarot, a daily horoscope, and palm and coffee cup readings in the same app.",
            "You'd rather read in Spanish, French, German, Arabic, Japanese or another language than in English.",
        ],
        "choose_other": [
            "You read with your own deck and want to log and annotate those readings in a journal.",
            "You also want to learn lenormand and runes.",
            "You want a wide choice of spreads and decks.",
        ],
        "others": ["tarot-simple", "trusted-tarot"],
        "faq": [
            ("What is the best alternative to Labyrinthos?",
             "It depends on what you want to do. Zodya fits if you want AI tarot readings, horoscopes, and palm and coffee cup readings in one app. Tarot Simple is close to Labyrinthos for lessons and a reading journal, and Trusted Tarot has 27 spreads."),
            ("Is there an app like Labyrinthos that also does palm reading?",
             "Yes. Zodya reads your palm or your coffee cup from a photo, next to tarot readings and a daily horoscope."),
            ("Can I learn the tarot card meanings in Zodya?",
             "Yes. Zodya has lessons and quizzes on all 78 cards, and the upright, reversed, love and yes or no meaning of every card is also free on this site."),
        ],
    },
    "co-star-alternative": {
        "app": "co-star", "name": "Co-Star",
        "title": "Co-Star Alternative: Astrology Apps to Try in 2026",
        "description": "Looking for an app like Co-Star? See how Zodya compares for horoscopes, birth charts, AI tarot and palm readings, plus other astrology apps to try.",
        "h1": "Co-Star alternative: horoscopes, tarot and your birth chart in one app",
        "lede": "Zodya is the alternative to try if you want tarot next to your horoscope: a daily horoscope, your Sun, Moon and rising sign, AI tarot readings, and palm and coffee cup readings from a photo, all in one app for iPhone and Android.",
        "rows": [
            ("Best for", "Full birth charts and comparing them with friends", "Horoscopes, tarot and other readings in one app"),
            ("Daily horoscope", "Yes, personalized", "Yes, for your sign"),
            ("Birth chart", "Your entire chart", "Your Sun, Moon and rising sign"),
            ("Compatibility", "Compare charts with friends", "A love compatibility check"),
            ("Tarot readings", NOT_LISTED, "A daily card, yes or no, love spreads and your own questions"),
            ("Palm and coffee cup readings", NOT_LISTED, "Yes, from a photo"),
            ("Who writes the readings", "Astrologers working with AI", "AI, from your cards, your photo or your sign"),
            ("Languages (App Store)", "English", ZODYA_LANGUAGES),
            ("Price", "Free to download, with in-app purchases", ZODYA_PRICE),
        ],
        "choose_zodya": [
            "You want to ask your own question and get a tarot reading, not only a horoscope.",
            "You want your horoscope, tarot, and palm and coffee cup readings in the same app.",
            "You'd rather read in Spanish, French, German, Arabic, Japanese or another language than in English.",
        ],
        "choose_other": [
            "You want to study your entire birth chart.",
            "Your friends are on Co-Star and you want to compare charts with them.",
            "You want horoscopes that astrologers help to write.",
        ],
        "others": ["the-pattern", "chani", "timepassages"],
        "faq": [
            ("What is the best alternative to Co-Star?",
             "It depends on what you miss in Co-Star. Zodya fits if you want tarot, palm and coffee cup readings next to your daily horoscope. CHANI and TimePassages suit you if you want readings written by astrologers, and The Pattern reads your chart as a psychological profile."),
            ("Is there an app like Co-Star with tarot?",
             "Yes. Zodya has AI tarot readings, a daily horoscope and a birth chart with your Sun, Moon and rising sign in one app for iPhone and Android."),
            ("Does Zodya show my rising sign?",
             "Yes. Enter your birth date, time and place, and Zodya works out your Sun, Moon and rising sign."),
        ],
    },
}
