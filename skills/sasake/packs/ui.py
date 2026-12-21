LANG = "any"
KINDS = ("ui",)
DEFAULT = True
DESCRIPTION = "Flag errors that omit the cause and long labels in capital letters."


def _all_caps(text: str) -> bool:
    return text.isupper() and sum(any(c.isalpha() for c in word) for word in text.split()) > 3


SHAPES = [
    (r"^\s*(?:error|an\s+error\s+occurred|hata|bir\s+hata\s+oluştu)[.!?…:]*\s*$", "error without cause", "ban"),
    (_all_caps, "all caps", "cap"),
]
PHRASES = []
EXAMPLES = {
    "error without cause": {"hit": ["Error!", "Bir hata oluştu."], "miss": ["Error: disk full."]},
    "all caps": {"hit": ["OPEN THE FILE NOW"], "miss": ["OPEN FILE", "Open the file now"]},
}
