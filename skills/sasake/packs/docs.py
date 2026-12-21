LANG = "any"
KINDS = ("readme", "docs", "ui")
DEFAULT = True
DESCRIPTION = "Flag links whose labels give no clue about the destination."

_LABEL = (r"(?:click\s+here|here|read\s+more|learn\s+more|buraya\s+tıklayın|tıklayın|"
          r"devamını\s+okuyun|daha\s+fazla\s+bilgi)[.!?…]*")
SHAPES = [
    (rf"^\s*{_LABEL}\s*$|(?<!!)\[\s*{_LABEL}\s*\]\([^)]*\)", "meaningless link text", "ban"),
]
PHRASES = []
EXAMPLES = {
    "meaningless link text": {
        "hit": ["Read more", "See [here](guide.md).", "Buraya tıklayın"],
        "miss": ["[Read the guide](guide.md)", "![Here](map.png)"],
    },
}
