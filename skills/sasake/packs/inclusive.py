"""Words that leave people out, in English and Turkish product text. Off unless the project adds it.

The idea of a word list for this comes from alex (https://github.com/get-alex/alex, MIT).
Every entry and every reason below is our own; no list was copied.

What we left out on purpose, because the technical or ordinary meaning has no common replacement
or the word is not exclusionary in context:
- "master" on its own (master branch, master password, master key, master's degree, master a skill).
  A text that names a real branch must keep its real name. Only the master/slave pair is flagged.
- "blind", "dummy variable", "black hat", "white hat": fixed terms with no swap that keeps the meaning.
- "postman", "mailman": also product names (Postman, GNU Mailman).
- "mute", "abort", "kill": normal controls for sound, dialogs and OS processes.
- Standalone "he", "his", "him": often refers to a named person (Mark updated his profile);
  only generic role phrases such as "each user ... his" or "he and she" pairs are marked.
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
    (r"\b(?:he\s*/\s*she|she\s*/\s*he|s/he|he (?:or|and) she|she (?:or|and) he|his\s*/\s*her|his or her|him\s*/\s*her|him or her)\b",
     "they, their, them", "cap"),
    (r"\b(?:the|each|every|a|any)\s+(?:user|customer|member|reader|writer|developer|employee|student|owner|person)\b[^.?!]{0,45}\b(?:he|his|him|himself)\b",
     "they, their, them", "cap"),
    (r"\bgarbage\s*m[ae]n\b", "garbage collector, sanitation worker", "ban"),
    (r"\blandlord(?:s)?\b", "owner, proprietor, host", "cap"),
    (r"\bdelivery\s*m[ae]n\b", "courier, delivery driver", "ban"),
    (r"\b(?:repair|handy)\s*m[ae]n\b", "technician, maintenance worker", "ban"),
    (r"\bcamera\s*m[ae]n\b", "camera operator", "ban"),
    (r"\banchor\s*(?:m[ae]n|wom[ae]n)\b", "anchor, news anchor", "ban"),
    (r"\bcongress\s*(?:m[ae]n|wom[ae]n)\b", "member of Congress, representative", "ban"),
    (r"\b(?:stewardess(?:es)?|air\s+hostess(?:es)?)\b", "flight attendant", "ban"),
    (r"\bwaitress(?:es)?\b", "server", "cap"),
    (r"\bmiddlem[ae]n\b", "intermediary, broker", "cap"),
    (r"\b(?:work|crafts)m[ae]n\b", "worker, artisan", "cap"),
    (r"\bfreshm[ae]n\b", "first-year student, newcomer", "cap"),
    (r"\blaym[ae]n(?:['’]s)?\b", "non-specialist, everyday", "cap"),
    (r"\bcleaning\s+(?:lady|ladies|wom[ae]n|m[ae]n)\b", "cleaner", "ban"),
    (r"\b(?:act|take\s+it|fight|cry)\s+like\s+a\s+man\b|\bman\s+up\b|\bman-to-man\b", "bravely, directly", "ban"),
    (r"\bladylike\b", "polite, courteous", "ban"),
    (r"\bman\s+and\s+wife\b|\bhousewi(?:fe|ves)\b|\b(?:brother|sister)hood\b", "couple, homemaker, community", "cap"),
    # English: words that use a disability as an insult or describe people only by it.
    (r"\bsanity[- ]check(?:s|ed|ing)?\b", "quick check", "ban"),
    (r"\bcrippl(?:e|es|ed|ing)\b", "break, slow down, block", "cap"),
    (r"\bhandicapped\b", "disabled, accessible", "ban"),
    (r"\bwheelchair[- ]bound\b|\bconfined to a wheelchair\b", "uses a wheelchair", "ban"),
    (r"\blearning\s+disabled\b", "person with a learning disability", "ban"),
    (r"\b(?:mentally\s+)?retarded\b", "", "ban"),
    (r"\btone[- ]?deaf\b", "insensitive, out of touch", "cap"),
    (r"\blame\b", "weak, unconvincing", "cap"),
    (r"\bspecial\s+needs\b", "disabled, needs support", "cap"),
    (r"\b(?:suffers?|suffering)\s+from\s+(?:autism|depression|anxiety|adhd|dyslexia|blindness|deafness|a\s+disability)\b|\bconfined\s+to\s+bed\b",
     "has, lives with", "cap"),
    (r"\bblindly\b", "without checking", "cap"),
    (r"\b(?:crazy|insane)\b", "surprising, very", "cap"),
    (r"\b(?:obviously|everyone\s+knows|it['’]s\s+obvious\s+that)\b", "", "cap"),
    (r"\bdummy (?:data|text|values?|users?|accounts?|content)\b", "sample, placeholder", "cap"),
    # English: words from rules that kept people out.
    # Only the rule sense; "my grandfather" stays.
    (r"\bgrandfather(?:ed|ing)\b|\bgrandfather clause\b", "exempt, kept on the old plan", "cap"),

    # Turkish. [iİ] and [ıI] spell out the Turkish dotted and dotless i, which case folding does not pair.
    # "Bayan" in place of "kadın" treats the word "kadın" as impolite. A title before a name (Bayan Kaya) stays.
    (r"\bbayan(?:lar\w*|\s+(?:(?-i:[a-zçğıöşü])\w*|(?:kuaför|çalışan|eleman|garson|arkadaş|sekreter|müşteri|üye)\w*))\b",
     "kadın, kadınlar", "ban"),
    # "Özürlü" calls the person defective; "engelli" is the word in law and in common use.
    (r"\bözürlü\w*", "engelli", "ban"),
    (r"\bgeri\s*zek[aâ]l[ıi]\w*", "", "ban"),
    (r"\baptalca\b", "yanlış, gereksiz", "cap"),
    # Job and role names built on "adam" where a neutral form is in common use.
    (r"\bbilim\s+adam\w*", "bilim insanı", "ban"),
    (r"\b[iİ]ş\s*adam\w*", "iş insanı", "cap"),
    (r"\b(?:devlet|siyaset)\s+adam\w*", "devlet insanı, siyasetçi", "cap"),
    (r"\bdin\s+adam\w*", "din görevlisi", "cap"),
    (r"\binsanoğlu\w*", "insanlık, insanlar", "cap"),
    (r"\b(?:herkes\s+bilir|apaçık\s+ortada)\b", "", "cap"),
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
            'Each user sets his own theme.',
            'Ask the garbageman to clear the bin.',
            'The landlord raised the rent.',
            'Wait for the deliveryman outside.',
            'Call a repairman to check the lock.',
            'The cameraman filmed the demo.',
            'A news anchorman read the note.',
            'Contact your congressman today.',
            'Ask the stewardess for water.',
            'Tip the waitress after dinner.',
            'Cut out the middleman.',
            'A skilled craftsman built this.',
            'Guides for college freshmen.',
            'Explain it in layman’s terms.',
            'The cleaning lady comes at five.',
            'Stop making excuses and man up.',
            'Keep the tone polite and ladylike.',
            'A housewife runs the schedule.',
            'Classes for learning disabled teens.',
            'Stop using tone-deaf slogans.',
            'That is a lame excuse.',
            'Programs for special needs kids.',
            'People suffering from anxiety.',
            'Do not copy settings blindly.',
            'Obviously, every team wants speed.',
            'İnsanoğlu yüzyıllardır yazar.',
            'Devlet adamları toplantıya katıldı.',
            'Din adamları açıklama yaptı.',
            'Bu yaptığın gerçekten aptalca.',
            'Herkes bilir ki bu ayar yavaşlar.',
            'Bayan Çalışan listesini açın.',
            'Do not call a bug retarded in issue reports.',
            'Bu uyarıya gerizekalıca bir tepki verdi.',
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
            'Mark updated his profile.',
            'The mute button sits next to the volume slider.',
            'Kill the stalled background worker.',
            'Abort the upload if you lose signal.',
            'A blind spot on the map.',
            'Everyone saw the changelog yesterday.',
        ],
    },
}
