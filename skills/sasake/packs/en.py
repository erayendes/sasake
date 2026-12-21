"""Sentence patterns and stock phrases in English."""

LANG = "en"
KINDS = None
DEFAULT = True
DESCRIPTION = "Flag common English sentence patterns and stock phrases."

# Where a sentence starts: the start of the text, or after . ! ? : and a space.
_START = r"(?:^|[.!?:]\s+)"
# Intensifiers and buzz adjectives that pile up in machine-written copy.
_INTENS = r"(?:very|really|truly|incredibly|extremely|highly|super|remarkably|exceptionally|absolutely|deeply|insanely|blazingly)"
_BUZZ = (r"(?:robust|scalable|seamless|powerful|intuitive|flexible|efficient|reliable|performant|secure|modern|elegant"
         r"|lightweight|comprehensive|versatile|innovative|cutting-edge|user-friendly|streamlined|dynamic)")
# Past participles for passive voice: regular -ed forms (minus common words that only end in -ed) and frequent irregulars.
_NOT_PARTICIPLE = r"(?:need|speed|feed|seed|bleed|breed|embed|exceed|proceed|succeed|indeed|shed|hundred|naked|wicked|sacred|kindred|red|bed|wed|led)"
_IRREGULAR = (r"(?:written|made|done|given|taken|shown|known|seen|built|sent|found|kept|held|left|lost|paid|bought|brought"
              r"|caught|chosen|driven|forgotten|frozen|hidden|broken|spoken|stolen|thrown|drawn|grown|sold|told|meant|run|set)")
# Words that open a condition or a reason: "If the app is not open, it is safe" states a case, not a contrast.
_COND = r"(?:if|when|whenever|unless|once|because|since|while|although|though|until|whether)"

# (regex, label, kind): kind "ban" warns even once, "cap" only when a second mark is in the same paragraph.
SHAPES = [
    # "not just X", or "X is not Y, it's Z" in a clause that does not open with a condition.
    (r"\bnot (just|only|merely)\b"
     r"|(?:^|[.?!;:,\n])(?:(?!\b" + _COND + r"\b)[^.?!,;:\n])*?\b(isn't|is not|not)\b[^.?!,]{0,60},\s*(but|it's|it is)\b",
     "contrast", "ban"),
    (r"(\b(no|without|zero)\b[^.?!]*){2}", "negation list", "ban"),
    # A sentence that circles before it says anything.
    (_START + r"(?:(?:it is|it['’]s) worth (?:noting|mentioning|pointing out|remembering)"
              r"|it (?:should|must|can) be (?:noted|mentioned|said|pointed out) that"
              r"|when it comes to\b|as far as [^.?!,]{1,40} (?:is concerned|goes)\b"
              r"|the (?:thing|truth|reality|fact of the matter) is\b"
              r"|one (?:thing|point) to (?:keep in mind|remember|consider) is\b)", "roundabout opener", "ban"),
    # Three sentences in a row that open with the same word.
    (r"(?:^|[.!?]\s+)(\w+)\b[^.!?]*[.!?]\s+\1\b[^.!?]*[.!?]\s+\1\b", "same opening word", "cap"),
    # Two intensifiers in a row, or an intensifier on a pair of buzz adjectives, or three buzz adjectives.
    (r"\b" + _INTENS + r",?\s+" + _INTENS + r"\b"
     r"|\b" + _INTENS + r"\s+" + _BUZZ + r",?\s+(?:and\s+)?" + _BUZZ + r"\b"
     r"|\b" + _BUZZ + r",\s+" + _BUZZ + r",?\s+and\s+" + _BUZZ + r"\b", "stacked qualifiers", "ban"),
    # Lines left over from a chat reply.
    (r"\bI hope (?:this|that) helps\b|\bgreat question\b|\bas an AI(?: language model)?,\s*I\b|\bas a (?:large )?language model\b"
     r"|\bI(?:['’]d| would) be (?:happy|glad) to\b|\byou['’]re absolutely right\b"
     r"|\blet me know if you (?:have|need) (?:any|more|further|other)\b|\bas of my (?:last|latest) (?:update|training)\b"
     r"|" + _START + r"(?:certainly|absolutely|of course)!", "chatbot leftover", "ban"),
    # The text talks about itself instead of saying its content.
    (r"\bin this (?:section|guide|article|post|tutorial|document|page|chapter|readme),? (?:we|I|you)(?:['’]ll| will| are going to| shall)\b"
     r"|\blet['’]s (?:dive|jump|delve) (?:in|into)\b|\bbelow,? you(?:['’]ll| will) find\b", "text about itself", "ban"),
    (_START + r"(?:this|the following|the next) (?:section|guide|article|post|tutorial|document|page|chapter)"
              r"(?: below)?(?: will)? (?:explains?|describes?|covers?|walks?|outlines?|discuss(?:es)?|explores?|introduces?|dives?)\b",
     "text about itself", "cap"),
    # Curly quotes next to straight ones: an opening and closing pair that do not match, or a curly mark among straight apostrophes.
    (r"\"[^\"“”\n]*[“”]|[“”][^\"“”\n]*\"(?!\")|^(?=[\s\S]*[‘’])[\s\S]*\w'\w|^(?=[\s\S]*\w'\w)[\s\S]*[‘’]", "curly quotes", "ban"),
    # Bold on lowercase words in the middle of a sentence, twice or more.
    # The scan starts only where a run of text starts (text start, after "*" or a newline), so a long line is read once.
    (r"(?<![^*\n])[^\w*\n]*\w[^*\n]*\*\*(?-i:[a-z])[^*\n]*\*\*[^*\n]*\*\*(?-i:[a-z])[^*\n]*\*\*", "decorative bold", "ban"),
    # be-verb + past participle.
    (r"\b(?:am|is|are|was|were|be|been|being|isn't|aren't|wasn't|weren't)\s+(?:\w+ly\s+)?(?:(?!" + _NOT_PARTICIPLE + r"\b)\w{2,}ed|"
     + _IRREGULAR + r")\b", "passive voice", "cap"),
    (r"\b(?:just|really|actually|basically|simply|literally)\b", "filler word", "cap"),
    (_START + r"there(?:\s+(?:is|are|was|were)|['’]s)\b", "there is/are opening", "cap"),
]

# (regex, plain alternative or "", kind): padded openers and emphasis phrases.
PHRASES = [
    (r"\bin order to\b", "to", "cap"),
    (r"\b(?:due|owing) to the fact that\b", "because", "ban"),
    (r"\bin spite of the fact that\b", "although", "ban"),
    (r"\bat (?:this|the present) (?:point in )?time\b", "now", "ban"),
    (r"\bin the event that\b", "if", "ban"),
    (r"\bhas the (?:ability|capacity) to\b", "can", "ban"),
    (r"\bfor the purpose of\b", "for, to", "cap"),
    (r"\bprior to\b", "before", "cap"),
    (r"\ba (?:large|great|significant) number of\b", "many", "cap"),
    (r"\bthe vast majority of\b", "most", "cap"),
    (r"\ba wide (?:range|variety|array) of\b", "many, or name them", "cap"),
    (r"\ba plethora of\b", "many", "ban"),
    (r"\b(?:it is|it's) important to (?:note|remember|understand)\b", "", "ban"),
    (r"\bneedless to say\b", "", "ban"),
    (r"\bit goes without saying\b", "", "ban"),
    (r"\bin today's [\w-]+(?: [\w-]+)? (?:world|age|era|landscape)\b", "", "ban"),
    (r"\bever-(?:changing|evolving|growing) (?:world|landscape)\b", "", "ban"),
    (r"\btake (?:it|your [\w-]+(?: [\w-]+)?|things) to the next level\b", "", "ban"),
    (r"\bgame[- ]?changer\b", "", "ban"),
    (r"\b(?:unlock|unleash|harness) the (?:full )?(?:power|potential) of\b", "use", "ban"),
    (r"\bdelv(?:e|es|ing) (?:into|deeper)\b", "look at", "ban"),
    (r"\bnavigat(?:e|es|ing) the (?:complexities|intricacies) of\b", "", "ban"),
    (r"\ba testament to\b", "", "ban"),
    (r"\bplays? an? (?:crucial|vital|pivotal|key|critical) role\b", "matters", "ban"),
    (r"\bin the realm of\b", "in", "ban"),
    (r"\bfirst and foremost\b", "first", "ban"),
    (r"\beach and every\b", "every", "ban"),
    (r"\blast but not least\b", "", "ban"),
    (r"\bat the end of the day\b", "", "ban"),
    (r"\bwhether you're an? [\w-]+(?: [\w-]+)? or an?\b", "", "ban"),
    (r"\blook no further\b", "", "ban"),
    (r"\bin a nutshell\b", "", "ban"),
    (r"\b(?:that being said|having said that|with that being said)\b", "", "cap"),
    (r"(?:^|[.!?]\s+)in conclusion\b", "", "ban"),
    (r"\bit's no secret that\b", "", "ban"),
    (r"\brest assured\b", "", "ban"),
    (r"\butiliz(?:e|es|ed|ing)\b", "use", "ban"),
    (r"\bembark(?:s|ed|ing)? on\b", "start", "ban"),
    (r"\b(?:state-of-the-art|cutting-edge|best-in-class|world-class)\b", "", "cap"),
]
# A phrase written with a straight apostrophe also matches the curly one (today's, today’s).
PHRASES = [(rx.replace("'", "['’]"), plain, kind) for rx, plain, kind in PHRASES]

# Keep the examples with the skill so --test-rule works outside the repository.
EXAMPLES = {
    "contrast": {
        "hit": [
            "It is not just an app, it is a guide."
        ],
        "miss": [
            "Open Settings to turn on alerts.",
            "If the app is not open, it is safe to update.",
            "If you do not see the file, it's in the Trash."
        ]
    },
    "negation list": {
        "hit": [
            "No ads, no tracking, no fuss."
        ],
        "miss": [
            "The app shows no ads."
        ]
    },
    "roundabout opener": {
        "hit": [
            "It is worth noting that sync runs every hour.",
            "It’s worth mentioning that the export keeps your folders.",
            "When it comes to backups, the app copies your notes every night.",
            "It should be noted that the free plan has three lists.",
            "As far as privacy is concerned, your notes stay on the device.",
            "Sync is on. The thing is, it only runs on Wi-Fi."
        ],
        "miss": [
            "Sync runs every hour.",
            "Your notes are worth keeping, so the app backs them up every night.",
            "Tap Back when it comes up on screen.",
            "The free plan has three lists, as far as the store page says."
        ]
    },
    "same opening word": {
        "hit": [
            "You can add tags. You can pin notes. You can share a list.",
            "Sync is fast. Sync is safe. Sync is free."
        ],
        "miss": [
            "You can add tags. Pinned notes stay on top. Lists can be shared.",
            "You can add tags. You can pin notes."
        ]
    },
    "stacked qualifiers": {
        "hit": [
            "The editor is very truly fast.",
            "A highly robust and scalable sync engine.",
            "It is incredibly, extremely easy to set up.",
            "A powerful, intuitive and flexible editor."
        ],
        "miss": [
            "The editor is very fast.",
            "A robust parser for CSV files.",
            "The service is highly available and runs in two regions.",
            "A fast and small editor."
        ]
    },
    "chatbot leftover": {
        "hit": [
            "I hope this helps!",
            "Certainly! Here is the list of shortcuts.",
            "Great question. The export runs once a day.",
            "As an AI, I cannot open your files.",
            "Let me know if you have any other questions.",
            "I’d be happy to explain the settings."
        ],
        "miss": [
            "This guide helps you set up sync.",
            "The export certainly runs once a day.",
            "Ask a question in the forum.",
            "Let me know when the build is done.",
            "Use the app as an AI assistant for your notes.",
            "We're happy to help with the setup."
        ]
    },
    "text about itself": {
        "hit": [
            "In this guide, we will set up sync on a new Mac.",
            "Let's dive into the settings.",
            "Below you will find every shortcut.",
            "This section explains how sync works.",
            "The following guide will walk you through the setup."
        ],
        "miss": [
            "Set up sync on a new Mac in three steps.",
            "The settings are under the gear icon.",
            "Every shortcut is listed below.",
            "Sync works every hour; the section on conflicts has the details."
        ]
    },
    "curly quotes": {
        "hit": [
            "Don’t close the app while it's syncing.",
            "Press \"Save” to keep your changes.",
            "Press “Save\" to keep your changes."
        ],
        "miss": [
            "Don't close the app while it's syncing.",
            "Don’t close the app while it’s syncing.",
            "Press \"Save\" to keep your changes.",
            "Press “Save” to keep your changes."
        ]
    },
    "decorative bold": {
        "hit": [
            "Sync is **really** fast and **always** on.",
            "Your notes are **never** lost and **fully** private."
        ],
        "miss": [
            "**Note:** sync runs every hour.",
            "Open **Settings**, then tap **Privacy**.",
            "Sync is **always** on."
        ]
    },
    "passive voice": {
        "hit": [
            "Your files are uploaded to the cloud.",
            "The report was written by the team.",
            "The list has been quietly updated."
        ],
        "miss": [
            "The app uploads your files to the cloud.",
            "The team wrote the report.",
            "You need a speed test to proceed."
        ]
    },
    "filler word": {
        "hit": [
            "Just tap Save.",
            "The export is really fast.",
            "Simply drag the file here."
        ],
        "miss": [
            "Tap Save.",
            "The export is fast.",
            "Drag the file here."
        ]
    },
    "there is/are opening": {
        "hit": [
            "There are three ways to share a list.",
            "Sync is on. There is a limit of ten devices.",
            "There’s a new widget for today."
        ],
        "miss": [
            "You can share a list three ways.",
            "Put the file there and tap Save.",
            "Where is the export button?"
        ]
    },
    "stock phrase": {
        "hit": [
            "Tap Save in order to keep your changes.",
            "Sync stopped due to the fact that the disk is full.",
            "In spite of the fact that it is free, the app has no ads.",
            "Exports are not available at this point in time.",
            "In the event that sync fails, the app tries again.",
            "The app has the ability to read PDF files.",
            "Use the token for the purpose of signing in.",
            "Back up your notes prior to the update.",
            "A large number of people use the free plan.",
            "The vast majority of exports finish in a minute.",
            "The app reads a wide range of file types.",
            "There is a plethora of themes.",
            "It's important to note that exports are private.",
            "Needless to say, your data stays on the device.",
            "It goes without saying that backups matter.",
            "In today’s fast-paced world, notes get lost.",
            "Stay on top of the ever-changing landscape of tools.",
            "Take your notes to the next level.",
            "The new search is a game-changer.",
            "Unlock the full power of your photos.",
            "This guide delves into the settings.",
            "Navigate the complexities of tax season.",
            "The rating is a testament to our team.",
            "Backups play a crucial role in your workflow.",
            "In the realm of note apps, speed counts.",
            "First and foremost, turn on sync.",
            "Each and every note is encrypted.",
            "Last but not least, export your data.",
            "At the end of the day, a backup is a copy.",
            "Whether you're a student or a teacher, the app keeps your notes.",
            "Look no further for a notes app.",
            "In a nutshell, the app keeps notes.",
            "That being said, the free plan has limits.",
            "In conclusion, sync is on by default.",
            "It's no secret that backups save time.",
            "Rest assured, your notes are safe.",
            "The app utilizes your camera to scan receipts.",
            "Embark on your writing journey.",
            "A state-of-the-art editor."
        ],
        "miss": [
            "Tap Save to keep your changes.",
            "Sync stopped because the disk is full.",
            "The order of your lists is kept.",
            "Exports are not available now.",
            "If sync fails, the app tries again.",
            "The app can read PDF files.",
            "Back up your notes before the update.",
            "Many people use the free plan.",
            "Most exports finish in a minute.",
            "The app reads PDF, DOCX and TXT files.",
            "Exports are private.",
            "Your data stays on the device.",
            "Notes get lost when you change phones.",
            "Search now reads handwriting.",
            "This guide covers the settings.",
            "Backups save your notes every night.",
            "Turn on sync first.",
            "Every note is encrypted.",
            "Finally, export your data.",
            "Students and teachers use the app to keep notes.",
            "The free plan has limits.",
            "Sync is on by default.",
            "The app uses your camera to scan receipts.",
            "Rotate the photo to landscape.",
            "The team tested every edge of the editor."
        ]
    }
}
