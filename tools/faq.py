"""The FAQ page's questions and answers. Every app fact here must be true of the current release; the sources are
noted per answer (App Store listing, privacy policy, terms). OWNER SIGN-OFF PENDING before merge (Workr 87572226)."""
from config import DEFINITION, IOS_MIN, PUBLISHER

# (question, answer). Answers are plain text: they are shown on the page and copied into the FAQPage JSON-LD.
FAQ = [
    ("What is Zodya?", DEFINITION),
    ("What kinds of readings does Zodya have?",
     "Tarot readings (a daily card, yes or no questions, love and relationship spreads and readings for your own question), "
     "a daily horoscope for your sign, coffee cup readings and palm readings from a photo you take, a soulmate drawing and a "
     "love compatibility check. It also has lessons and quizzes on the 78 tarot card meanings."),
    ("Does Zodya have a birth chart?",
     "Yes. Enter your birth date, time and place, and Zodya works out your Sun, Moon and rising sign. The rising "
     "sign needs your birth time and place."),
    ("Is Zodya free?",
     "Zodya is free to download. Some readings and features need a subscription, and new subscribers may be offered a free "
     "trial. A subscription renews automatically unless you cancel it at least 24 hours before the renewal date in your "
     "App Store or Google Play account settings."),
    ("Is Zodya on iPhone and Android?",
     f"Yes. Zodya is on the App Store for iPhone (iOS {IOS_MIN} or later) and on Google Play for Android phones."),
    ("Does Zodya use AI?",
     "Yes. Readings are written by an AI model from the cards you draw, the photo you take or the sign you pick, together "
     "with the profile details you give the app, such as your name, birth date and relationship status. Our privacy policy "
     "lists the AI providers we use and what is sent to them."),
    ("What happens to my coffee cup and palm photos?",
     "The photo is sent to our AI vision provider to write your reading. We don't store it on our own servers, and the "
     "provider doesn't use it to train its models. The provider may keep it for up to about 30 days for abuse monitoring "
     "before deleting it."),
    ("Are the readings accurate?",
     "Tarot, horoscopes and the other readings in Zodya are for entertainment and self-reflection. They are not a "
     "substitute for professional advice about health, money, relationships or the law."),
    ("Which languages does Zodya support?",
     "The app is available in more than 30 languages, including English, Spanish, French, German, Arabic, Japanese and Korean."),
    ("How do I delete my Zodya account?",
     "In the app, tap the Settings icon in the top-right corner of the Home screen, scroll to the bottom and tap Delete "
     "Account. You can also email a deletion request from the email "
     "address on your account, or use the contact form on this site. Deleting your account doesn't cancel a subscription: "
     "cancel it in your App Store or Google Play settings."),
    ("Who makes Zodya?", f"Zodya is made by {PUBLISHER}."),
]
