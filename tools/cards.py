"""Facts about each tarot card that don't depend on the app's wording: arcana, number, suit, element and the
Golden Dawn zodiac correspondence of the Major Arcana. Keys are the app's card keys (CardInfo.swift)."""
import re

# Rider-Waite-Smith numbering of the Major Arcana.
MAJOR = ["Fool", "Magician", "HighPriestess", "Empress", "Emperor", "Hierophant", "Lovers", "Chariot", "Strength", "Hermit",
         "WheelOfFortune", "Justice", "HangedMan", "Death", "Temperance", "Devil", "Tower", "Star", "Moon", "Sun",
         "Judgement", "World"]
SUITS = {"Wands": "Fire", "Cups": "Water", "Swords": "Air", "Pentacles": "Earth"}
RANKS = ["Ace", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Page", "Knight", "Queen", "King"]
# The twelve Major Arcana cards the Hermetic Order of the Golden Dawn tied to a zodiac sign.
ZODIAC = {"Emperor": "Aries", "Hierophant": "Taurus", "Lovers": "Gemini", "Chariot": "Cancer", "Strength": "Leo",
          "Hermit": "Virgo", "Justice": "Libra", "Death": "Scorpio", "Temperance": "Sagittarius", "Devil": "Capricorn",
          "Star": "Aquarius", "Moon": "Pisces"}
ROMAN = ["0", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII",
         "XVIII", "XIX", "XX", "XXI"]


def slug(name):
    """'The High Priestess' -> 'the-high-priestess', 'Ace of Cups' -> 'ace-of-cups'."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def facts(key):
    """Arcana facts for an app card key such as 'Fool' or 'CupsAce'."""
    if key in MAJOR:
        n = MAJOR.index(key)
        return {"arcana": "Major", "number": n, "numeral": ROMAN[n], "suit": None, "rank": None, "element": None,
                "zodiac": ZODIAC.get(key)}
    m = re.fullmatch(r"(Wands|Cups|Swords|Pentacles)(\w+)", key)
    if not m or m.group(2) not in RANKS:
        raise ValueError(f"unknown card key {key!r}")
    suit, rank = m.groups()
    return {"arcana": "Minor", "number": RANKS.index(rank) + 1, "numeral": None, "suit": suit, "rank": rank,
            "element": SUITS[suit], "zodiac": None}


def sort_key(card):
    """Deck order: Major Arcana 0-21, then Wands, Cups, Swords, Pentacles, each Ace to King."""
    if card["arcana"] == "Major":
        return (0, 0, card["number"])
    return (1, list(SUITS).index(card["suit"]), card["number"])
