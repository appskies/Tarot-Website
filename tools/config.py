"""Site-wide facts in one place. Every app fact on the generated pages comes from here or from data/."""

SITE = "https://zodyatarot.app/"
APP_NAME = "Zodya"
STORE_NAME = "Zodya: Tarot AI & Horoscope"  # the App Store name
PUBLISHER = "App Skies Software Limited"   # the seller on the App Store and Google Play
APP_STORE = "https://apps.apple.com/us/app/zodya-tarot-coffee-reading-ai/id6474906451"
PLAY = "https://play.google.com/store/apps/details?id=com.skiestech.tarot"
# Play passes "referrer" to the Install Referrer API, so installs from these pages are told apart from the home page.
PLAY_FROM_SITE = PLAY + "&referrer=utm_source%3Dzodyatarot.app%26utm_medium%3Dwebsite%26utm_campaign%3D{campaign}"
IOS_MIN = "15.6"

# The one-sentence definition used everywhere (llms.txt, JSON-LD, FAQ). OWNER SIGN-OFF PENDING (Workr 87572226):
# the same sentence should go on the App Store, Google Play, social profiles and directories.
DEFINITION = ("Zodya is an AI tarot and astrology app for iPhone and Android with tarot readings, daily horoscopes, "
              "palm and coffee cup readings, and a guide to all 78 tarot card meanings.")

# Cloudflare Web Analytics (cookieless) site token for zodyatarot.app. Public by design: it sits in every page.
CF_BEACON_TOKEN = "2f6043ed938a470589570fa73e99261e"
