#!/usr/bin/env python3
"""Import the tarot card guide from the Zodya iOS app into data/tarot-cards.json and Assets/cards/.

    python3 tools/import_app.py --app ../../01-Published-Apps/iOS/Zodya [--ref origin/main]

Everything is read from the app repository at a git ref (default origin/main), never from its working tree, so a
half-finished local change in the app can't leak onto the site. What it reads:

- the card order from Card.card in CardInfo.swift (the app's image for card i is the asset named str(i + 1)),
- the US English name, upright, reversed, love and yes/no texts from en.lproj/TarotCards.strings,
- the yes/no/maybe verdict of each card from YesNoCards.swift,
- the card images from Assets.xcassets/TarotCards/<n>.imageset/<n>.heic, converted to WebP with ImageMagick.

The JSON keeps the source commit so a reader can tell which app release the meanings come from.
"""
import argparse, json, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import cards  # noqa: E402

CARD_INFO = "LearnTarot/Screens/HomeScreen/HomeSubscreens/LearningScreen/SubScreens/Meanings/Model/CardInfo.swift"
YES_NO = "LearnTarot/Screens/HomeScreen/HomeSubscreens/DailyTarots/YesNo/Model/YesNoCards.swift"
STRINGS = "LearnTarot/App/Localization/en.lproj/TarotCards.strings"
IMAGES = "LearnTarot/App/Resources/Assets/Assets.xcassets/TarotCards/{n}.imageset/{n}.heic"


def git_show(app, ref, path, binary=False):
    out = subprocess.run(["git", "-C", str(app), "show", f"{ref}:{path}"], capture_output=True, check=True)
    return out.stdout if binary else out.stdout.decode("utf-8")


def parse_strings(text):
    """Parse an Apple .strings file into a dict. Handles \" and \\n escapes and /* */ or // comments."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    out = {}
    for m in re.finditer(r'^\s*"((?:[^"\\]|\\.)*)"\s*=\s*"((?:[^"\\]|\\.)*)"\s*;', text, flags=re.M):
        unescape = lambda s: s.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")
        out[unescape(m.group(1))] = unescape(m.group(2))
    return out


def card_order(swift):
    """The card keys in the order of Card.card, e.g. ["WheelOfFortune", "Tower", ...]."""
    return re.findall(r"CardInfo\(name:\s*K\.CardScreen\.cardName(\w+)", swift)


def yes_no_verdicts(swift):
    """Map card key -> "Yes" / "No" / "Maybe" / "Ask again" from YesNoCards.swift."""
    # One strict match per entry: a loose ".*?" would run into the next entry when a verdict has a space ("Ask again").
    pairs = re.findall(r'YesNoCards\(name:\s*K\.CardScreen\.cardName(\w+),\s*yesNoMeaning:\s*K\.CardScreen\.cardYesNoMeaning\1,'
                       r'\s*yesNoMaybeAgain:\s*"([^"]+)"\)', swift)
    verdicts = dict(pairs)
    if len(pairs) != len(verdicts):
        raise SystemExit("a card appears twice in YesNoCards.swift")
    return verdicts


def build_records(order, strings, verdicts):
    records = []
    for i, key in enumerate(order):
        facts = cards.facts(key)
        need = [f"cardName{key}", f"cardMeaning{key}", f"cardReversedMeaning{key}", f"cardLoveMeaning{key}", f"cardYesNoMeaning{key}"]
        missing = [k for k in need if not strings.get(k, "").strip()]
        if missing:
            raise SystemExit(f"{key}: missing strings {missing}")
        if key not in verdicts:
            raise SystemExit(f"{key}: no yes/no verdict in YesNoCards.swift")
        records.append({
            "key": key,
            "image": i + 1,
            "name": strings[f"cardName{key}"],
            "slug": cards.slug(strings[f"cardName{key}"]),
            "upright": strings[f"cardMeaning{key}"].strip(),
            "reversed": strings[f"cardReversedMeaning{key}"].strip(),
            "love": strings[f"cardLoveMeaning{key}"].strip(),
            "yesNo": strings[f"cardYesNoMeaning{key}"].strip(),
            "verdict": verdicts[key],
            **facts,
        })
    return records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", required=True, help="path to the Zodya iOS repository")
    ap.add_argument("--ref", default="origin/main")
    args = ap.parse_args()
    app = pathlib.Path(args.app).resolve()
    commit = subprocess.run(["git", "-C", str(app), "rev-parse", args.ref], capture_output=True, text=True, check=True).stdout.strip()
    order = card_order(git_show(app, args.ref, CARD_INFO))
    if len(order) != 78 or len(set(order)) != 78:
        raise SystemExit(f"expected 78 distinct cards in Card.card, found {len(order)}")
    records = build_records(order, parse_strings(git_show(app, args.ref, STRINGS)), yes_no_verdicts(git_show(app, args.ref, YES_NO)))
    out_dir = ROOT / "Assets" / "cards"
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for r in records:
            heic = pathlib.Path(tmp) / f"{r['image']}.heic"
            heic.write_bytes(git_show(app, args.ref, IMAGES.format(n=r["image"]), binary=True))
            # 300 px wide is the app's own size; strip metadata so the files stay small and reproducible.
            subprocess.run(["magick", str(heic), "-strip", "-resize", "300x", "-quality", "80", str(out_dir / f"{r['slug']}.webp")], check=True)
    data = {"source": {"repository": "Zodya iOS app", "commit": commit, "strings": STRINGS}, "cards": records}
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "tarot-cards.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"imported {len(records)} cards from {commit[:8]}")


if __name__ == "__main__":
    main()
