import re

LANG = "any"
KINDS = ("store",)
DEFAULT = True
DESCRIPTION = ("Flag ranking claims in store listings, prices or discounts in titles and subtitles, "
               "a listing that opens with a welcome, and keyword lists that spend room on app or free.")

# packs.Rules.for_text keeps each of these labels only for the fields it names.
PRICE = "price in name or subtitle"
WASTED = "wasted keyword"
FIELDS = {PRICE: ("name", "subtitle", "title"), WASTED: ("keywords",)}
_CURRENCY = r"(?:[$€£₺]|\b(?:USD|EUR|GBP|TRY|TL)\b)"
_AMOUNT = r"\d+(?:[.,]\d{1,2})?"
# "50% off" or "%50 indirim" is a sale; "100% offline" is not, hence the word boundary after "off".
_DISCOUNT = r"\d+(?:[.,]\d+)?\s?%\s?(?:off|indirim)\b|%\s?\d+(?:[.,]\d+)?\s?indirim"

# A rank or a download count the listing cannot prove. Each form must name the app, so that
# "the most downloaded songs" or "top tips" in a description stay unmarked.
# "#1" is a rank, except where it numbers a thing ("Step #1", "#1: Pick a photo") or belongs to a list ("#2 and #1").
_NUMBERED = ("step", "issue", "rule", "tip", "reason", "question", "player", "bug", "ticket", "task", "lesson", "chapter", "level", "round",
             "photo", "picture", "image", "item", "slide", "page", "screen", "version", "option", "device", "file", "team", "room", "track",
             "episode", "day", "week", "goal", "section", "part", "stage", "game", "match", "test", "note", "table", "figure", "order", "slot",
             "adım", "kural", "hata", "soru", "ipucu", "neden", "oyuncu", "görev", "ders", "bölüm", "seviye", "tur", "fotoğraf", "resim", "sayfa", "ekran", "sürüm", "seçenek", "cihaz", "dosya", "takım", "oda", "gün", "hafta", "hedef", "not")
_LISTED = tuple(rf"#{digits}{joint}" for digits in (r"\d", r"\d\d", r"\d\d\d") for joint in (",", " and", ", and", " ve", " &"))
_RANKING = (
    r"(?<![\w#])" + "".join(rf"(?<!{word}\s)" for word in (*(rf"\b{noun}" for noun in _NUMBERED), *_LISTED))
    + r"#1\b(?!\s*[:)]|,?\s*(?:and|ve|&)?\s*#\d)|\b(?:best app|en iyi uygulama)\b"
    r"|\b(?:top[- ]rated|most[- ]downloaded|number[- ]one)\s+(?:\w+\s+)?apps?\b"
    r"|\ben\s+çok\s+indirilen\s+(?:\w+\s+)?uygulama|\b(?:bir|1)\s+numaralı\s+(?:\w+\s+)?uygulama"
)

# A paragraph that opens by greeting the reader: the first lines before "more" say nothing about
# the app. Turkish needs the dative on a name ("Notely'ye hoş geldiniz") or a bare greeting, so
# "Yeni üyelere hoş geldiniz hediyesi" (a welcome gift) stays unmarked.
_WELCOME = (
    r"^\s*(?:welcome\s+to\b|welcome\s*[!.]"
    r"|hoş\s*geldiniz\b|[\w.-]+['’](?:y?[ae])\s+hoş\s*geldiniz\b)"
)

# Words the App Store keyword field should not spend bytes on: the store already knows the
# listing is an app, and "free" belongs to the price, not to search.
_WASTED = {"app", "apps", "free", "uygulama", "uygulamalar", "ücretsiz", "bedava"}


def _wasted_keyword(text: str) -> bool:
    """App or free as a term of its own in the keywords field."""
    return not re.search(r"[.!?:;]", text) and any(item.strip().replace("İ", "i").casefold() in _WASTED for item in text.split(","))


SHAPES = [
    (_RANKING, "store ranking claim", "ban"),
    (rf"\b(?:free|ücretsiz|bedava)\b|{_CURRENCY}\s*{_AMOUNT}|{_AMOUNT}\s*{_CURRENCY}|{_DISCOUNT}", PRICE, "ban"),
    (_WELCOME, "welcome opener", "ban"),
    (_wasted_keyword, WASTED, "ban"),
]
PHRASES = []
EXAMPLES = {
    "store ranking claim": {
        "hit": ["#1 planner", "Best app for notes", "The top-rated budget app", "Number one notes app",
                "En çok indirilen not uygulaması", "Türkiye'nin 1 numaralı bütçe uygulaması"],
        "miss": ["Issue #12", "Step #1: Pick a photo.", "Plan a trip", "See the most downloaded songs of the week", "Top tips for packing",
                 "En çok dinlenen şarkılar", "Rated by 2,000 runners"],
    },
    PRICE: {
        "hit": ["Free notes", "Planner $2.99", "Notlar 49 TL", "Bedava not defteri", "Planner 50% off",
                "Notlar %50 indirim"],
        "miss": ["Notes 2.0", "Freedom", "100% offline maps", "İndirim takibi"],
    },
    "welcome opener": {
        "hit": ["Welcome to Tidy, the inbox for your receipts.", "Welcome! Plan the week in five minutes.",
                "Tidy'ye hoş geldiniz! Fişlerinizi tek yerde toplayın.",
                "Hoş geldiniz. Haftanızı beş dakikada planlayın."],
        "miss": ["Plan the week in five minutes.", "New members get a welcome gift.",
                 "Welcome screens now load faster.", "We welcome ideas at hello@example.com.",
                 "Yeni üyelere hoş geldiniz hediyesi veriyoruz.", "Haftanızı beş dakikada planlayın."],
    },
    WASTED: {
        "hit": ["app,notes", "receipt,scanner,app,expense", "fiş,tarayıcı,ücretsiz,gider", "budget, Free, savings, bills",
                "not,günlük,uygulama,ajanda"],
        "miss": ["receipt,scanner,expense,tax", "Free, fast and private.", "gluten free,recipe,meal plan",
                 "Aylık bütçe, kolayca", "Scan receipts, track bills and export to CSV."],
    },
}
