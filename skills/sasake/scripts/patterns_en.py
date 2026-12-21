"""English sentence shapes and stock phrases for check.py --scan (references/sentences.md)."""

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

# (regex, label, kind): kind "ban" warns even once, "cap" only when a second mark is in the same paragraph.
SHAPES = [
    (r"\bnot (just|only|merely)\b|\b(isn't|is not|not)\b[^.?!,]{0,60},\s*(but|it's|it is)\b", "contrast", "ban"),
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
    (r"\w[^*\n]*\*\*(?-i:[a-z])[^*\n]*\*\*[^*\n]*\*\*(?-i:[a-z])[^*\n]*\*\*", "decorative bold", "ban"),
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
