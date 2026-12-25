"""Sentence patterns and stock phrases in English."""

LANG = "en"
KINDS = None
DEFAULT = True
DESCRIPTION = "Flag common English sentence patterns and stock phrases."

# Where a sentence starts: the start of the text, or after . ! ? : and a space.
_START = r"(?:^|[.!?:]\s+)"
_END = r"(?=[.!?…]|\s*$)"
_IS = r"(?:['’]s|\s+is)"
# Intensifiers and buzz adjectives that pile up in machine-written copy.
_INTENS = r"(?:very|really|truly|incredibly|extremely|highly|super|remarkably|exceptionally|absolutely|deeply|insanely|blazingly)"
_BUZZ = (r"(?:robust|scalable|seamless|powerful|intuitive|flexible|efficient|reliable|performant|secure|modern|elegant"
         r"|lightweight|comprehensive|versatile|innovative|cutting-edge|user-friendly|streamlined|dynamic)")
# Past participles for passive voice: regular -ed forms (minus common words that only end in -ed) and frequent irregulars.
_NOT_PARTICIPLE = r"(?:need|speed|feed|seed|bleed|breed|embed|exceed|proceed|succeed|indeed|shed|hundred|naked|wicked|sacred|kindred|red|bed|wed|led)"
_IRREGULAR = (r"(?:written|made|done|given|taken|shown|known|seen|built|sent|found|kept|held|left|lost|paid|bought|brought"
              r"|caught|chosen|driven|forgotten|frozen|hidden|broken|spoken|stolen|thrown|drawn|grown|sold|told|meant|run|set)")
# Short noun phrases. Skip "no one called", "no matter what" and status messages like "No files found".
_NO_ITEM = (r"no(?!\s+(?:one|matter)\s)\s+\w[\w'’-]*"
            r"(?:\s+(?!" + _IRREGULAR + r"\b)\w[\w'’-]*)?")
# Words that open a condition or a reason: "If the app is not open, it is safe" states a case, not a contrast.
_COND = r"(?:if|when|whenever|unless|once|because|since|while|although|though|until|whether)"

# (regex, label, kind): kind "ban" warns even once, "cap" only when a second mark is in the same paragraph.
SHAPES = [
    # "not just X" (and auxiliary negations like "doesn't just X"), or "X is not Y, it's Z" outside conditions,
    # plus short split-sentence contrast templates.
    (r"\b(?:not|doesn['’]t|don['’]t|didn['’]t|isn['’]t|aren['’]t|wasn['’]t|weren['’]t|can['’]t|cannot|won['’]t|wouldn['’]t|shouldn['’]t)\s+(?:just|only|merely)\b"
     r"|(?:^|[.?!;:,\n])(?:(?!\b" + _COND + r"\b)[^.?!,;:\n])*?\b(isn't|is not|aren't|are not|not)\b[^.?!,]{0,60},\s*(but|it's|it is|they're|they are)\b"
     r"|" + _START + r"(?:this|it|that)\s+(?:doesn['’]t|does not)\s+mean\b[^.?!]{1,80}[.;]\s*(?:it|this|that)\s+(?:means|is)\b"
     r"|" + _START + r"not\s+because\b[^.?!]{1,70}[.,]\s*(?:but\s+)?because\b"
     r"|\bthe\s+(?:question|answer|problem|issue|goal|point)\s+(?:isn['’]t|is not)\b[^.?!]{1,70}[.,]\s*(?:it['’]s|it is)\b"
     r"|\b(?:isn['’]t|is not)\s+the\s+problem[.,]\s+\S[^.?!]{0,50}\bis\b"
     r"|\bstops?\s+being\b[^.?!,]{1,40}\band\s+starts?\s+being\b",
     "contrast", "ban"),
    (r"\w,\s+not(?!\s+(?:just|only|merely)\b)(?:\s+\w[\w'’-]*){1,5}" + _END, "contrast", "cap"),
    (r"(\b(no|without|zero)\b[^.?!]*){2}"
     r"|" + _START + r"(?:it\s+(?:was|is)n['’]t\s+\S|not\s+(?:a|an|the)\s+\S)[^.?!]{1,45}[.!?,]\s*(?:it\s+(?:was|is)n['’]t|not)\s+\S"
     r"|" + _START + _NO_ITEM + r"[.!]\s+" + _NO_ITEM + _END,
     "negation list", "ban"),
    # Skip conditions and claims that already form a negation list with the tail.
    (_START + r"(?!" + _COND + r"\b)(?=\w)(?![^.?!,;:]*\b(?:no|without|zero)\b)[^.?!,;:]+,\s+" + _NO_ITEM + _END,
     "short negative tail", "cap"),
    # A full claim followed by a comma and a shallow -ing commentary or benefit tail.
    (r",\s+(?:highlighting|underscoring|symbolizing|showcasing|demonstrating|emphasizing|illustrating|fostering"
     r"|ensuring\s+(?:that\s+)?(?:you|your|every|all|no|nothing)"
     r"|(?:allow|enabl|empower)ing\s+(?:you|users?|teams?)\s+to"
     r"|making\s+it\s+(?:easier(?:\s+than\s+ever)?|faster|possible|simple|simpler)\s+to"
     r"|paving\s+the\s+way\s+for)\b", "trailing pile-on", "ban"),
    # A staged label and colon before the point.
    (_START + r"(?:the\s+(?:best|worst|hardest|easiest|coolest|craziest|most\s+important)\s+part"
              r"|here['’]s\s+(?:the\s+(?:thing|secret|catch|deal|truth|kicker)|what\s+(?:i\s+mean|matters|changed|happened))"
              r"|one\s+word|think\s+about\s+it|spoiler(?:\s+alert)?|plot\s+twist|pro\s+tip|hint)\s*:",
     "colon reveal", "ban"),
    # A quotable verdict line or promo tagline at the end of a block.
    (_START + r"(?:let\s+that\s+sink\s+in|read\s+that\s+again"
              r"|that" + _IS + r"\s+(?:the\s+real\s+win|why\s+(?:this|that|it)\s+matters)" + _END +
              r"|that" + _IS + r"\s+the\s+(?:power\s+of(?!\s+(?:two|\d+)\b)|magic\s+of|beauty\s+of)\b"
              r"|here" + _IS + r"\s+why\s+(?:this|that)\s+matters(?=[:.!?…]|\s*$)"
              r"|and\s+that" + _IS + r"\s+okay\b"
              r"|because\s+your\s+(?:time|privacy|data|work|focus)\s+matters[!.]*$)"
     r"|[.!?]\s+(?:full\s+stop|(?-i:Period))[.!]*$"  # alone, "Period" is a date range label
     r"|(?:^|[.!?:,]\s+)and\s+(?:so\s+)?much\s+more[!.]*$"
     r"|" + _START + r"[a-z]+(?:-[a-z]+)?,\s+re(?:defined|imagined)[.!]*$", "tidy closer", "ban"),
    # A concession before an objection, or a staged alternative in a guide.
    (_START + r"(?:i(?:['’]m|\s+am)\s+not\s+saying\s+"
              r"(?:that|you|we|it|this|[^.!?,]{1,60}\b(?:is|are|not|isn['’]t|aren['’]t|doesn['’]t))"
              r"|a\s+tempting\s+approach\s+would\s+be\s+to)\b", "unasked objection", "cap"),
    # Leave named groups, citations and "Studies show up ..." alone.
    (_START + r"(?:experts\s+(?:believe|recommend)|studies\s+show(?!\s+up\b))\b(?![^.!?\n]{0,120}[\[(])",
     "unnamed source", "cap"),
    (r"\bmay\s+potentially\b", "double hedge", "cap"),
    # Indirect copula substitutes for "is" and "has".
    (r"\b(?:serves?|stands?)\s+as\s+(?:a|an|the|your|our)\b|\bboasts?\s+(?:a|an|over|\d)\b"
     r"|\b(?:this|our|its|the\s+new)\s+(?:app|design|editor|update|release|version|interface|plan)\s+(?:now\s+|also\s+)?features\b",
     "dodging is and has", "cap"),
    # An inanimate noun given human agency where the reader can act.
    (r"\b(?:this|the|our)\s+(?:app|tool|feature|option|setting|editor|platform|solution|update|release|system)"
     r"\s+(?:allows?|enables?|lets?|empowers?)\s+(?:you|users?|teams?|developers?|everyone)\s+(?:to\s+)?\w+"
     r"|\bthe\s+(?:data|numbers?|metrics?|results?|logs?)\s+(?:tells?\s+(?:us|a\s+story)|speaks?\s+for\s+(?:itself|themselves))\b",
     "abstract subject", "cap"),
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
     r"|\blet me know if you (?:have|need) (?:any|more|further|other)\b|\bas of my (?:last|latest) (?:update|training|knowledge cutoff)\b"
     r"|\bno problem!|\bwant me to (?:go deeper|expand|rewrite|explain)\b"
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
    # Weak filler adverbs (excluding "not just" / "doesn't just") and sentence-initial editorial adverbs.
    (r"(?<!\bnot\s)(?<!n['’]t\s)\bjust\b|\b(?:really|actually|basically|simply|literally|extremely|fairly|quite"
     r"|remarkably|significantly|substantially|fundamentally|inherently|inevitably|genuinely)\b"
     r"|" + _START + r"(?:importantly|crucially|interestingly|notably),", "filler word", "cap"),
    (_START + r"there(?:\s+(?:is|are|was|were)|['’]s)\b", "there is/are opening", "cap"),
    # Paragraph opening with conversational "So" or mid-paragraph "So, ...", skipping "So that/many/much/far/long/fast/does...".
    (r"^so(?!\s+(?:that|many|much|far|long|fast|often|few|well|do|does|did|is|are|was|were|can|will|would|could|should|has|have|had)\b|,?\s+why\b)\b"
     r"|" + _START + r"so,\s", "starts with so", "cap"),
    # Accidental repeated adjacent function word.
    (r"\b(the|an|to|of|with|from|and|or|but|are|was|were|been|have|has|would|could|should|their|your|its)\s+\1\b",
     "repeated word", "ban"),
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
    (r"\bdesigned\s+with\s+you\s+in\s+mind\b", "", "ban"),
    (r"\bto\s+ensure\s+the\s+best\s+experience\b", "", "ban"),
    (r"\bthis\s+underscores\s+our\s+commitment\s+to\b", "", "ban"),
    (r"\bin a nutshell\b", "", "ban"),
    (r"\b(?:that being said|having said that|with that being said)\b", "", "cap"),
    (r"(?:^|[.!?]\s+)in conclusion\b", "", "ban"),
    (r"\bit's no secret that\b", "", "ban"),
    (r"\brest assured\b", "", "ban"),
    (r"\butiliz(?:e|es|ed|ing)\b", "use", "ban"),
    (r"\bembark(?:s|ed|ing)? on\b", "start", "ban"),
    (r"\b(?:state-of-the-art|cutting-edge|best-in-class|world-class)\b", "", "cap"),
    (r"\bhere's\s+the\s+thing\b", "", "ban"),
    (r"\b(?:to\s+be\s+honest|i'm\s+going\s+to\s+be\s+honest)\b", "", "cap"),
    (r"\b(?:let's|we'll)\s+be\s+honest(?=[,:])", "", "cap"),
    (r"\blet\s+me\s+be\s+clear\b", "", "ban"),
    (r"\bthe\s+uncomfortable\s+truth\s+is\b", "", "ban"),
    (r"\bmake\s+no\s+mistake\b", "", "ban"),
    (r"\bat\s+its\s+core\b", "", "cap"),
    (r"\bit\s+turns\s+out\b", "", "cap"),
    (r"\bdeep\s+dive\b", "close look", "cap"),
    (r"\bdouble\s+down\s+on\b", "commit to, increase", "cap"),
    (r"\bcircle\s+back\b", "return, follow up", "cap"),
    (r"\bon\s+the\s+same\s+page\b", "agreed", "cap"),
    (r"\btake\s+a\s+step\s+back\b", "pause", "cap"),
    (r"\blow[- ]hanging\s+fruit\b", "easy wins, quick fixes", "ban"),
    (r"\bthink\s+outside\s+the\s+box\b", "", "ban"),
    (r"\bno[- ]brainer\b", "easy choice", "cap"),
    (r"\b(?:moving\s+forward|going\s+forward),", "from now on", "cap"),
    (r"\bfor\s+all\s+intents\s+and\s+purposes\b", "", "ban"),
    (r"\bduring\s+the\s+course\s+of\b", "during", "cap"),
    (r"\bsubsequent\s+to\b", "after", "cap"),
    (r"\b(?:with|in)\s+regards?\s+to\b", "about", "cap"),
    (r"\bplease\s+be\s+(?:advised|informed)\s+that\b", "", "ban"),
    (r"\bas\s+previously\s+mentioned,", "", "cap"),
    (r"\b(?:reply|respond)\s+in\s+a\s+timely\s+manner\b", "", "cap"),
    (r"\bdear\s+(?:valued\s+customer|user),", "", "ban"),
    (r"\bi\s+hope\s+this\s+e-?mail\s+finds\s+you\s+well\b", "", "ban"),
    (r"\bi\s+wanted\s+to\s+reach\s+out(?=[.!?…]|\s*$|\s+(?:about|regarding|(?:to|and)\s+(?:you|ask|share|let|see|discuss))\b)",
     "", "ban"),
    (r"\bwe\s+(?:are\s+pleased|regret)\s+to\s+(?:inform|note|announce)\b", "", "ban"),
    (r"\bwe(?:'re|\s+are)\s+(?:thrilled|excited)\s+to\s+(?:announce|unveil)\b", "", "ban"),
    (r"\bwe\s+(?:sincerely\s+)?apologi[sz]e\s+for\s+any\s+inconvenience\b", "", "ban"),
    (r"\byour\s+(?:satisfaction|privacy)\s+is\s+our\s+top\s+priority\b", "", "ban"),
    (r"\bthank\s+you\s+for\s+your\s+patience\s+and\s+understanding\b", "thanks for waiting", "cap"),
    (r"\bdo\s+not\s+hesitate\s+to\s+(?:contact|reach\s+out|ask)\b", "contact, ask", "ban"),
    (r"\benclosed\s+(?:herewith|please\s+find)\b", "attached", "ban"),
    (r"\bpursuant\s+to\b", "under", "cap"),
    (r"\bthanking\s+you\s+in\s+advance\b", "thanks", "ban"),
    (r"\b(?:revert|return|refer|reply)\s+back\b", "revert, return, reply", "ban"),
    (r"\brepeat\s+(?:again|the\s+same)\b", "repeat", "ban"),
    (r"\b(?:collaborate|combine|merge|integrate|cooperate)\s+together\b", "collaborate, combine, merge", "ban"),
    (r"\bexact\s+same\b", "same", "cap"),
    (r"\bvarious\s+different\b", "various, different", "ban"),
    (r"\bunexpected\s+surprise\b", "surprise", "ban"),
    (r"\badvance\s+(?:planning|warning|notice|reservations?)\b", "planning, warning, notice", "cap"),
    (r"\bfuture\s+plans?\b", "plans", "cap"),
    (r"\b(?:completely|entirely)\s+eliminate\b", "eliminate", "cap"),
    (r"\babsolutely\s+(?:essential|necessary)\b", "essential, necessary", "cap"),
    (r"\b(?:sufficient|adequate)\s+enough\b", "sufficient, enough", "ban"),
    (r"\bconsensus\s+of\s+opinion\b", "consensus", "ban"),
    (r"\b(?:free\s+gift|added\s+bonus)\b", "gift, bonus", "cap"),
    (r"\b(?:rectangular|round|circular)\s+in\s+shape\b", "rectangular, round", "ban"),
    (r"\bthe\s+reason\s+why\b[^.?!]{1,60}\bis\s+(?:because|that)\b", "because", "ban"),
    (r"\b(?:i\s+would\s+argue\s+that|so\s+to\s+speak|to\s+a\s+certain\s+degree)\b", "", "cap"),
    (r"\b(?:very|more|most)\s+unique\b", "unique", "ban"),
    (r"\bseamlessly\b", "", "cap"),
    (r"\bmeticulously\b", "", "ban"),
    (r"\bleverag(?:e|es|ed|ing)\b", "use", "cap"),
    (r"\badditionally,\s", "also", "cap"),
    (r"\b(?:furthermore|moreover),(?=\s|$)", "also", "cap"),
    (r"\bfoster(?:s|ed|ing)?\s+(?:collaboration|innovation|community|growth|trust)\b", "build, encourage", "cap"),
]
# A phrase written with a straight apostrophe also matches the curly one (today's, today’s).
PHRASES = [(rx.replace("'", "['’]"), plain, kind) for rx, plain, kind in PHRASES]

# Keep the examples with the skill so --test-rule works outside the repository.
EXAMPLES = {
    "contrast": {
        "hit": [
            "It is not just an app, it is a guide.",
            "Not artificial disguise, but honest assistance.",
            "Honest assistance, not artificial disguise.",
            "Use the app password, not your account password.",
            "Orbit doesn't just deploy your app; it monitors it too.",
            "This doesn't mean you lose your data. It means it moves to the cloud.",
            "Not because it's hard. Because nobody has time.",
            "The question isn't whether it's fast. It's whether it's reliable.",
            "The app stops being a viewer and starts being an editor."
        ],
        "miss": [
            "Open Settings to turn on alerts.",
            "The app does not store your password.",
            "Use the app password, not the account password, when prompted.",
            "If the app is not open, it is safe to update.",
            "If you do not see the file, it's in the Trash.",
            "We didn't lose the backups; we rotated the keys.",
            "Just tap Save."
        ]
    },
    "negation list": {
        "hit": [
            "No ads, no tracking, no fuss.",
            "No ads, no tracking.",
            "No detector promises. No invented details.",
            "No one-time fees. No subscriptions.",
            "Try it today. No setup. No hidden fees.",
            "Not a library. Not a framework. A compiler."
        ],
        "miss": [
            "The app shows no ads.",
            "No ads. You pay no fees.",
            "No one called. No one answered.",
            "No files found. No changes made.",
            "No ads. Your data stays local. No tracking.",
            "No files were moved. No changes were saved.",
            "Do not delete the folder, and do not rename it."
        ]
    },
    "short negative tail": {
        "hit": [
            "The options come from the selected item, no guessing.",
            "We pick the folder, no extra steps."
        ],
        "miss": [
            "No ads, no tracking.",
            "We show no ads, no pop-ups.",
            "The app shows no ads.",
            "If you cancel, no refunds.",
            "If sync fails, no files are deleted.",
            "Just press Save, no matter what.",
            "The app picks the folder, no matter which file you open."
        ]
    },
    "trailing pile-on": {
        "hit": [
            "Reports update every hour, ensuring you never miss a change.",
            "The calendar syncs, making it easier than ever to plan a trip.",
            "Sync connects your devices, allowing you to work anywhere.",
            "Backups run silently, highlighting our focus on safety."
        ],
        "miss": [
            "Reports update every hour.",
            "Finding duplicates is easier than ever.",
            "The tool, running on macOS 14, saves backups locally.",
            "Before exporting, review the folder list."
        ]
    },
    "colon reveal": {
        "hit": [
            "The best part: sync works offline.",
            "One word: speed.",
            "Here's the catch: free accounts keep 30 days of history."
        ],
        "miss": [
            "Note: sync runs every hour.",
            "Engines by language: Google and Bing.",
            "Next step: choose a folder."
        ]
    },
    "tidy closer": {
        "hit": [
            "Sync stays free. Let that sink in.",
            "One click saves both files. That is the real win.",
            "Here is why that matters.",
            "Here’s why this matters.",
            "That is why it matters.",
            "That is the beauty of sync.",
            "And that is okay.",
            "Note-taking, reimagined.",
            "The export finishes in two seconds. That's the real win.",
            "Works on Mac and iPad, and much more!",
            "Search, redefined.",
            "It just works. Period."
        ],
        "miss": [
            "Period",
            "That is the real window size.",
            "That is the real win condition for this level.",
            "That is the power of two closest to the input.",
            "Here is why that request failed.",
            "Here is why this matters to the parser.",
            "The editor supports note-taking.",
            "The trial period lasts 14 days.",
            "This change matters because it cuts memory use in half.",
            "You get much more control over folder names."
        ]
    },
    "unasked objection": {
        "hit": [
            "I'm not saying documentation does not matter.",
            "I’m not saying you should skip the tests.",
            "I am not saying that the cache is useless.",
            "I'm not saying backups are useless.",
            "A tempting approach would be to restart the service."
        ],
        "miss": [
            "I'm not saving your password.",
            "I'm not saying anything until the tests finish.",
            "I'm not saying the password out loud.",
            "The log is not saying that sync failed.",
            "One approach would be to restart the service.",
            "Restart the service if the queue stops."
        ]
    },
    "unnamed source": {
        "hit": [
            "Experts believe short breaks improve focus.",
            "Experts recommend a break every hour.",
            "Take a break. Studies show that rest helps."
        ],
        "miss": [
            "The lab's experts believe the sample is too small.",
            "Both studies show a drop in errors.",
            "Studies show up in order of publication.",
            "Studies show that errors fell [12].",
            "Studies show a decline in errors (Chen, 2024).",
            "Studies by the city council show a rise in traffic."
        ]
    },
    "double hedge": {
        "hit": [
            "The change may potentially reduce memory use."
        ],
        "miss": [
            "The change may reduce memory use.",
            "Check potentially unsafe files."
        ]
    },
    "dodging is and has": {
        "hit": [
            "This CLI serves as the main entrypoint.",
            "The editor boasts over 50 templates.",
            "The new design features larger buttons."
        ],
        "miss": [
            "This CLI is the main entrypoint.",
            "New features ship in version 2.4.",
            "See Features below for the full list."
        ]
    },
    "abstract subject": {
        "hit": [
            "The app allows you to share folders.",
            "This setting lets users export CSV files.",
            "The data tells us which screen loads slowest."
        ],
        "miss": [
            "You can share folders.",
            "Export CSV files from Settings.",
            "The table shows response times in milliseconds."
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
            "I’d be happy to explain the settings.",
            "No problem! Run the command once."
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
            "Simply drag the file here.",
            "Sync is significantly faster now.",
            "Importantly, keys stay on your device."
        ],
        "miss": [
            "Tap Save.",
            "The export is fast.",
            "Drag the file here.",
            "It doesn't just save files.",
            "Note what is most importantly missing."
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
    "starts with so": {
        "hit": [
            "So let's look at how backups work.",
            "Tests finished. So, here is the summary."
        ],
        "miss": [
            "So that backups stay small, old logs rotate out.",
            "So far, sync runs every hour.",
            "So does the JSON report."
        ]
    },
    "repeated word": {
        "hit": [
            "Open the the folder before saving.",
            "Send the log to to support.",
            "Save and and close the tab."
        ],
        "miss": [
            "She knew that that approach worked.",
            "Before the update, they had had two crashes.",
            "Turn it on on startup."
        ]
    },
    "stock phrase": {
        "hit": [
            "Tap Save in order to keep your changes.",
            "We're thrilled to announce offline search.",
            "We’re excited to announce shared lists.",
            "We are excited to unveil the new editor.",
            "We apologize for any inconvenience.",
            "We sincerely apologize for any inconvenience this may have caused.",
            "Your satisfaction is our top priority.",
            "Your privacy is our top priority.",
            "I hope this email finds you well.",
            "I wanted to reach out about the invoice.",
            "I wanted to reach out to ask about next week.",
            "Dear valued customer,",
            "Dear user,",
            "Please be informed that the trial ends on Friday.",
            "Thank you for your patience and understanding.",
            "We reply in a timely manner.",
            "As previously mentioned, the trial lasts a week.",
            "Let's be honest, nobody reads a long form.",
            "We'll be honest: the old design was slow.",
            "To ensure the best experience, update today.",
            "This underscores our commitment to speed.",
            "Designed with you in mind.",
            "Furthermore, exports now include dates.",
            "Moreover, you can print labels.",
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
            "A state-of-the-art editor.",
            "Here's the thing: sync stops when the battery drops below 10%.",
            "Let me be clear, backups stay local.",
            "Make no mistake, speed counts here.",
            "We need to double down on test coverage.",
            "This is low-hanging fruit for the next release.",
            "Please be advised that maintenance starts at 02:00 UTC.",
            "Do not hesitate to contact support.",
            "Revert back to the previous config if it fails.",
            "Let's collaborate together on the release notes.",
            "Both exported lists have the exact same dates.",
            "This field is absolutely essential for signing in.",
            "The reason why sync stopped is because the token expired.",
            "The backup feature is very unique in this price tier.",
            "Notes sync seamlessly across three Macs.",
            "Every screen was meticulously tested on iOS 18.",
            "Leverage the existing cache instead of refetching.",
            "Additionally, exports now preserve tags.",
            "New widgets foster collaboration across shared projects.",
            "To be honest, the old importer was slow.",
            "The uncomfortable truth is most teams skip backups.",
            "At its core, this app stores plain Markdown files.",
            "It turns out the cache expires after an hour.",
            "Let us do a deep dive into the sync queue.",
            "We will circle back to billing next week.",
            "Keep the whole team on the same page.",
            "Take a step back before renaming those keys.",
            "We need to think outside the box on storage.",
            "Turning on two-factor login is a no-brainer.",
            "Moving forward, exports use UTF-8.",
            "For all intents and purposes, the files stay identical.",
            "Several bugs surfaced during the course of testing.",
            "Errors appeared subsequent to the upgrade.",
            "Write us with regard to billing changes.",
            "We are pleased to announce faster search.",
            "Enclosed please find the invoice.",
            "Access ends pursuant to the trial limit.",
            "Thanking you in advance for your reply.",
            "Do not repeat the same warning twice.",
            "Try various different layouts first.",
            "An unexpected surprise after updating.",
            "Make advance planning for the migration.",
            "Check our future plans for sync.",
            "This update will completely eliminate duplicates.",
            "Sufficient enough space remains on disk.",
            "There is a consensus of opinion among reviewers.",
            "Every plan includes a free gift.",
            "The icon is rectangular in shape.",
            "I would argue that dark mode saves battery."
        ],
        "miss": [
            "Tap Save to keep your changes.",
            "We're excited to meet the new maintainers.",
            "We announce the winners on Friday.",
            "We apologize for sending two invoices.",
            "Sorry, we charged you twice.",
            "Rate your satisfaction with the repair.",
            "Your privacy settings apply to both devices.",
            "I hope this email answers your question.",
            "I wanted to reach out and touch the screen.",
            "I wanted to reach out to catch the ball.",
            "Reach out to support for a refund.",
            "Dear Maya,",
            "Please note the date on the receipt.",
            "Please note that the doors close at six.",
            "Please note that tickets are checked at the gate.",
            "Report lost keys in a timely manner.",
            "Thank you for waiting.",
            "The timer helps us send timely reminders.",
            "The file mentioned above contains the dates.",
            "Let's be honest with each other.",
            "To ensure the backup finishes, leave the lid open.",
            "This setting changes the contrast.",
            "We designed a keyboard with larger keys.",
            "The index lists the word moreover.",
            "The report also includes totals.",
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
            "The team tested every edge of the editor.",
            "Contact support if the upload fails.",
            "Return to the previous version from Settings.",
            "Sync stopped because the token expired.",
            "Exports also preserve tags."
        ]
    }
}
