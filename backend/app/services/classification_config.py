CONFIDENCE_THRESHOLD = 0.70

ALLOWED_LANGUAGES = ["english", "hindi", "bangla"]

ALLOWED_SCRIPTS = ["latin", "devanagari", "bengali"]

ALLOWED_CATEGORIES = [
    "security",
    "billing",
    "account",
    "technical",
    "other"
]

ALLOWED_URGENCIES = ["low", "medium", "high"]

CATEGORY_TO_QUEUE = {
    "security": "security",
    "billing": "billing",
    "account": "account",
    "technical": "technical",
    "other": "general"
}

# Normalize alternative language names to our standard values.
LANGUAGE_MAPPING = {
    "english": "english",
    "hindi": "hindi",
    "bangla": "bangla",
    "bengali": "bangla"
}

# A language can have more than one writing script.
VALID_LANGUAGE_SCRIPTS = {
    "english": ["latin"],
    "hindi": ["latin", "devanagari"],
    "bangla": ["latin", "bengali"]
}