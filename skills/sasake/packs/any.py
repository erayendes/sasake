LANG = "any"
KINDS = None
DEFAULT = True
DESCRIPTION = "Flag dashes and short questions followed by an answer."

SHAPES = [
    (r"\s[—–]\s|—", "dash", "ban"),
    (r"(?<=\S)\s--\s(?=\w)", "dash", "cap"),
    (r"(^|[.!?]\s+)\S+(\s\S+){0,2}\?\s+\w", "question, then answer", "ban"),
]
PHRASES = []
EXAMPLES = {
    "dash": {
        "hit": ["Save—then close.", "Save -- then close."],
        "miss": ["Pages 3–5.", "Run `check --scan` first."],
    },
    "question, then answer": {"hit": ["Need help? Call us."], "miss": ["Need help?"]},
}
