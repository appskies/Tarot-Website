"""The twelve zodiac signs: facts and the site's own copy.

The Zodya app has no per-sign profile text (its sign strings are Soulmate-drawing copy), so this copy is written for
the site. Dates are the usual tropical-zodiac ranges; the exact change day moves by a day in some years.
Compatibility follows the traditional element rule (see compatibility()), the rule most astrology guides use.
"""

SIGNS = [
    {"name": "Aries", "glyph": "♈", "symbol": "the Ram", "dates": "March 21 to April 19", "element": "Fire", "modality": "Cardinal",
     "ruler": "Mars", "card": "Emperor",
     "summary": "Aries opens the zodiac year, and it acts like it. People with the Sun in Aries tend to move first and think on the way, which makes them good at starting things and impatient with anything that stalls.",
     "strengths": ["Direct and honest", "Quick to act", "Brave in new situations", "Energetic and competitive"],
     "challenges": ["Impatient", "Can start more than they finish", "Quick temper that fades just as fast"],
     "love": "In love Aries likes the chase and says what it feels. It needs a partner who can keep up and who won't take a blunt word too personally."},
    {"name": "Taurus", "glyph": "♉", "symbol": "the Bull", "dates": "April 20 to May 20", "element": "Earth", "modality": "Fixed",
     "ruler": "Venus", "card": "Hierophant",
     "summary": "Taurus is the sign of comfort and staying power. Taureans like good food, nice things and a steady routine, and once they commit to a plan or a person they rarely let go.",
     "strengths": ["Reliable and patient", "Loyal", "Practical with money", "Enjoys the good things in life"],
     "challenges": ["Stubborn", "Slow to accept change", "Can get possessive"],
     "love": "Taurus shows love through time, touch and small acts of care. It wants security first, so trust has to be built before it opens up."},
    {"name": "Gemini", "glyph": "♊", "symbol": "the Twins", "dates": "May 21 to June 20", "element": "Air", "modality": "Mutable",
     "ruler": "Mercury", "card": "Lovers",
     "summary": "Gemini is curious about everything and bored by repetition. Geminis talk, read, text and switch topics fast, and they are often the person who knows a little about everyone in the room.",
     "strengths": ["Curious and quick to learn", "Funny and talkative", "Adapts easily", "Good with people"],
     "challenges": ["Restless", "Can seem inconsistent", "Avoids heavy emotions"],
     "love": "Gemini falls for a good conversation. It needs variety and a partner who is also a friend, and it can drift when things get too predictable."},
    {"name": "Cancer", "glyph": "♋", "symbol": "the Crab", "dates": "June 21 to July 22", "element": "Water", "modality": "Cardinal",
     "ruler": "the Moon", "card": "Chariot",
     "summary": "Cancer is the zodiac's caretaker. Cancers feel things deeply, remember everything and build a home wherever they are, though the hard shell comes out when they feel hurt.",
     "strengths": ["Caring and protective", "Loyal to family and friends", "Intuitive", "Good memory for what matters to people"],
     "challenges": ["Moody", "Holds on to old hurts", "Can retreat instead of saying what is wrong"],
     "love": "Cancer loves with its whole heart and wants the same back. Reassurance and a sense of home matter more to it than grand gestures."},
    {"name": "Leo", "glyph": "♌", "symbol": "the Lion", "dates": "July 23 to August 22", "element": "Fire", "modality": "Fixed",
     "ruler": "the Sun", "card": "Strength",
     "summary": "Leo is ruled by the Sun and likes to shine. Leos are warm, generous and dramatic in the best sense, and they lift a room when they walk in.",
     "strengths": ["Generous and warm", "Confident", "Creative", "Loyal and protective"],
     "challenges": ["Needs attention and praise", "Proud", "Can take criticism hard"],
     "love": "Leo is a romantic who wants to be adored and adores back. Loyalty and appreciation keep it happy; feeling ignored does not."},
    {"name": "Virgo", "glyph": "♍", "symbol": "the Maiden", "dates": "August 23 to September 22", "element": "Earth", "modality": "Mutable",
     "ruler": "Mercury", "card": "Hermit",
     "summary": "Virgo notices the details others miss. Virgos like to be useful, fix what is broken and keep things in order, and they show care by helping.",
     "strengths": ["Practical and organized", "Hard-working", "Helpful", "Sharp and analytical"],
     "challenges": ["Perfectionist", "Self-critical", "Worries a lot"],
     "love": "Virgo shows love through small, practical things. It takes time to open up and values a partner who is reliable over one who is flashy."},
    {"name": "Libra", "glyph": "♎", "symbol": "the Scales", "dates": "September 23 to October 22", "element": "Air", "modality": "Cardinal",
     "ruler": "Venus", "card": "Justice",
     "summary": "Libra is the sign of balance, fairness and good company. Libras are diplomatic and charming, and they care about beauty and harmony around them.",
     "strengths": ["Fair-minded", "Charming and social", "Good at seeing both sides", "Has a sense of style"],
     "challenges": ["Indecisive", "Avoids conflict", "Can put others' wishes before its own"],
     "love": "Libra is happiest in a partnership. It wants romance, equality and calm, and it may avoid a hard talk longer than it should."},
    {"name": "Scorpio", "glyph": "♏", "symbol": "the Scorpion", "dates": "October 23 to November 21", "element": "Water", "modality": "Fixed",
     "ruler": "Pluto (traditionally Mars)", "card": "Death",
     "summary": "Scorpio feels everything at full strength and shows little of it. Scorpios are private, perceptive and determined, and they want the truth even when it is uncomfortable.",
     "strengths": ["Loyal", "Determined", "Perceptive", "Brave about hard truths"],
     "challenges": ["Jealous", "Secretive", "Slow to forgive"],
     "love": "Scorpio wants depth and total honesty. Once it trusts someone it is fiercely loyal, and betrayal is hard for it to get past."},
    {"name": "Sagittarius", "glyph": "♐", "symbol": "the Archer", "dates": "November 22 to December 21", "element": "Fire", "modality": "Mutable",
     "ruler": "Jupiter", "card": "Temperance",
     "summary": "Sagittarius wants to see more, learn more and do more. Sagittarians are optimistic and honest, love travel and big ideas, and hate feeling fenced in.",
     "strengths": ["Optimistic", "Adventurous", "Honest", "Open-minded"],
     "challenges": ["Restless", "Tactless at times", "Can avoid commitment"],
     "love": "Sagittarius needs a partner who is also an adventure buddy. Freedom and a shared sense of humor matter more to it than routine."},
    {"name": "Capricorn", "glyph": "♑", "symbol": "the Sea-Goat", "dates": "December 22 to January 19", "element": "Earth", "modality": "Cardinal",
     "ruler": "Saturn", "card": "Devil",
     "summary": "Capricorn plays the long game. Capricorns are ambitious, disciplined and responsible, and they often carry more than their share without complaining.",
     "strengths": ["Disciplined", "Responsible", "Patient with long goals", "Dry sense of humor"],
     "challenges": ["Works too much", "Can seem cold at first", "Hard on themselves"],
     "love": "Capricorn takes love seriously and moves slowly. It shows care by building a stable future and wants a partner it can count on."},
    {"name": "Aquarius", "glyph": "♒", "symbol": "the Water Bearer", "dates": "January 20 to February 18", "element": "Air", "modality": "Fixed",
     "ruler": "Uranus (traditionally Saturn)", "card": "Star",
     "summary": "Aquarius thinks about the future and about people as a whole. Aquarians are independent, original and often a little ahead of their time.",
     "strengths": ["Original thinker", "Independent", "Friendly and fair", "Cares about causes"],
     "challenges": ["Can seem detached", "Stubborn about its ideas", "Pulls away from emotional scenes"],
     "love": "Aquarius wants a partner who is a friend first and respects its space. It opens up slowly and values honesty over drama."},
    {"name": "Pisces", "glyph": "♓", "symbol": "the Fish", "dates": "February 19 to March 20", "element": "Water", "modality": "Mutable",
     "ruler": "Neptune (traditionally Jupiter)", "card": "Moon",
     "summary": "Pisces closes the zodiac year and seems to feel a bit of everything. Pisceans are imaginative, compassionate and artistic, and they pick up on moods without being told.",
     "strengths": ["Compassionate", "Imaginative and artistic", "Intuitive", "Gentle"],
     "challenges": ["Escapes into daydreams", "Easily hurt", "Finds it hard to say no"],
     "love": "Pisces is a romantic who loves without holding back. It needs a kind partner who keeps it grounded without crushing its dreams."},
]

# Fire and air feed each other, earth and water feed each other: the traditional element rule.
FRIENDLY = {"Fire": {"Fire", "Air"}, "Air": {"Air", "Fire"}, "Earth": {"Earth", "Water"}, "Water": {"Water", "Earth"}}


TEXT = "\ufe0e"  # variation selector-15: show the glyph as text (gold), not as a purple emoji


def glyph(sign):
    return sign["glyph"] + TEXT


def slug(sign):
    return sign["name"].lower()


def by_name(name):
    return next(s for s in SIGNS if s["name"] == name)


def compatibility(a, b):
    """Traditional match between two signs by their places on the zodiac wheel.

    - "same": the same sign
    - "trine": 4 signs apart, same element: the easiest match
    - "sextile": 2 signs apart, friendly elements: an easy match
    - "opposite": 6 signs apart: strong attraction, different needs
    - "square": 3 signs apart, same modality but clashing elements: the most friction
    - "neutral": 1 or 5 signs apart: little in common, can still work
    """
    i, j = SIGNS.index(a), SIGNS.index(b)
    d = min((i - j) % 12, (j - i) % 12)
    return {0: "same", 1: "neutral", 2: "sextile", 3: "square", 4: "trine", 5: "neutral", 6: "opposite"}[d]


LABELS = {"same": "Same sign", "trine": "Easiest match", "sextile": "Easy match", "opposite": "Opposites attract",
          "square": "Most friction", "neutral": "Little in common"}
