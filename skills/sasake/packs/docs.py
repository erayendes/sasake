LANG = "any"
KINDS = ("readme", "docs", "ui")
DEFAULT = True
DESCRIPTION = "Flag links whose labels give no clue about the destination."

_LABEL = (r"(?:(?:click|tap)\s+here|here|read\s+more|learn\s+more|buraya\s+(?:tıklayın|dokunun)|"
          r"tıklayın|devamını\s+okuyun|daha\s+fazla\s+(?:bilgi|öğren(?:in)?))[.!?…]*")
SHAPES = [
    (rf"^\s*{_LABEL}\s*$|(?<!!)\[\s*{_LABEL}\s*\]\([^)]*\)", "meaningless link text", "ban"),
]
PHRASES = []
EXAMPLES = {
    "meaningless link text": {
        "hit": ["Read more", "Tap here", "See [here](guide.md).", "Buraya tıklayın", "Daha fazla öğren"],
        "miss": ["[Read the guide](guide.md)", "Tap here to save.", "![Here](map.png)"],
    },
}
