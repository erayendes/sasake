import re
import unicodedata


LANG = "any"
KINDS = None
DEFAULT = True
DESCRIPTION = "Flag dashes, short questions followed by an answer and traces of pasted text."


# Consume a whole emoji flag before looking for stray tag characters.
_INVISIBLE = re.compile(
    r"\U0001f3f4[\U000e0020-\U000e007e]+\U000e007f"
    r"|[\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff\U000e0001\U000e0020-\U000e007f]"
)


# These scripts have no spaces between words. A zero-width space marks where a line can break.
_UNSPACED = re.compile(r"[\u0e00-\u0eff\u0f00-\u0fff\u1000-\u109f\u1780-\u17ff]")


def _needs_joiner(char):
    # Non-Latin scripts, combining marks (including viramas), emoji and skin tones.
    return (char.isalpha() and not unicodedata.name(char, "").startswith("LATIN ")
            or unicodedata.category(char) in ("Mn", "Mc", "So", "Sk"))


def invisible_characters(text):
    """Yield matches for stray characters, skipping script and layout controls in context."""
    rtl = None
    for match in _INVISIBLE.finditer(text):
        char = match[0]
        if len(char) > 1:
            continue
        if char in "\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069":
            if rtl is None:
                rtl = any(c.isalpha() and unicodedata.bidirectional(c) in ("R", "AL") for c in text)
            if rtl:
                continue
        neighbors = text[max(0, match.start() - 1):match.start()] + text[match.end():match.end() + 1]
        if char == "\u200b" and _UNSPACED.search(neighbors):
            continue
        if char in "\u200c\u200d\u2060":
            if char == "\u2060":  # Keep a compound or a bullet and its text on the same line.
                if any(c.isspace() or c in "-‐" for c in neighbors):
                    continue
            elif any(_needs_joiner(c) for c in neighbors):
                continue
        yield match


# These can occur inside quotations and quoted link destinations.
PASTE_SHAPES = [
    (r":contentReference\[oaicite:\d+\]\{index=\d+\}", "citation code", "ban"),
    (r"(?:\?|&(?:amp;)?)utm_source=chatgpt\.com(?=$|[\s&#>)\]`\"'”’]|[.,;:!?](?=\s|$))", "ChatGPT tracking", "ban"),
    # Exclude Markdown links and menu paths where the label represents the signed-in user.
    (r"(?<![\[\]\\])(?<![>›»→]\s)\[(?:(?:your|company|your company) (?:name|e-?mail(?: address)?)|your company"
     r"|adınız(?: soyadınız)?|şirket adı|e-posta adresiniz)\](?!\s*[\[(:>›»→])", "unfilled placeholder", "ban"),
    (lambda text: any(invisible_characters(text)), "invisible character", "ban"),
]

SHAPES = [
    (r"\s[—–]\s|—", "dash", "ban"),
    (r"(?<=\S)\s--\s(?=\w)", "dash", "cap"),
    (r"(^|[.!?]\s+)\S+(\s\S+){0,2}\?\s+\w", "question, then answer", "ban"),
    *PASTE_SHAPES,
]
PHRASES = []
EXAMPLES = {
    "dash": {
        "hit": ["Save—then close.", "Save -- then close."],
        "miss": ["Pages 3–5.", "Run `check --scan` first."],
    },
    "question, then answer": {"hit": ["Need help? Call us."], "miss": ["Need help?"]},
    "citation code": {
        "hit": ["See note 3. :contentReference[oaicite:0]{index=0}", "Kaynak :contentReference[oaicite:12]{index=12}"],
        "miss": ["See note [3].", "Kaynaklar [1] ve [2].", "Use index=0 for the first row."],
    },
    "ChatGPT tracking": {
        "hit": ["[Guide](https://example.org/?utm_source=chatgpt.com)",
                "[1]: https://example.org/a?lang=tr&utm_source=chatgpt.com&v=2",
                "<a href=\"/help?utm_source=chatgpt.com\">Help</a>"],
        "miss": ["https://chatgpt.com/", "https://example.org/?utm_source=mail",
                 "https://example.org/?utm_source=chatgpt.company", "The field is utm_source."],
    },
    "unfilled placeholder": {
        "hit": ["Regards, [Your Name]", "Write to [Company Email].", "Sayın [Adınız],", "[Şirket Adı] adına"],
        "miss": ["Open [Your account](settings).", "[Your Name][1]", "[Company Email]: https://example.org/",
                 "[Adınız](profil)", "[Şirket Adı][]", "Select [Save].", "Listeden [Tümü] seçin.",
                 "Profile > [Your Name] > Photo"],
    },
    "invisible character": {
        "hit": ["Up\u200bdate", "Kay\ufeffdet", "A\u200cB", "a\u200db", "Open\u200e", "Bitti\u200f"],
        "miss": ["10\u00a0MB", "e\u00adposta", "👩\u200d💻", "می\u200cروم", "क्\u200dष", "שלום\u200e"],
    },
}
