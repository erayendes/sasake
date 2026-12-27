import re

LANG = "any"
KINDS = ("changelog", "store")
DEFAULT = True
DESCRIPTION = "Flag release notes that describe the code instead of what changed for the reader."

_CODE_DETAIL = re.compile(
    r"\brefactor(?:s|ed)?\b"
    r"|\b(?:bump|update|upgrade)(?:s|d|ed)?\s+(?:the\s+)?(?:dev\s+)?dependencies\b"
    r"|(?<![\w/.:])(?:[\w.-]+/)+[\w-]+\.(?:c|cc|cpp|cs|go|java|js|jsx|kt|m|php|py|rb|rs|swift|ts|tsx)\b", re.I,
)


def _code_detail(text: str) -> bool:
    return not text.startswith("#") and bool(_CODE_DETAIL.search(text))


SHAPES = [
    (_code_detail, "code detail in release note", "ban"),
]
PHRASES = []
EXAMPLES = {
    "code detail in release note": {
        "hit": [
            "- Refactored the sync code.",
            "- Fix a crash in src/sync/queue.ts when the list is empty.",
            "- Update dependencies.",
            "- Eşitleme kodu refactor edildi.",
        ],
        "miss": [
            "- Sync no longer stops when the list is empty.",
            "- Add `--format json` to the export command.",
            "- You can now open config.js from the menu.",
            "- See https://example.com/docs/guide.js for the steps.",
            "- Boş listede eşitleme artık durmuyor.",
            "### Refactoring",
        ],
    },
}
