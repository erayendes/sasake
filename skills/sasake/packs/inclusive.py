"""Words that leave people out, in English and Turkish product text. Off unless the project adds it.

The idea of a word list for this comes from alex (https://github.com/get-alex/alex, MIT).
Every entry and every reason below is our own; no list was copied.

What we left out on purpose, because the technical or ordinary meaning has no common replacement
or the word is not exclusionary in context:
- "master" on its own (master branch, master password, master key, master's degree, master a skill).
  A text that names a real branch must keep its real name. Only the master/slave pair is flagged.
- "blind", "dummy variable", "black hat", "white hat": fixed terms with no swap that keeps the meaning.
- "postman", "mailman": also product names (Postman, GNU Mailman).
- Turkish "sakat": "sakat oyuncu" and "sakatlık" mean an injured player and an injury.
- Turkish "kadın doktoru": it means a gynecologist, not a woman doctor.
- Turkish "kör", "sağır": "kör nokta" is a fixed term, and Deaf people use "sağır" for themselves.
"""

LANG = "any"
KINDS = None
DEFAULT = False
DESCRIPTION = "Flags words that exclude people or assume a gender, with a plain neutral word to use instead."

SHAPES = []

# (regex, plain alternative, level). The loader matches PHRASES case-insensitively.
# "ban" marks the word even once: the neutral word means the same and is common.
# "cap" marks it only next to another mark: the swap depends on the sentence, or the neutral word is less common.
PHRASES = [
    # English: lists and roles named after colors or slavery.
    # Allow and block say what the list does; white and black only say good and bad.
    (r"\bwhite[- ]?list(?:s|ed|ing)?\b", "allowlist", "ban"),
    (r"\bblack[- ]?list(?:s|ed|ing)?\b", "blocklist", "ban"),
    # A slave is a person owned by another; a database or device that copies another is a replica.
    (r"\b(?:master[\s/-]+(?:and\s+)?)?slaves?\b", "primary/replica, secondary", "ban"),
    # English: words that make men the default person.
    (r"\bman[- ]?power\b", "staff, people", "ban"),
    (r"\bman[- ]?hours?\b", "person-hours, work hours", "ban"),
    (r"\bmankind\b", "people, humanity", "ban"),
    (r"\bman-made\b", "artificial, synthetic", "cap"),
    (r"\bchair(?:man|men)\b", "chair", "ban"),
    (r"\bspokes(?:man|men)\b", "spokesperson", "ban"),
    (r"\bsales(?:man|men)\b", "salesperson, sales rep", "ban"),
    (r"\bfire(?:man|men)\b", "firefighter", "ban"),
    (r"\bpolice(?:man|men)\b", "police officer", "ban"),
    (r"\bbusiness(?:man|men)\b", "business owner, business people", "cap"),
    (r"\bguys\b", "everyone, you all", "cap"),
    (r"\bladies and gentlemen\b", "everyone", "cap"),
    (r"\b(?:he\s*/\s*she|she\s*/\s*he|s/he|he or she|she or he|his\s*/\s*her|his or her|him\s*/\s*her|him or her)\b",
     "they, their, them", "cap"),
    # English: words that use a disability as an insult or describe people only by it.
    (r"\bsanity[- ]check(?:s|ed|ing)?\b", "quick check", "ban"),
    (r"\bcrippl(?:e|es|ed|ing)\b", "break, slow down, block", "cap"),
    (r"\bhandicapped\b", "disabled, accessible", "ban"),
    (r"\bwheelchair[- ]bound\b|\bconfined to a wheelchair\b", "uses a wheelchair", "ban"),
    (r"\b(?:crazy|insane)\b", "surprising, very", "cap"),
    (r"\bdummy (?:data|text|values?|users?|accounts?|content)\b", "sample, placeholder", "cap"),
    # English: words from rules that kept people out.
    # Only the rule sense; "my grandfather" stays.
    (r"\bgrandfather(?:ed|ing)\b|\bgrandfather clause\b", "exempt, kept on the old plan", "cap"),

    # Turkish. [iİ] and [ıI] spell out the Turkish dotted and dotless i, which case folding does not pair.
    # "Bayan" in place of "kadın" treats the word "kadın" as impolite. A title before a name (Bayan Kaya) stays.
    (r"\bbayan(?:lar\w*|\s+(?-i:[a-zçğıöşü])\w*)", "kadın, kadınlar", "ban"),
    # "Özürlü" calls the person defective; "engelli" is the word in law and in common use.
    (r"\bözürlü\w*", "engelli", "ban"),
    # Job and role names built on "adam" where a neutral form is in common use.
    (r"\bbilim\s+adam\w*", "bilim insanı", "ban"),
    (r"\b[iİ]ş\s*adam\w*", "iş insanı", "cap"),
    # The English "hostess" is left to the reader.
    (r"\bhostes(?!s)\w*", "kabin memuru", "ban"),
    (r"\badam\s*[/-]\s*(?:gün|saat|ay)\w*|\badam\s+başı\w*", "kişi/gün, kişi başı", "ban"),
    (r"\bzenci\w*", "siyahi", "ban"),
    # The same color pairs as allowlist and blocklist.
    (r"\bbeyaz\s+liste\w*", "izin listesi", "cap"),
    (r"\bkara\s+liste\w*", "engel listesi", "cap"),
]

EXAMPLES = {
    # One hit per PHRASES entry, then misses that must stay clean (technical uses, names, titles).
    "stock phrase": {
        "hit": [
            'Add the IP to the whitelist.',
            'Emails on the blacklist bounce.',
            'Each slave node copies the primary.',
            'We doubled our manpower.',
            'It took 40 man-hours.',
            'A tool for all mankind.',
            'Man-made fibers.',
            'The chairman spoke.',
            'A spokesman said so.',
            'Ask a salesman.',
            'Call a fireman.',
            'A policeman came.',
            'For the busy businessman.',
            'Hey guys, welcome!',
            'Ladies and gentlemen, welcome.',
            'Each user sets his or her name.',
            'Run a sanity check first.',
            'The bug crippled sync.',
            'Handicapped parking.',
            'She is wheelchair-bound.',
            'Crazy fast sync.',
            'Fill it with dummy data.',
            'Old users are grandfathered in.',
            'Bayanlar için yeni bölüm.',
            'Özürlü kullanıcılar.',
            'Bilim adamları söylüyor.',
            'İşadamları için.',
            'Hostesler yardımcı olur.',
            'Proje 30 adam/gün sürdü.',
            'Zenci müzisyenler.',
            'Beyaz listeye ekleyin.',
            'Kara listeye alındı.',
            'Bayan çalışanlarımız.',
            'İŞ ADAMLARI',
            'He/she can sign in.',
            'Run sanity-checking.',
            'adam başına 3 saat',
        ],
        "miss": [
            'Merge your changes into the master branch.',
            'Set a master password to lock the vault.',
            'Master the basics in a day.',
            'Bayan Kaya siparişinizi onayladı.',
            'Kadın doktoru randevunuzu iptal etti.',
            'Sakatlık nedeniyle maçta yoktu.',
            'My grandfather built this table.',
            'Slavery ended in 1865.',
            'Ask the guy at the desk.',
            'Hostess cupcakes.',
            'Import a Postman collection.',
            'The human resources team.',
            'Engelli kullanıcılar için ekran okuyucu desteği.',
            'Kadınlar ve erkekler için.',
            'Bilim insanları söylüyor.',
            'Adam gibi bir uygulama.',
            'Mandatory fields.',
            'A chair for the meeting.',
            'Command line.',
            'Germany and Romania.',
            'Listen to the white noise.',
        ],
    },
}
