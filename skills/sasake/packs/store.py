LANG = "any"
KINDS = ("store",)
DEFAULT = True
DESCRIPTION = "Flag ranking claims in store listings and prices in titles and subtitles."

PRICE = "price in name or subtitle"
_CURRENCY = r"(?:[$€£₺]|\b(?:USD|EUR|GBP|TRY|TL)\b)"
_AMOUNT = r"\d+(?:[.,]\d{1,2})?"
SHAPES = [
    (r"(?<!\w)#\s*1\b|\b(?:best app|en iyi uygulama)\b", "store ranking claim", "ban"),
    (rf"\b(?:free|ücretsiz)\b|{_CURRENCY}\s*{_AMOUNT}|{_AMOUNT}\s*{_CURRENCY}", PRICE, "ban"),
]
PHRASES = []
EXAMPLES = {
    "store ranking claim": {"hit": ["#1 planner", "Best app for notes"], "miss": ["Issue #12", "Plan a trip"]},
    PRICE: {"hit": ["Free notes", "Planner $2.99", "Notlar 49 TL"], "miss": ["Notes 2.0", "Freedom"]},
}
