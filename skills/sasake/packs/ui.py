import re

LANG = "any"
KINDS = ("ui",)
DEFAULT = True
DESCRIPTION = ("Flag errors that omit the cause, errors that are only a code, validation messages that "
               "omit the rule, instructions that rely on color or position, and long labels in capital letters.")


def _all_caps(text: str) -> bool:
    return text.isupper() and sum(any(c.isalpha() for c in word) for word in text.split()) > 3


# A whole string that is an error code and nothing else: "Error 403", "Sync error (code -1009)",
# "Hata kodu: 500", or a constant such as ERR_CONNECTION_TIMEOUT. The reader learns nothing they
# can act on. A code after a sentence ("Couldn't sync. Try again later. (code -1009)") passes.
_CODE = re.compile(
    r"\s*(?:[\w-]+\s+){0,2}(?:error|hata(?:sı)?)\s*\(?\s*(?:code|kodu?)?\s*[:#]?\s*-?\d[\w.-]*\s*\)?[.!]*\s*",
    re.I,
)


def _code_only(text: str) -> bool:
    return bool(_CODE.fullmatch(text) or re.fullmatch(r"\s*(?:E|ERR|ERROR)_[A-Z0-9_]+[.!]?\s*", text))


# A whole string that only says "it failed", at most with an interjection before it and a bare
# "try again" after it. Anything else in the string (a cause, a field, a step) lets it pass.
_OPENER = r"(?:(?:oops|whoops|uh[\s-]?oh|sorry|eyvah|hay\s+aksi|maalesef|üzgünüz)[,.!?…]*\s+)?"
_FAILED = (
    r"(?:error|an\s+error\s+(?:has\s+)?occurred|(?:an?\s+)?(?:unexpected|unknown)\s+error(?:\s+(?:has\s+)?occurred)?"
    r"|something\s+went\s+wrong"
    r"|hata|bilinmeyen\s+hata|(?:beklenmeyen\s+|bilinmeyen\s+)?bir\s+(?:hata|sorun)\s+(?:oluştu|meydana\s+geldi)"
    r"|bir\s*şeyler\s+ters\s+gitti)"
)
_RETRY = r"(?:\s+(?:please\s+)?try\s+again(?:\s+later)?|\s+(?:lütfen\s+)?(?:daha\s+sonra\s+)?(?:tekrar|yeniden)\s+deneyin(?:iz)?)?"
_NO_CAUSE = rf"^\s*{_OPENER}{_FAILED}[.!?…:]*{_RETRY}[.!?…]*\s*$"

# "Invalid." or "Date is invalid." with nothing after it: the reader learns that the value is
# wrong, not what a right one looks like. "Geçersiz kıl/say/olarak" are verbs (invalidate), not errors.
_INVALID = (
    r"^\s*(?:(?:the\s+|your\s+)?[\w-]+(?:\s+[\w-]+)?\s+(?:is|was)\s+)?invalid(?:\s+[\w-]+){0,2}[.!]*\s*$"
    r"|^\s*(?:[\w-]+(?:\s+[\w-]+)?\s+)?geçersiz(?!\s+(?:kıl|say|ol|ilan))(?:\s+[\w-]+){0,2}[.!]*\s*$"
)

# An instruction that names a control only by its color or place on the screen: a reader who
# cannot see the color or the layout cannot follow it. A legend that explains a color
# ("The red icon means sync failed") gives no instruction and passes.
_COLORS_EN = r"(?:red|green|blue|yellow|orange|gr[ae]y)"
_COLORS_TR = r"(?:kırmızı|yeşil|mavi|sarı|turuncu|gri)"
_SENSORY = (
    rf"\b(?:tap|click|press|select|choose|use|fix|correct|check)\s+(?:on\s+)?(?:the\s+)?"
    rf"(?:{_COLORS_EN}\s+(?:button|link|icon|field|box)s?(?!\s+(?:labell?ed|named|called|marked)\b)"
    r"|(?:button|link|icon|arrow)s?\s+(?:below|above|on\s+the\s+(?:left|right)|at\s+the\s+(?:top|bottom)))\b"
    rf"|\b(?:fields?|items?|entries|boxes)\s+(?:marked|shown|highlighted|outlined)\s+in\s+{_COLORS_EN}\b"
    # Bare "in red" may describe the product itself, so it needs an instruction around it.
    rf"|\b(?:fix|correct|check|complete|fill\s+(?:in|out)|review|edit|update|enter|select|choose)\b[^.!?]{{0,60}}"
    rf"\b(?:(?:fields?|entries)\s+in\s+{_COLORS_EN}\b"
    # "Choose from 3 items in red or blue" names the colors on sale; "Fix the items in red and purple" does not.
    rf"|(?:items?|boxes)\s+in\s+{_COLORS_EN}\b(?!\s+(?:or|and)\s+(?:{_COLORS_EN}|black|white|pink|purple|brown|navy|beige|silver|gold)\b))"
    rf"|\b(?:fix|correct|check|complete|review|update)\s+(?:(?:the|all|any|your)\s+)*(?:items?|boxes)\s+in\s+{_COLORS_EN}\b"
    rf"|\b(?:fields?|items?|entries|boxes)\s+in\s+{_COLORS_EN}\s+(?:are|is)\s+(?:required|invalid|missing|mandatory)\b"
    rf"|\b(?:{_COLORS_TR}|aşağıdaki|yukarıdaki|alttaki|üstteki|sağdaki|soldaki)\s+(?:renkli\s+)?"
    r"(?:düğme|buton|bağlantı|simge|alan|kutu)\w*\s+(?:\w+\s+)?"
    r"(?:dokunun|tıklayın|basın|seçin|düzeltin|doldurun|kontrol\s+edin)"
    rf"|\b{_COLORS_TR}(?:yla|\s+ile)\s+(?:işaretli|gösterilen)"
)

SHAPES = [
    (_NO_CAUSE, "error without cause", "ban"),
    (_code_only, "error code only", "ban"),
    (_INVALID, "invalid without the rule", "ban"),
    (_SENSORY, "color or position only", "ban"),
    (_all_caps, "all caps", "cap"),
]
PHRASES = []
EXAMPLES = {
    "error without cause": {
        "hit": ["Error!", "Bir hata oluştu.", "Something went wrong.", "Oops! Something went wrong. Please try again.",
                "An unexpected error occurred.", "Maalesef bir sorun oluştu. Lütfen tekrar deneyin.",
                "Bir şeyler ters gitti."],
        "miss": ["Error: disk full.", "Bir hata oluştu. Disk dolu.",
                 "Something went wrong while saving. Your draft is still on this phone.",
                 "OOPS! SOMETHING WENT WRONG — PLEASE TRY AGAIN",
                 "Couldn't connect to the server. Check your internet connection and try again."],
    },
    "error code only": {
        "hit": ["Error 403", "Sync error (code -1009).", "Server error 500!", "Hata kodu: 500",
                "Bağlantı hatası (kod -1009)", "Error: 0x80040154", "ERR_CONNECTION_TIMEOUT"],
        "miss": ["Couldn't sync. Try again when you're online. (code -1009)", "Error rate under 0.1%",
                 "Fixed 3 errors", "Hata 2 kez denendi, sonra durdu.", "An error occurred.",
                 "Eşitlenemedi. Değişiklikleriniz bu telefonda duruyor.", "Error_count"],
    },
    "invalid without the rule": {
        "hit": ["Invalid.", "Invalid date.", "Invalid email address.", "Password is invalid.", "Geçersiz.",
                "Geçersiz tarih.", "E-posta adresi geçersiz."],
        "miss": ["Invalid date. Enter a date after today.", "Mark as invalid", "Geçersiz kıl",
                 "Oturumları geçersiz say", "Geçersiz olarak işaretle", "Invalidate sessions",
                 "Bu tarih geçersiz, bugünden sonraki bir tarih seçin.", "Not valid after 31 March"],
    },
    "color or position only": {
        "hit": ["Fix the fields in red.", "Tap the green button to start.", "Click the button below to continue.",
                "Kırmızı alanları düzeltin.", "Aşağıdaki düğmeye dokunun.", "Kırmızıyla işaretli alanları doldurun."],
        "miss": ["The red icon means sync failed.", "Check the blue button labeled Save.",
                 "Two items in red are out of stock.", "Tap Save below the list.", "Fix the email address and the phone number.",
                 "Kırmızı simge eşitlemenin durduğunu gösterir.", "Kaydet düğmesine dokunun."],
    },
    "all caps": {"hit": ["OPEN THE FILE NOW"], "miss": ["OPEN FILE", "Open the file now"]},
}
