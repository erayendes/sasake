"""Sentence patterns, stock phrases and TDK spelling rules in Turkish."""

from __future__ import annotations

import re

LANG = "tr"
KINDS = None
DEFAULT = True
DESCRIPTION = "Flag common Turkish sentence patterns, stock phrases and unambiguous TDK spelling errors."

_START = r"(?:^|(?<=[.!?:]\s))"
_END = r"(?=[.!?…]|\s*$)"
_YOK_ITEM = r"(?:\w[\w'’-]*\s+){1,2}yok"
_COMMA_CONJ = r"(?:ve|veya|yahut|ama|fakat|lakin|ya\s+da)"
_BUZZ = r"(?:hızlı|güçlü|kolay|güvenli|sezgisel|yenilikçi|akıllı|esnek|modern|şık|pratik)"
# A reported clause ends in -dığını, -eceğini, etc. Stop at punctuation, including citations.
_REPORTED_CLAIM = r"[^.!?…,:;()\[\]\n]{1,120}(?:[dt][ıiuü]|[ae]c[ae])ğ[ıiuü]n[ıiuü]"

_DE_PRONOUNS = {
    "ben": "1s", "sen": "2s", "biz": "1p", "hepimiz": "1p", "ikimiz": "1p",
    "üçümüz": "1p", "siz": "2p", "hepiniz": "2p", "ikiniz": "2p", "onlar": "3p",
}
_DE_FINITE = {
    "1s": re.compile(r"^[a-zçğıöşü]{2,}(?:[dt][ıiuü]m|[ıiuü]yorum|[ae]c[ae]ğ[ıi]m|[ıiuü]r[ıi]m|[ae]r[ıi]m|m[ıiuü]ş[ıi]m|m[ae]l[ıi]y[ıi]m|y[ıiuü]m)$"),
    "2s": re.compile(
        r"^(?!(?:ol|dur|kal|gel|git|yap|et|ver|al|bak|tut|otur|yat|bekle)s[ıiuü]n$)"
        r"[a-zçğıöşü]{2,}(?:[dt][ıiuü]n|[ıiuü]yorsun|[ae]c[ae]ks[ıi]n|[ae]rs[ıi]n|[ıiuü]rs[ıi]n|m[ıiuü]şs[ıiuü]n|[ae]bilirsin|s[ıiuü]n)$"
    ),
    "1p": re.compile(r"^[a-zçğıöşü]{2,}(?:[dt][ıiuü]k|[ıiuü]yoruz|[ae]c[ae]ğ[ıi]z|m[ıiuü]ş[ıi]z|m[ae]l[ıi]y[ıi]z|y[ıiuü]z|[ae]l[ıi]m|[ae]biliriz)$"),
    "2p": re.compile(r"^[a-zçğıöşü]{2,}(?:[dt][ıiuü]n[ıiuü]z|[ıiuü]yorsunuz|[ae]c[ae]ks[ıi]n[ıiuü]z|m[ıiuü]şs[ıiuü]n[ıiuü]z|m[ae]l[ıi]s[ıi]n[ıiuü]z|[ae]bilirsiniz|s[ıiuü]n[ıiuü]z|s[ae]n[ıi]z)$"),
    "3p": re.compile(r"^[a-zçğıöşü]{2,}(?:[dt][ıiuü]|[ıiuü]yor|[ae]c[ae]k|m[ıiuü]ş|[ae]r|[ıiuü]r|m[ae]l[ıi]|[ae]bilir|m[ae]z)l[ae]r(?:d[ıiuü]r?)?$"),
    "3s": re.compile(r"^[a-zçğıöşü]{2,}(?:[dt][ıiuü]|[ıiuü]yor|[ae]c[ae]k|m[ıiuü]ş|[ae]r|[ıiuü]r|m[ae]l[ıi]|[ae]bilir|m[ae]z)(?:d[ıiuü]r?)?$"),
}
_DE_PLACE = ("kal", "otur", "yaşa", "dur", "tut", "sakla", "bırak", "bulun", "toplan", "buluş", "konakla", "yat", "uyu", "ağırla")
_DE_PLACE_3P = _DE_PLACE + ("ol", "gör", "rastla", "başla", "yer")
_DE_PRED = frozenset(("var", "yok", "vardı", "yoktu", "varsa", "değil", "değildi", "değildir"))
_DE_AFTER = _DE_PRED | frozenset(("çok", "az", "kalmadı"))
_DE_CONJ = frozenset(("ve", "ama", "fakat", "ancak", "çünkü", "ki", "ise", "veya", "yoksa", "ya", "hem", "ile", "de", "da"))
_DE_SUBORD = re.compile(r"(?:[dt][ıiuü]ğ|[dt][ıiuü]k(?:l[ae]r)?[ıi]|[ae]c[ae][ğk]|m[ae]s[ıi]|[ıiuü]p$|ken$|[ae]r[ae]k$|[ıiuü]nc[ae]$|yor$|[ae]n$)")
_DE_IMP_2S = frozenset(("gel", "bak", "gör", "dene", "söyle", "katıl", "sor", "anlat", "izle", "dinle", "otur", "koş", "başla", "bekle", "düşün", "kalk"))
_DE_IMP_2P = re.compile(r"^(?:gel|bak|gör|dene|söyle|katıl|sor|anlat|izle|dinle|otur|koş|başla|bekle|düşün|kalk|yap|aç|seç|yaz|oku)y?[ıiuü]n(?:[ıiuü]z)?$")
_DE_CLAUSE = re.compile(r"[,;:.!?…()\"“”]|\n[ \t]*(?:\n|[-*+>#|]|[0-9]+[.)])")
_DE_OPENERS = frozenset(("umarım", "belki", "sanırım", "galiba", "herhalde"))
_DE_TOKEN_RE = re.compile(r"(?<![\w'’_-])(ben|sen|biz|siz|hepimiz|ikimiz|üçümüz|hepiniz|ikiniz|onlar)d([ae])(?![\w'’_-])")
_TR_WORD_RE = re.compile(r"[a-zçğıöşü]+")

_KI_STEM_ENDINGS = frozenset((
    "madde", "cadde", "kaide", "müjde", "perde", "sade", "vade", "belde", "gövde", "ifade", "irade",
    "iade", "elde", "nerede", "nerde", "gıda", "moda", "veda", "sevda", "oda", "fayda", "hata", "nota",
    "rota", "kıta", "nokta", "hasta", "posta", "usta", "pasta", "tahta", "hafta", "liste", "beste",
    "gazete", "site", "kalite", "kapasite", "ünite", "komite", "aktivite", "öte", "nite", "elbette",
    "adeta", "hatta", "cunta", "buda",
))
_KI_RESULT_FRAME = re.compile(r"\b(?:öyle|böyle|şöyle|o\s+kadar|bu\s+kadar|öylesine|ne|kim|nerede)\b[^.!?\n]{0,50}$")
_KI_APART_FIXED = re.compile(r"\b(?:oysa|h?[aâ]lbu|madem|meğer)\s+ki\b|\b(?:bugün|dün|şimdi|yarın|akşam|sabah)\s+ki\b")
_KI_APART_LOC = re.compile(r"(?<![\w'’])([\wçğıöşü]+(?:['’](?:da|de|ta|te)|da|de|ta|te))\s+ki\s+(?!de\b|da\b|m[ıiuü]\b)\w+", re.I)

_PAST_MI_STEMS = (
    r"(?:gel|git|kal|ol|yap|et|bit|ver|al|bul|bak|gör|duy|bil|seç|aç|kapat|sil|ekle|kur|başla|"
    r"dön|çık|gir|yaz|oku|çalış|değiş|düzel|tamamlan|kaydol|yüklen|gönderil|silin|kesil|unut|anla|başar|"
    r"geç|kaç|dur|yat|kalk|otur|in|bin|at|tut|sat|çek|bas|kes|kır|yık|yak|dök|say|sor)"
)
_MI_EXTRA_RE = re.compile(
    r"\b[a-zçğıöşü]+(?:m[ae]z|[dt](?:[ıi]n|[ıi]k|[uü]n|[uü]k))m[ıiuü](?:y[ıiuü][mz]|s[ıiuü]n(?:[ıiuü]z)?|d[ıiuü]r|lar|ler)?\b"
    # The accusative of a loanword looks the same: "alarmı", "platformu".
    r"|\b(?!(?:yirmi|mermi)\b|(?:\w*form|\w*(?:[oa]|er)term|term|(?:epi|hipo|taksi)derm|alarm|norm|şarm|farm|sperm)[ıiuü])[a-zçğıöşü]{2,}[aeıioöuü]rm[ıiuü]"
    r"(?:s[ıiuü]n(?:[ıiuü]z)?|y[ıiuü][mz]|d[ıiuü]r)?\b"
    r"|\b" + _PAST_MI_STEMS + r"[dt][ıiuü]m[ıiuü]\s*\?|\b[a-zçğıöşü]{3,}l[ae]rm[ıiuü]\s*\?"
)
_MI_WORD_RE = re.compile(
    r"(?<![\w'’_-])([a-zçğıöşü]{2,})\s+(m[ıiuü](?:y[ıiuü][mz]|s[ıiuü]n(?:[ıiuü]z)?|yd[ıiuü]|ym[ıiuü]ş|d[ıiuü]r)?)(?![\w'’_-])"
)
_MI_FRONT_LOANS = frozenset((
    "saat", "hal", "kalp", "rol", "gol", "alkol", "petrol", "sembol", "kontrol", "protokol",
    "meşgul", "mahsul", "usul", "hayal", "ihtimal", "kabul", "dikkat", "hakikat", "makul",
    "final", "normal", "ideal", "global", "total", "lokal", "moral", "sosyal", "orijinal", "dijital",
))
_FOREIGN_HINT_RE = re.compile(r"[wxq]|th|[cs]h|ck|qu|oo|ee|ea|ou")

_NUM_ONES = ("sıfır", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz")
_NUM_TENS = ("", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan")
_TECH_PHONETIC_RE = re.compile(
    r"\b(?:cache'(?:ı|de|dan)|queue'(?:ya|da|yı|dan)|React'(?:ı|da|dan)|Node\.js'(?:ı|da|dan)|"
    r"GitHub'(?:de|den|i|e)|Google'(?:de|den|i|e)|JSON'(?:i|de|den))\b"
)
_NUM_SUFFIX_RE = re.compile(r"(?<![\w.,$€£₺¥~])(\d+(?:[.,]\d+)?)(['’])([dt][ae]n?)(?![\w])")


def _tr_lower(text: str) -> str:
    return text.replace("İ", "i").replace("I", "ı").lower()


def _attached_pronoun_de(text: str) -> bool:
    """Flag pronoun+de written as one word only when the clause verb agrees with it."""
    low = _tr_lower(text)
    for m in _DE_TOKEN_RE.finditer(low):
        pron, vowel = m.group(1), m.group(2)
        if vowel != ("a" if pron == "onlar" else "e"):
            continue
        person = _DE_PRONOUNS[pron]
        if person == "3p":
            before = _DE_CLAUSE.split(low[max(0, m.start() - 200):m.start()])[-1]
            bwords = _TR_WORD_RE.findall(before)
            for j in range(len(bwords) - 1, -1, -1):
                if bwords[j] in _DE_OPENERS:
                    bwords = bwords[j + 1:]
                    break
            if any(w in ("ve", "ile") or w.endswith(("lar", "ler")) for w in bwords):
                continue
        rest = low[m.end():m.end() + 200]
        stop = _DE_CLAUSE.search(rest)
        words = _TR_WORD_RE.findall(rest[:stop.start()] if stop else rest)
        if not words or words[0] in ("de", "da"):
            continue
        if person == "2s" and words[0] in _DE_IMP_2S and words[1:2] not in (["var"], ["yok"], ["mı"], ["mi"]):
            return True
        if person == "2p" and _DE_IMP_2P.match(words[0]):
            return True
        before_words = low[max(0, m.start() - 12):m.start()].split()
        j = m.start() - 1
        while j >= 0 and low[j] in " \t\"'“(*_-#|>":
            j -= 1
        initial = (j < 0 or low[j] in ".!?…:\n") or bool(before_words and before_words[-1] in _DE_OPENERS)
        for i, w in enumerate(words[:6]):
            if w in _DE_PRED or w in _DE_CONJ:
                break
            if i == len(words) - 1 and person == "2p" and _DE_IMP_2P.match(w) and not w.startswith(_DE_PLACE):
                return True
            if _DE_FINITE[person].match(w) or (person == "3p" and initial and _DE_FINITE["3s"].match(w)):
                if w.startswith(_DE_PLACE_3P if person[0] == "3" else _DE_PLACE):
                    break
                if words[i + 1:i + 2] and words[i + 1] in _DE_AFTER:
                    break
                if person == "1p" and re.search(r"m[ae]y[ıi]z$", w):
                    break
                if person == "3p" and (words[i + 1:] or any(x.endswith(("lar", "ler")) for x in words[:i])):
                    break
                return True
            if w not in ("geçen", "gelecek") and _DE_SUBORD.search(w):
                break
    return False


def _apart_ki(text: str) -> bool:
    """Flag conjunction/adjectival -ki split apart in unambiguous positions."""
    low = _tr_lower(text)
    if _KI_APART_FIXED.search(low):
        return True
    for m in _KI_APART_LOC.finditer(text):
        head = _tr_lower(m.group(1))
        if "'" not in head and "’" not in head and (len(head) < 4 or head in _KI_STEM_ENDINGS):
            continue
        if not _KI_RESULT_FRAME.search(low[max(0, m.start() - 60):m.start()]):
            return True
    return False


def _attached_mi_extra(text: str) -> bool:
    """Catch attached question particle after aorist, -mAz, -dIn/-dIk, and bare past verbs before '?'."""
    return bool(_MI_EXTRA_RE.search(_tr_lower(text)))


def _wrong_mi_harmony(text: str) -> bool:
    """Flag question particle whose vowel disagrees with a Turkish stem's last vowel."""
    low = _tr_lower(text)
    for m in _MI_WORD_RE.finditer(low):
        orig = text[m.start(1):m.end(1)]
        if orig.isupper() or (orig[:1].isupper() and m.start(1) > 0 and text[m.start(1) - 1] not in ".!?\n "):
            continue
        stem, part = m.group(1), m.group(2)
        if stem in _MI_FRONT_LOANS or _FOREIGN_HINT_RE.search(stem):
            continue
        if not re.search(r"[çğıöşü]", stem):
            # Skip likely English loanwords ending in consonant clusters or bare ASCII 'i' after back vowels.
            vs = [c for c in stem if c in "aeıioöuü"]
            if not vs or (vs[-1] == "i" and any(v in "aou" for v in vs[:-1])):
                continue
            if re.search(r"[^aeıioöuü]{3,}$|[^aeıioöuü][er]e$", stem):
                continue
        last_v = next((c for c in reversed(stem) if c in "aeıioöuü"), None)
        if not last_v:
            continue
        want = "m" + ("ı" if last_v in "aı" else "i" if last_v in "ei" else "u" if last_v in "ou" else "ü")
        if part[:2] != want:
            return True
    return False


def _number_last_word(num: str) -> str | None:
    if re.match(r"^\d{1,3}(?:\.\d{3})+$", num):
        n = int(num.replace(".", "")[-12:])
    else:
        parts = re.split(r"[.,:]", num)
        part = parts[-1]
        if len(parts) == 2 and re.match(r"^\d{1,2}\.00$", num) and int(parts[0]) <= 24:
            part = parts[-2]
        elif len(parts) > 1 and part.isdigit() and not part.strip("0"):
            return "sıfır"
        if not part.isdigit():
            return None
        n = int(part[-12:])
    if n == 0:
        return "sıfır"
    for scale, word in ((10 ** 9, "milyar"), (10 ** 6, "milyon"), (10 ** 3, "bin")):
        if n % scale == 0:
            return word
    r = n % 1000
    if r % 100 == 0:
        return "yüz"
    if r % 10 == 0:
        return _NUM_TENS[(r % 100) // 10]
    return _NUM_ONES[r % 10]


def _wrong_apostrophe_suffix(text: str) -> bool:
    """Flag number/time apostrophe suffixes and common tech term phonetic suffix errors."""
    if _TECH_PHONETIC_RE.search(text):
        return True
    for m in _NUM_SUFFIX_RE.finditer(text):
        num, suf = m.group(1), _tr_lower(m.group(3))
        if num.count(".") >= 2:
            continue
        word = _number_last_word(num)
        last_v = next((c for c in reversed(word) if c in "aeıioöuü"), None) if word else None
        if not word or not last_v:
            continue
        expected = ("t" if word[-1] in "fstkçşhp" else "d") + ("a" if last_v in "aıou" else "e") + ("n" if suf.endswith("n") else "")
        if suf != expected:
            return True
    return False

# (regex, label, kind): kind "ban" warns even once, "cap" only when a second mark is in the same paragraph.
SHAPES = [
    # "X değil, Y", unless Y is an instruction ("Şifre doğru değil, tekrar deneyin."): a polite imperative at the
    # end of the clause and no "bir" before it.
    (r"\bdeğil(dir)?,\s*(?=[^.?!…\n]*\bbir\b|(?![^.?!…\n]*?\b(?!için\b)\w+[ıiuü]n\s*(?:[.?!…\n]|$)))\w|\b(sadece|yalnızca)\b[^.?!]*\bdeğil\b", "contrast", "ban"),
    # Don't count the same comma twice. re.I would also match dotless ı and I in "değil".
    (r"\w,\s+(?!" + _COMMA_CONJ + r"\b)(?:\w[\w'’-]*\s+){1,5}değ(?-i:[iİ])l" + _END, "contrast", "cap"),
    (r"(\b(yok|olmadan)\b[^.?!]*){2}|(\w+s[ıiuü]z\b[^.?!]*){2}"
     r"|" + _START + _YOK_ITEM + r"[.!]\s+" + _YOK_ITEM + _END, "negation list", "ban"),
    (r"\b(?:sadece|yalnızca)\b[^.!?,;]{1,80}\b\w+(?:makla|mekle)\s+kalma(?:z(?:sınız)?|yıp|d[ıi](?:[km]|n[ıi]z)?|mış(?:tır)?|[ıi]yor(?:uz)?|maktadır|yacağ[ıi]z|yacak)\b",
     "paired benefits", "ban"),
    (_START + r"(?:en\s+güzel\s+yanı|en\s+iyisi|işin\s+sırrı|mesele)(?:\s+şu(?:rada)?)?\s*:", "colon reveal", "ban"),
    (_START + r"(?:asıl\s+(?:(?:kazanç|kazanım)\s+(?:da\s+)?bu(?:dur)?|fark\s+(?:da\s+)?(?:işte\s+)?burada)"
              r"|işte\s+(?:farkı\s+yaratan\s+da\s+bu|bu\s+yüzden\s+(?:bu\s+kadar\s+)?önemli(?:dir)?))[.!…]*\s*$",
     "tidy closer", "ban"),
    (r"\b(?:(?:önemsiz|önemli\s+değil)\s+demiyor(?:um|uz)"
     r"|(?:önemsiz\s+olduğunu|önemli\s+olmadığını)\s+söylemiyor(?:um|uz)"
     r"|\w+m(?:ak|ek)\s+(?:(?:ilk\s+bakışta|kulağa)\s+)?cazip\s+gelebilir)\b", "unasked objection", "cap"),
    (_START + r"ister\s+\w+(?:\s+\w+)?\s+olun,?\s+ister\s+\w+[^.?!;]{0,50}\btam\s+size\s+göre\b",
     "all audiences opener", "ban"),
    (_START + r"([^\W\d_]{2,})\b[^.!?]*[.!?]\s+\1\b[^.!?]*[.!?]\s+\1\b", "same opening word", "cap"),
    (r"\b" + _BUZZ + r",\s+" + _BUZZ + r"\s+ve\s+" + _BUZZ + r"\b", "stacked qualifiers", "cap"),
    (_START + r"(?:elbette[!,]\s+işte\s+(?:metninizin|düzenlediğim|yeniden\s+yazdığım)"
              r"|(?:tabii(?:\s+ki)?|kesinlikle|memnuniyetle)[!,]\s*işte\b"
              r"|(?:harika|çok\s+yerinde|mükemmel)\s+bir\s+(?:konu|soru|nokta|gözlem)!"
              r"|umarım\s+(?:bu\s+(?:düzenleme|yanıt|açıklama|metin|yazı|rehber)\s+)?(?:işinize\s+yarar|yardımcı\s+olur|işinizi\s+görür)\b"
              r"|başka\s+(?:bir\s+)?sorunuz\s+olursa\s+(?:buradayım|belirtin|sorabilirsiniz)\b"
              r"|bir\s+yapay\s+zek[aâ]\s+(?:dil\s+modeli\s+)?olarak\b"
              r"|kesinlikle\s+haklısınız[!.]*)", "chatbot leftover", "ban"),
    (_START + r"(?:bu\s+(?:yazıda|bölümde|rehberde|makalede|kılavuzda)[^.!?\n]{1,60}"
              r"\b(?:ele\s+alacağız|inceleyeceğiz|inceleyelim|değineceğiz|bakacağız|anlatılmaktadır)"
              r"|gelin,?\s+(?:hep\s+)?birlikte\s+(?:\w+\s+){0,3}\w+(?:alım|elim))\b", "text about itself", "cap"),

    # Look for the connective and its predicate together. Ordinary 'ki' and 'bu da' are fine.
    (r"\b(?:göstermektedir|ortaya\s+koymaktadır|kanıtlamaktadır|belirtmektedir|söylenebilir)\s+ki\b",
     "reporting verb with ki", "cap"),
    # A leading institution or date can identify the source.
    (_START + r"(?:uzmanlar(?:a\s+göre|\s+(?:belirtiyor|diyor|söylüyor)\s+ki"
              r"|,?\s+" + _REPORTED_CLAIM + r"\s+(?:söylüyor|belirtiyor)" + _END + r")"
              r"|(?:(?:yapılan|son)\s+)?(?:araştırmalar|çalışmalar)(?:a\s+göre"
              r"|\s+(?:gösteriyor|göstermektedir|ortaya\s+koymaktadır)\s+ki"
              r"|,?\s+(?!(?:sekmesi|sayfası|bölümü|ekranı)\b)(?:" + _REPORTED_CLAIM + r"|aksini|bunu)\s+gösteriyor" + _END + r")"
              r"|pek\s+çok\s+gözlemciye\s+göre)\b", "unnamed source", "cap"),
    (_START + r"bu\s+da\s+[^.!?;]{1,100}\banlamına\s+gel(?:ir|iyor|mektedir)\b", "restated consequence", "cap"),
    (r"\bbir\s+(\w+)\s+\w+[dt][ıiuü]k,\s+bu\s+\1\b", "repeated noun after comma", "cap"),
    (r",\s+[^.!?,;]{1,80}\b(?:sağlayarak|sunarak|artırarak)\s+[^.!?,;]{1,60}\b(?:artırır|kolaylaştırır|sağlar|hızlandırır|güçlendirir|düşürür)\b",
     "trailing benefits", "cap"),
    (r"\b(?:önemini\s+bir\s+kez\s+daha\s+vurgulamaktadır|zemin\s+hazırlamaktadır"
     r"|gözler\s+önüne\s+sermektedir)\b", "editorial tail", "cap"),
    (r"\b\w+(?:abilme|ebilme)\s+(?:ihtimali|olasılığı)\s+(?:var|bulunmaktadır)\b", "double hedge", "cap"),

    # Short UI strings can fall below the document density threshold. Count each ending once.
    (r"\b(?:(?!bulunmaktadır\b)\w+(?:maktadır|mektedir)|ev\s+sahipliği\s+yapmakta|yer\s+almakta)" + _END,
     "formal present ending", "cap"),
    (r"\w+m[ıiuü]şt[ıiuü]r[.!?]+\s+[^.!?]*\w+m[ıiuü]şt[ıiuü]r[.!?]+\s+[^.!?]*\w+m[ıiuü]şt[ıiuü]r" + _END,
     "repeated formal ending", "cap"),
    (r"\b(?:bulunmaktadır|katkıda\s+bulunmakta|(?:aşamasında|sürecinde|safhasında|evresinde)\s+bulun(?:uyor|maktadır|maktayız)|\w+m[ıiuü]ş\s+bulunmaktay[ıi]z)\b",
     "formal bulunmak", "cap"),
    (r"\bmevcut(?:\s+olan|tur)\b|\b(?:yapılmış|verilmiş|alınmış|sunulmuş|belirtilmiş|hazırlanmış|gösterilmiş|kurulmuş|oluşturulmuş)\s+olan\b|\b(?:yürütülmekte|yapılmakta|kullanılmakta|uygulanmakta|sunulmakta|geliştirilmekte)\s+olan\b",
     "padded mevcut", "cap"),
    # Restrict the first adjective so commands such as 'İndir ve çalıştır' do not match.
    (r"\b(?:hızlıdır|kolaydır|güvenlidir|basittir|ücretsizdir|güçlüdür|pratiktir|esnektir)"
     r"\s+ve\s+\w+[dt][ıiuü]r" + _END, "repeated copula", "cap"),
    (r"\b(?:tarafımızca|(?:ekibimiz|şirketimiz|kurumumuz)\s+tarafından"
     r"|tarafından\s+(?:gerçekleştiril|sağlan|icra\s+edil)\w+)\b", "institutional passive", "cap"),
    (r"\b\w+(?:ması|mesi|manız|meniz)\s+(?:gerekmektedir|sağlanmalıdır|önem\s+arz\s+etmektedir)\b"
     r"|\b\w+(?:masının|mesinin)\s+sağlanması\b", "nominalized instruction", "cap"),
    (r"\bişlemi(?:ni)?\s+gerçekleştir\w*\b", "action hidden behind işlem", "cap"),
    (r"\b(?:olanak\s+tanı|imk[aâ]n[ıi]?\s+sun)\w+\b", "abstract subject", "cap"),
    (r"\b(?:özelliğine|desteğine|alanına|öneme|yapıya|hıza|kapasiteye)\s+sahip(?:tir|\s+olur|\s+değil)\b"
     r"|\b(?:büyük|ciddi|yüksek|önemli|kritik|hayati)\s+(?:bir\s+)?öneme\s+sahip(?:tir)?\b"
     r"|\b(?:olarak\s+hizmet\s+ver(?:ir|iyor|mektedir)|işlevi\s+gör(?:ür|üyor|mektedir)|konumunda(?:dır)?|niteliği(?:ni)?\s+taşı(?:r|yor|maktadır)|olarak\s+öne\s+çık(?:ar|ıyor|maktadır))\b",
     "roundabout description", "cap"),
    (r"\b(?:büyük|ciddi|yüksek|önemli|kritik|hayati)\s+bir\s+(?:önem\s+(?:taşı\w*|arz\s+\w+)"
     r"|artış\s+göster\w*|ivme\s+kazan\w*)\b", "padded bir", "cap"),
    (r"\b(?:kritik|hayati|kilit|önemli)\s+(?:bir\s+)?rol\s+(?:oyna|üstlen)\w*\b", "inflated role", "cap"),

    # Require prose around the version. Leave bare labels, dates and numeric lists alone.
    (r"\b(?:sürüm|versiyon|yama|(?<!son\s)güncelleme)\s+\d+(?:\.\d{1,3}){1,3}(?:['’]\w+|\s+ile)\b",
     "version after noun", "cap"),
    (r"\bmutlu\s+(?:pazartesiler|salılar|çarşambalar|perşembeler|cumalar|cumartesiler|pazarlar)\b",
     "translated weekday greeting", "cap"),
    (r"\bkim\s+\w+[dt][ıiuü],\s+kim\s+\w+[dt][ıiuü]\s+gör(?:ün|ebilirsiniz)\b", "uninflected question", "cap"),
    (r"\b(?:WhatsApp['’]ta\s+gönderin|(?:X|Instagram|Facebook)\s+üzerinde\s+paylaşın)\b",
     "translated sharing instruction", "cap"),
    (r"\w,\s+" + _COMMA_CONJ + r"(?=\s+\w)|\b(?:ve|veya|yahut),\s+\w",
     "comma by conjunction", "cap"),
    (r"(?<!\w)%\d+\.\d{1,2}\b(?!\.\d)", "decimal point in percent", "cap"),
    (r"(?<![:\d])\b(?:[01]?\d|2[0-3]):[0-5]\d\b(?![:\d])"
     r"|\b\w+[–]\w+\b"
     r"|(?<![\d.%])\d+%(?!\w)|%\s+\d+"
     r"|\b\d{1,3}(?:,\d{3})+(?=\s+(?:kişi|kullanıcı|üye|dosya|adet|TL|lira|metre|yıl))\b"
     r"|\b(?:ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık)\s+\d{1,2},\s+\d{4}\b",
     "english punctuation", "cap"),
    (r"\b(ve|veya|yahut|ama|fakat|lakin|çünkü|için|ile)\s+\1\b", "repeated word", "ban"),

    # TDK spelling (yazım kılavuzu). Surface rules + deterministic agreement/vowel-harmony checks.
    # Truly ambiguous homographs without clause cues ('oda' = room vs 'o da') stay out.
    (r"\b(?:ya|hem|yine|gene|daha|hiç|bile|pek|kendisi)d[ae]\b"
     r"|\b\w{2,}(?:yor|[ae]c[ae]k|m[ıiuü]ş)d[ae]\b"
     r"|\w+['’](?:[dt][ae]nd[ae]|[dt][ae]d[ae]|y[ae]d[ae]|y[ıiuü]d[ae])\b"
     r"|\b(?:burayada|orayada|şurayada|buradada|oradada|şuradada|ondanda|bundanda|şundanda|benimde|seninde|bizimde|sizinde|onlarında|böylede|şöylede|öylede)\b",
     "de/da written attached", "ban"),
    (_attached_pronoun_de, "de/da written attached", "ban"),
    # A suffix after an apostrophe joins it: Ankara' da -> Ankara'da. A quoted word ('Ayarlar' da) is left alone.
    (r"(?<![\w'‘’])\w+['’]\s+(?:[dt][ae](?:ki|n)?|y[ae]|n[ıiuü]n)\b|\b(?:sayesin|içerisin|karşısın|ortasın)\s+d[ae]\b",
     "suffix written apart", "ban"),
    (_wrong_apostrophe_suffix, "wrong suffix after apostrophe", "ban"),
    # Neither the locative nor the conjunction is ever a word 'te/ta': kitap ta -> kitapta or kitap da.
    # 'ta' as an intensifier (ta ki, ta kendisi, ta baştan, ta oraya) is left alone.
    (r"\b\w*[çfhkpsşt]\s+t[ae]\b(?!\s+(?:ki|kendi|baş|en|ora|bura|şura|uzak)|['’])", "te/ta written apart", "ban"),
    # Conjunction ki after a verb or a fixed opener. Suffix -ki (evdeki, yarınki, benimki, şimdiki) and the
    # one-word conjunctions (belki, sanki, halbuki, mademki, oysaki) never end in these forms.
    (r"\b(?!(?:şimdiki|mantıki)\b)(?:\w+yor(?:um|sun|uz|sunuz|lar)?|\w+[dt][ıiuü](?:m|n|k|n[ıiuü]z|lar|ler)?"
     r"|\w+m[ıiuü]ş(?:[ıiuü]m|s[ıiuü]n|[ıiuü]z|lar|ler)?|\w+[ae]c[ae]k(?:[ıi]m|s[ıi]n|[ıi]z|lar|ler)?"
     r"|umarım|sanırım|zannederim|görüyorum|istiyorum|düşünüyorum|demek|kaldı|yeter|bilmem|nasıl|belli|anlaşılan|öyle|şöyle)ki\b",
     "ki written attached", "ban"),
    (_apart_ki, "ki written apart", "ban"),
    (r"\b(?:dün|bugün|öbür)ki\w*\b", "wrong -ki spelling", "ban"),
    # Question particle after a tense or a word that never ends in -mI as a noun form (durumu, kimi, mimari pass).
    (r"\b(?:\w+(?:yor|[ae]c[ae]k|m[ıiuü]ş|[ae]bilir)|doğru|var|yok|tamam|hazır|emin|değil|öyle|böyle|olur|nasıl"
     r"|mümkün)m[ıiuü](?:y[ıiuü][mz]|s[ıiuü]n(?:[ıiuü]z)?|d[ıiuü]r|lar|ler)?\b", "question particle attached", "ban"),
    (_attached_mi_extra, "question particle attached", "ban"),
    (r"\bm[ıiuü]\s+(?:s[ıiuü]n(?:[ıiuü]z)?|y[ıiuü][mz]|yd[ıiuü]|ym[ıiuü]ş|d[ıiuü]r)\b", "question particle split", "ban"),
    (_wrong_mi_harmony, "wrong question particle", "ban"),
    (r"\b(?:birşey|herşey|hiçbirşey|hiç\s+bir|her\s+hangi\s+bir|bir\s+çok|bir\s+kaç|pekçok|ard\s+arda|yanısıra|işbirliği|farket\w*|farked\w*|terket\w*|terked\w*|itibariyle|döküman\w*|orjinal\w*|şarz\w*|süpriz\w*|yanlız\w*|yalnış\w*|herkez\w*)\b",
     "tdk spelling", "ban"),
]

# (regex, plain alternative or "", kind): padded openers and emphasis phrases.
PHRASES = [
    (r"\b(?:duyurmaktan|tanıtmaktan|sunmaktan|(?:sizinle|sizlerle)\s+(?:buluşturmaktan|paylaşmaktan))"
     r"\s+(?:büyük\s+)?(?:heyecan|mutluluk|gurur)\s+duyuyoruz\b", "", "ban"),
    (r"\b(?:güncellemeyle|güncellemelerle|yeniliklerle)\s+karşınızdayız\b", "", "ban"),
    (r"\bmemnuniyetiniz\s+(?:bizim\s+)?önceliğimiz(?:dir)?" + _END, "", "ban"),
    (r"\b(?:görüşleriniz|düşünceleriniz|önerileriniz|geri\s+bildirimleriniz)\s+bizim\s+için\s+"
     r"(?:çok\s+)?(?:değerli|önemli)(?:dir)?" + _END, "", "ban"),
    (r"\bözür\s+dileriz\b", "", "cap"),
    (r"\b(?:şunu\s+)?(?:belirtmek|vurgulamak|hatırlatmak)\s+(?:gerekir|önemlidir)\s+ki\b", "", "ban"),
    (r"\b(?:unutulmamalıdır|unutmayın|belirtmekte\s+fayda\s+var)\s+ki\b", "", "cap"),
    (r"\bsöz\s+konusu\s+olduğunda\b", "", "cap"),
    (r"\bgünümüz(?:ün)?\s+(?:(?:hızla\s+değişen|sürekli\s+değişen|dinamik|rekabetçi|hızlı|dijital|modern|yoğun)\s+)?(?:dünyasında|temposunda|ortamında|ekosisteminde)\b", "", "ban"),
    (r"\b(?:dijitalleşen|dijital)\s+çağ(?:da|ımızda)\b", "", "ban"),
    (r"\b(?:bunun\s+yanı\s+sıra)\b", "", "cap"),
    (r"\bişte\s+asıl\s+(?:mesele|önemli\s+olan|fark|sorun)\b", "", "ban"),
    (r"\b(?:önemle\s+belirtmek|altını\s+çizmek)\s+(?:gerekir|isterim|istiyorum)(?:\s+ki)?\b", "vurgulamak", "ban"),
    (r"\b(?:dürüst\s+olmak\s+gerekirse|açık\s+konuşayım|sana\s+bir\s+sır\s+vereyim)\b", "", "cap"),
    (r"\b(?:bildiğiniz\s+üzere|herkesin\s+bildiği\s+gibi|hepimizin\s+bildiği\s+gibi)\b", "", "cap"),
    (r"\b(?:şüphesiz|kuşkusuz|hiç\s+şüphesiz)\s+ki\b", "", "cap"),
    (r"\b(?:tüm\s+bunlar\s+)?göz\s+önüne\s+alındığında\b", "düşünüldüğünde", "cap"),
    (r"\bvazgeçilmez\s+bir\s+(?:\w+\s+)?(?:h[aâ]l(?:e|ine)\s+gel\w*|parçası(?:dır)?)\b", "", "cap"),
    (r"\bmasaya\s+getir\w*\b", "önermek, sunmak", "ban"),
    (_START + r"günün\s+sonunda(?:,|\s+(?:hepimiz|herkes|önemli\s+olan|her\s+şey))\b", "sonuçta", "cap"),
    (r"\b(?:aramaktan|yazmaktan|sormaktan|ulaşmaktan|iletişime\s+geçmekten)\s+çekinmeyin\b|\bçekinmeden\s+(?:arayın|yazın|sorun|ulaşın|sorabilirsiniz|yazabilirsiniz)\b", "-Abilirsiniz, yazın", "cap"),
    (r"\b(?:dört\s+gözle\s+bekliyor(?:um|uz)|sabırsızlanıyor(?:um|uz))\b", "bekliyorum", "cap"),
    (r"\bemin\s+olun\b", "kontrol edin, denetleyin", "cap"),
    (r"\bve\s+çok\s+daha\s+fazlası[!.]*$", "", "cap"),
    (r"\b(?:aksiyon\s+al\w*|update\s+et\w*|check\s+et\w*|confirm\s+et\w*|assign\s+et\w*|attach\s+et\w*|focuslan\w*)\b", "", "cap"),
    (r"\b(?:olay\s+güdümlü|çekme\s+isteği|göç\s+betiği)\b", "", "cap"),
    (r"\b(?:hayalinizdeki|hayallerinizdeki|bir\s+(?:tık|adım)\s+uzağınızda)\b", "", "cap"),
    (r"\b(?:başarının\s+anahtarı|değişim\s+kaçınılmazdır|her\s+şeyin\s+bir\s+(?:dengesi|zamanı|sırası)\s+var(?:dır)?)\b", "", "cap"),
    (r"\b(?:küçük\s+\w+(?:lerden|lardan)\s+(?:dev|büyük)\s+\w+(?:lere|lara)\s+kadar|başlangıç\s+seviyesinden\s+(?:ileri\s+seviyeye|uzmanlara|profesyonellere)\s+kadar)\b", "", "cap"),
    (r"\bbu\s+bağlamda\b", "", "cap"),
    (r"\bbu\s+(?:doğrultuda|çerçevede)\b", "", "cap"),
    (r"\bbahsi\s+geçen\b", "bu", "cap"),
    (r"\bgöz\s+önünde\s+bulundurulduğunda\b", "düşünüldüğünde", "cap"),
    (_START + r"bununla\s+birlikte\b", "", "cap"),
    (_START + r"öte\s+yandan\b", "", "cap"),
    (_START + r"buna\s+ek\s+olarak\b", "ayrıca", "cap"),
    (_START + r"(?:sonuç\s+olarak|son\s+tahlilde)\b", "", "cap"),
    (r"\b(?:özetlemek\s+gerekirse|genel\s+bir\s+değerlendirme\s+yapıldığında)\b", "kısaca", "cap"),
    (r"\b(?:işte\s+tam\s+da\s+bu\s+noktada|asıl\s+önemli\s+olan\s+şey\s+şudur\s+ki)\b", "", "ban"),
    (r"\bson\s+derece\b", "çok", "cap"),
    (r"\boldukça\s+önemli(?:dir)?\b", "önemli", "cap"),
    (r"\bdikkat\s+çekici\s+bir\s+şekilde\b", "", "cap"),
    (r"\b(?:yadsınamaz|ink[aâ]r\s+edilemez)\b", "", "cap"),
    (r"\b(?:(?:en\s+büyük|canlı\s+bir)\s+(?:göstergesidir|kanıtıdır)|bir\s+nişanesidir)\b", "", "cap"),
    (r"\b(?:derinlemesine\s+(?:incele|analiz\s+et|ele\s+al|inmek|inelim)|mercek\s+altına\s+al)\w*\b", "", "cap"),
    (r"\bgeniş\s+bir\s+(?:\w+\s+){0,2}yelpaze\w*\b", "", "cap"),
    (r"\bzengin\s+bir\s+(?:mozaik|doku|harman)\b", "", "cap"),
    (r"\b(?:kusursuz|pürüzsüz)\s+bir\s+şekilde\b", "sorunsuz", "cap"),
    (r"\b(?:hızlı|kolay|başarılı|etkili|etkin|verimli|sorunsuz|güvenli|dikkatli|düzenli|otomatik|manuel|açık|doğru|detaylı|ayrıntılı|kapsamlı|rahat|sessiz|yavaş|sakin)\s+bir\s+(?:şekilde|biçimde)\b", "yalın zarf", "cap"),
    (r"\b(?:titizlikle|özenle)\s+hazırlanmış\b", "", "cap"),
    (r"\b(?:şehrin|kentin|şehrimizin|kentimizin)\s+kalbinde\s+yer\s+alan\b", "şehir merkezindeki", "cap"),
    (r"\b(?:bütüncül|holistik)\s+(?:bir\s+)?yaklaşım\b", "", "cap"),
    (r"\b(?:sinerji\s+yarat\w*|paradigma\s+değişimi)\b", "", "cap"),
    (r"\bçığır\s+açan\b", "", "cap"),
    (r"\bbir\s+(?:dönüm\s+noktası|kilometre\s+taşı)(?:dır)?" + _END, "", "cap"),
    (r"\b(?:potansiyelin(?:iz)?i\s+ortaya\s+çıkar|tam\s+potansiyelin(?:iz)?e\s+ulaş)\w*\b", "", "cap"),
    (r"\bbir\s+üst\s+seviyeye\s+taşı\w*\b", "", "cap"),
    (r"\b(?:oyunun\s+kurallarını\s+değiştiren|oyun\s+değiştirici)\b", "", "cap"),
    (r"\b(?:tek\s+durak\s+noktası|hepsi\s+bir\s+arada\s+merkez)\b", "", "cap"),
    (r"\bihtiyaçlarınıza\s+göre\s+özel\s+olarak\s+tasarlanmış\b", "ihtiyacınıza uygun", "cap"),
    (r"\bzamandan\s+ve\s+paradan\s+tasarruf\s+edin\b", "", "cap"),
    (r"\bbaşlamaya\s+hazır\s+mısınız\?", "Başlayın", "cap"),
    (r"\bistifade\s+etmek\b", "yararlanmak", "cap"),
    (r"\b(?:veriyi|teknolojiyi|bilgiyi|verileri)\s+(?:bir\s+)?kaldıraç\s+olarak\s+kullan\w*\b", "", "cap"),
    (r"\b[aâ]deta\s+bir\s+devrim\b", "", "cap"),
    (r"\b[aâ]deta(?!\s+bir\s+devrim\b)\b", "", "cap"),
    (r"\b(?:geri\s+iade|son\s+derece\s+çok|en\s+(?:optimum|ideal|maksimum|minimum)|yeniden\s+tekrar|birlikte\s+iş\s+birliği|kısaca\s+özetlemek\s+gerekirse|bütün\s+herkes|şu\s+anki\s+mevcut)\b", "", "cap"),
]

# Keep the examples with the skill so --test-rule works outside the repository.
EXAMPLES = {
    "contrast": {
        "hit": [
            "Sadece bir uygulama değil, aynı zamanda bir rehber.",
            "Dürüst yardım, yapay gizleme değil.",
            "İZİN, ISRAR DEĞİL."
        ],
        "miss": [
            "Ayarlardan bildirimleri açabilirsiniz.",
            "Şifre doğru değil, tekrar deneyin.",
            "Yükleme yavaş, ama durmuş değil.",
            "Bağlantı zorunlu değil.",
            "İZİN, ISRAR DEĞIL.",
            "Kod geçersiz, süre dolmuş değilse tekrar deneyin."
        ]
    },
    "negation list": {
        "hit": [
            "Reklam yok, takip yok, kurulum yok.",
            "Reklam yok, abonelik yok.",
            "Reklam yok. Abonelik yok.",
            "Hemen başlayın. İndirme yok. Ek ücret yok."
        ],
        "miss": [
            "Uygulamada reklam yok.",
            "Reklam yok. Abonelik yoksa kaydolun.",
            "Reklam yok. Bilgileriniz sizde kalır. Abonelik yok.",
            "Bu klasörde hiç dosya yok. Sunucuda yeterli boş alan yok."
        ]
    },
    "paired benefits": {
        "hit": [
            "Sadece dosyaları sıkıştırmakla kalmaz, kopyaları da ayıklar.",
            "Yalnızca giderleri listelemekle kalmayıp toplamı da hesaplar.",
            "Bu sürümde sadece hataları düzeltmekle kalmadık, yeni özellikler de ekledik."
        ],
        "miss": [
            "Sadece dosyaları sıkıştırmakla görevli.",
            "Sadece ilk sayfayı gösterir. Listelemekle kalmaz, yazdırır da."
        ]
    },
    "colon reveal": {
        "hit": [
            "İşin sırrı şu: tek parola.",
            "En güzel yanı: takvim de var."
        ],
        "miss": [
            "İşin sırrını merak ettiniz mi?",
            "Takvim ayarları: saat dilimi ve dil."
        ]
    },
    "tidy closer": {
        "hit": [
            "İki kez kod girmeniz gerekmiyor. Asıl kazanç da bu.",
            "Asıl fark işte burada.",
            "İşte farkı yaratan da bu.",
            "İşte bu yüzden önemli.",
            "İŞTE BU YÜZDEN BU KADAR ÖNEMLİ."
        ],
        "miss": [
            "Asıl kazanç bu ay belli olacak.",
            "Asıl fark burada ortaya çıkıyor.",
            "İşte bu yüzden önemli dosyaları yedekleyin.",
            "Bu fark neden önemli?",
            "Asıl fark da burada mı?"
        ]
    },
    "unasked objection": {
        "hit": [
            "Belgeler önemli değil demiyoruz.",
            "Kılavuz önemsiz demiyorum.",
            "Kılavuzun önemsiz olduğunu söylemiyorum.",
            "Yedek almanın önemli olmadığını söylemiyoruz.",
            "İlk bakışta sunucuyu yeniden başlatmak cazip gelebilir.",
            "Bütün kayıtları silmek kulağa cazip gelebilir."
        ],
        "miss": [
            "Belgeler olmadan da kurulum yapılabilir.",
            "Hatanın önemsiz olduğunu söylemedi.",
            "Yedek almanız gerekmediğini söylemiyoruz.",
            "İlk bakışta iki kayıt aynı görünüyor.",
            "Sunucuyu yeniden başlatmak iki dakika sürer.",
            "Bu teklif cazip gelebilir."
        ]
    },
    "all audiences opener": {
        "hit": [
            "İster öğretmen olun ister öğrenci, bu defter tam size göre."
        ],
        "miss": [
            "İster öğretmen olun ister öğrenci, aynı kodla katılabilirsiniz.",
            "İster yazın ister çizin."
        ]
    },
    "same opening word": {
        "hit": [
            "Siz seçin. Siz düzenleyin. Siz paylaşın."
        ],
        "miss": [
            "Siz seçin. Siz düzenleyin.",
            "Siz seçin. Biz basalım. Siz alın."
        ]
    },
    "stacked qualifiers": {
        "hit": [
            "Hızlı, esnek ve sezgisel bir düzenleyici."
        ],
        "miss": [
            "Hızlı ve esnek arama.",
            "Fotoğraf, belge ve ses kaydı ekleyebilirsiniz."
        ]
    },
    "chatbot leftover": {
        "hit": [
            "Elbette! İşte yeniden yazdığım duyuru.",
            "Tabii ki! İşte güncel metin.",
            "Umarım bu düzenleme işinize yarar.",
            "Harika bir soru! Gelin birlikte bakalım.",
            "Bir yapay zekâ dil modeli olarak dosyanızı açamam."
        ],
        "miss": [
            "İşte metninizin son satırı.",
            "Bu düzenleme yalnızca ilk sayfayı etkiler.",
            "Uygulamayı bir yapay zekâ aracı olarak kullanın."
        ]
    },
    "text about itself": {
        "hit": [
            "Bu rehberde yedekleme ayarlarını ele alacağız.",
            "Bu bölümde kurulum adımları anlatılmaktadır.",
            "Gelin, hep birlikte ayarlara bakalım."
        ],
        "miss": [
            "Yedekleme ayarlarını Ayarlar menüsünden açın.",
            "Ayarları bölümün sonunda bulabilirsiniz."
        ]
    },
    "reporting verb with ki": {
        "hit": [
            "Veriler göstermektedir ki süre kısaldı.",
            "Buradan söylenebilir ki talep azaldı."
        ],
        "miss": [
            "Öyle küçüldü ki cebinize sığıyor.",
            "Grafik, sürenin kısaldığını gösteriyor."
        ]
    },
    "unnamed source": {
        "hit": [
            "Uzmanlar belirtiyor ki mola vermek şart.",
            "Uzmanlara göre mola vermek şart.",
            "Araştırmalar göstermektedir ki uyku süresi kısaldı.",
            "Yapılan araştırmalara göre gece okuma oranı arttı.",
            "Uzmanlar bunun zaman kazandırdığını söylüyor.",
            "Uzmanlar, sürenin uzayacağını belirtiyor.",
            "Araştırmalar düzenli molaların verimi artırdığını gösteriyor.",
            "Süre kısaldı. ARAŞTIRMALAR, HATA SAYISININ DA DÜŞTÜĞÜNÜ GÖSTERİYOR.",
            "Araştırmalar aksini gösteriyor.",
            "Son araştırmalara göre süre kısaldı.",
            "Pek çok gözlemciye göre bu bir ilk."
        ],
        "miss": [
            "Ankete katılan 40 uzmana göre süre yeterli.",
            "Uzmanlar bulgularını raporda belirtiyor.",
            "Türk Dil Kurumu uzmanları bu sözcüğün yaygınlaştığını söylüyor.",
            "2024'te yapılan Okuma Alışkanlıkları Araştırması okuma süresinin uzadığını gösteriyor.",
            "Araştırmalarımız bunun zaman kazandırdığını gösteriyor.",
            "Ankara Üniversitesinde yapılan araştırmalara göre süre kısaldı.",
            "Araştırmalar (TÜİK, 2024) sürenin kısaldığını gösteriyor.",
            "Araştırmalar sürenin kısaldığını gösteriyor (TÜİK, 2024).",
            "Uzmanlar sürenin uzayacağını söylüyor mu?",
            "Uzmanlar birlikte şarkı söylüyor.",
            "Uzmanlar toplantıda. Ece sürenin dolduğunu söylüyor.",
            "Araştırmalar sekmesi hangi raporların yayımlandığını gösteriyor.",
            "Araştırmalar sekmesi son yayınları gösteriyor.",
            "Araştırmalar sürüyor. Grafik sürenin kısaldığını gösteriyor.",
            "Bu araştırma dün yayımlandı."
        ]
    },
    "restated consequence": {
        "hit": [
            "Süreniz doldu. Bu da oturumun kapandığı anlamına gelir.",
            "Bu da bekleyeceğiniz anlamına geliyor."
        ],
        "miss": [
            "Bu da eski sürümde vardı.",
            "Sarı ışık bekleme anlamına gelir."
        ]
    },
    "repeated noun after comma": {
        "hit": [
            "Bir kural ekledik, bu kural eski postaları ayırıyor.",
            "Bir arşiv kurduk, bu arşiv her gece yenileniyor."
        ],
        "miss": [
            "Bir kural ekledik, bu kez işe yaradı.",
            "Bir arşiv kurduk. Bu arşiv şifreli."
        ]
    },
    "trailing benefits": {
        "hit": [
            "Takvimi düzenler, zaman tasarrufu sağlayarak verimi artırır.",
            "Dosyaları ayırır, hızlı erişim sunarak paylaşımı kolaylaştırır."
        ],
        "miss": [
            "Dosyaları sürükleyerek taşıyabilirsiniz.",
            "Dosyaları ayırır, hızlı erişim sağlar."
        ]
    },
    "editorial tail": {
        "hit": [
            "Bu sayı değişimi gözler önüne sermektedir.",
            "Sonuç, denetimin önemini bir kez daha vurgulamaktadır.",
            "Bu gelişme yeni ortaklıklara zemin hazırlamaktadır."
        ],
        "miss": [
            "Grafik, haftalık değişimi gösterir.",
            "Zemin hazırlığı salı günü bitti."
        ]
    },
    "double hedge": {
        "hit": [
            "İletinin gecikebilme ihtimali bulunmaktadır.",
            "İndirmenin yarıda kalabilme olasılığı var."
        ],
        "miss": [
            "İletinin gecikme ihtimali var.",
            "İndirme yarıda kalabilir."
        ]
    },
    "formal present ending": {
        "hit": [
            "Belgeler silinmektedir.",
            "Yedek alınmaktadır. Lütfen bekleyin.",
            "Kayıtlar saklanmaktadır",
            "Burada iki sekme yer almakta.",
            "Salon fuara ev sahipliği yapmaktadır."
        ],
        "miss": [
            "Belgeler siliniyor.",
            "Belgeler silinmektedir ancak yedekleri kalır.",
            "Burada iki kayıt bulunmaktadır.",
            "Kayıtlar bir aydır burada.",
            "Belgeler silinmekte."
        ]
    },
    "repeated formal ending": {
        "hit": [
            "Dosya taranmıştır. Hatalar ayrılmıştır. Rapor hazırlanmıştır."
        ],
        "miss": [
            "Dosya tarandı. Hatalar ayrıldı. Rapor hazırlanmıştır.",
            "Yedekler yıllardır buradadır. Sorun çıkmamıştır."
        ]
    },
    "formal bulunmak": {
        "hit": [
            "Sepette üç ürün bulunmaktadır.",
            "Okul, fona katkıda bulunmakta.",
            "Sistem test aşamasında bulunmaktadır.",
            "Ödemeyi onaylamış bulunmaktayız."
        ],
        "miss": [
            "Sepette üç ürün var.",
            "Dosya bulunamadı.",
            "Kampanyaya katkıda bulunun.",
            "İki gün test aşamasında kaldı."
        ]
    },
    "padded mevcut": {
        "hit": [
            "Mevcut olan filtreleri kaldırın.",
            "İki boş yer mevcuttur.",
            "Daha önce yapılmış olan kayıtları açın.",
            "Yürütülmekte olan tarama bitti."
        ],
        "miss": [
            "Mevcut şifrenizi girin.",
            "Bilet mevcut mu?",
            "Mevcut olanakları sıralayın.",
            "Yapılan kayıtları açın."
        ]
    },
    "repeated copula": {
        "hit": [
            "Kurulum basittir ve ücretsizdir.",
            "Aktarım hızlıdır ve otomatiktir."
        ],
        "miss": [
            "Kurulum basit ve ücretsizdir.",
            "İndir ve çalıştır",
            "Bu klasör bir arşivdir."
        ]
    },
    "institutional passive": {
        "hit": [
            "İtirazınız ekibimiz tarafından incelendi.",
            "Ödeme banka tarafından gerçekleştirildi.",
            "Talep tarafımızca alındı."
        ],
        "miss": [
            "Afiş Ece tarafından çizildi.",
            "Ekip itirazınızı inceledi."
        ]
    },
    "nominalized instruction": {
        "hit": [
            "Kodu girmeniz gerekmektedir.",
            "Kapının kapanması sağlanmalıdır.",
            "Yedeğin alınmasının sağlanması önerilir."
        ],
        "miss": [
            "Kodu girmeniz yeterli.",
            "Kapının kapanması birkaç saniye sürer."
        ]
    },
    "action hidden behind işlem": {
        "hit": [
            "Taşıma işlemini gerçekleştirin.",
            "Ödeme işlemi gerçekleştirilemedi."
        ],
        "miss": [
            "İşlemi iptal edin.",
            "Ödeme gerçekleşmedi."
        ]
    },
    "abstract subject": {
        "hit": [
            "Araç çizim yapmanıza olanak tanır.",
            "Paket çevrimdışı okuma imkânı sunuyor.",
            "Bu ayar bildirimleri susturma imkanı sunar."
        ],
        "miss": [
            "Bu pakette çevrimdışı okuyabilirsiniz.",
            "İki olanak arasında seçim yapın."
        ]
    },
    "roundabout description": {
        "hit": [
            "Saat pusula özelliğine sahiptir.",
            "Bu sekme arşiv olarak hizmet verir.",
            "Paket özel bir öneme sahiptir.",
            "Yedekleme kritik öneme sahiptir.",
            "Araç kılavuz işlevi görmektedir."
        ],
        "miss": [
            "Hesap sahibi siz misiniz?",
            "Bu dosyaya yalnızca sahibi erişebilir.",
            "Saatte pusula var.",
            "Araç günlük yedek alır."
        ]
    },
    "padded bir": {
        "hit": [
            "Yedek almak büyük bir önem taşıyor.",
            "Talep ciddi bir artış gösterdi.",
            "Proje büyük bir ivme kazandı."
        ],
        "miss": [
            "Bir artış görürseniz bize yazın.",
            "Büyük bir dosya seçtiniz."
        ]
    },
    "inflated role": {
        "hit": [
            "Renk seçimi kritik bir rol oynar.",
            "Bu ayar kilit rol üstleniyor."
        ],
        "miss": [
            "Her ekip üyesi için bir rol seçin.",
            "Oyunda iki farklı rol oynayabilirsiniz."
        ]
    },
    "version after noun": {
        "hit": [
            "Sürüm 3.2 ile arama düzeldi.",
            "Yama 4.1.3’ü kurun.",
            "Güncelleme 2.5'te neler var?"
        ],
        "miss": [
            "3.2 sürümüyle arama düzeldi.",
            "Son güncelleme 02.04.2026'da yayımlandı.",
            "Son güncelleme 12.30'da bitti.",
            "Sürüm 2.5",
            "Güncelleme 2.5 MB."
        ]
    },
    "translated weekday greeting": {
        "hit": [
            "Mutlu salılar!",
            "Hepinize mutlu perşembeler."
        ],
        "miss": [
            "İyi salılar!",
            "Mutlu yıllar!",
            "Pazarları da açığız."
        ]
    },
    "uninflected question": {
        "hit": [
            "Kim yazdı, kim sildi görün.",
            "Kim baktı, kim indirdi görebilirsiniz."
        ],
        "miss": [
            "Kimin yazdığını ve kimin sildiğini görün.",
            "Kim yazdı, kim sildi?"
        ]
    },
    "translated sharing instruction": {
        "hit": [
            "Davetiyeyi WhatsApp'ta gönderin.",
            "Bağlantıyı X üzerinde paylaşın."
        ],
        "miss": [
            "Davetiyeyi WhatsApp'tan gönderin.",
            "WhatsApp’ta gönderilen iletileri açın.",
            "Fotoğrafı X'te paylaşın."
        ]
    },
    "comma by conjunction": {
        "hit": [
            "Harita, pusula, ve cetvel.",
            "Ücretli, ama ilk ay bedava.",
            "Araçlar ve, gerekirse, ekler."
        ],
        "miss": [
            "Harita, pusula ve cetvel.",
            "Ücretli ama ilk ay bedava.",
            "Kahve, su ve çay.",
            "Bağlaç örnekleri arasında ama, ya da, ancak sayılabilir."
        ]
    },
    "decimal point in percent": {
        "hit": [
            "Pilin %8.5'i kaldı.",
            "Oran %0.25 oldu."
        ],
        "miss": [
            "Pilin %8,5'i kaldı.",
            "Artış %1.000'i buldu.",
            "Sürüm 1.3 geldi."
        ]
    },
    "english punctuation": {
        "hit": [
            "Toplantı 14:30'da başlıyor.",
            "Etkinlik 2024–2026 döneminde yapıldı.",
            "İndirim oranı 25% oldu.",
            "Sunuma 1,500 kişi katıldı.",
            "Mart 3, 2026 tarihinde yayımlandı."
        ],
        "miss": [
            "Toplantı 14.30'da başlıyor.",
            "Etkinlik 2024-2026 döneminde yapıldı.",
            "İndirim oranı %25 oldu.",
            "Sunuma 1.500 kişi katıldı.",
            "3 Mart 2026 tarihinde yayımlandı.",
            "Veriler 1,5 kg tuttu."
        ]
    },
    "repeated word": {
        "hit": [
            "Dosyayı aç ve ve kaydet.",
            "Çalıştı ama ama geç kaldı.",
            "Sadece senin için için hazırladık."
        ],
        "miss": [
            "Dosyayı aç ve kaydet.",
            "Gün gün ilerlemeyi izleyin.",
            "Yavaş yavaş açılıyor."
        ]
    },
    "de/da written attached": {
        "hit": [
            "Fotoğraf yada video ekleyin.",
            "Hemde ücretsiz.",
            "Yinede kaydedebilirsiniz.",
            "Dosya dahada küçüldü.",
            "Bu hiçde zor değil.",
            "Olmaz bilede sorarlar.",
            "Bende geldim.",
            "Sizde deneyin.",
            "Bizde bu yıl fuara katılıyoruz.",
            "Onlarda geldi.",
            "Ankara'dada hava açık.",
            "Gelecekde neler olur?"
        ],
        "miss": [
            "Fotoğraf ya da video ekleyin.",
            "Hem iPhone'da hem iPad'de çalışır.",
            "Yine de kaydedebilirsiniz.",
            "Ankara'da hava açık.",
            "Evdeki yazıcıyı seçin.",
            "Sudaki yansımayı kırpın.",
            "Odada iki kişi var.",
            "Kitap bende kaldı.",
            "Bende vaktim yok.",
            "Bizde böyle yaparız.",
            "Kitap sende olsun.",
            "Sizde kalın.",
            "Onlarda çocuklar erken yatarlar.",
            "Kapıda bekleyin.",
            "Hiçbir dosya seçilmedi."
        ]
    },
    "suffix written apart": {
        "hit": [
            "Toplantı Ankara' da yapılacak.",
            "Dosyayı Drive’ dan açın.",
            "Kodu Ali' ye gönderin.",
            "Proje sayesin de hızlandı."
        ],
        "miss": [
            "Toplantı Ankara'da yapılacak.",
            "Dosyayı Drive’dan açın.",
            "'Ayarlar' da aynı seçenek var.",
            "Ankara'daki ofisi seçin.",
            "Mimari çizimleri Ece'ye gönderin.",
            "Proje sayesinde hızlandı."
        ]
    },
    "wrong suffix after apostrophe": {
        "hit": [
            "Toplantı 13.00'da başlayacak.",
            "Ekip 2024'de kuruldu.",
            "Yeni cache'ı temizleyin.",
            "Kodu GitHub'de paylaşın."
        ],
        "miss": [
            "Toplantı 13.00'te başlayacak.",
            "Ekip 2024'te kuruldu.",
            "Sürüm 4.17.0'daki hata giderildi.",
            "Yeni cache'i temizleyin.",
            "Kodu GitHub'da paylaşın."
        ]
    },
    "te/ta written apart": {
        "hit": [
            "Kitap ta var.",
            "Sepet te boş.",
            "Bekleyip te görün."
        ],
        "miss": [
            "Sepette iki ürün var.",
            "Kitap da var.",
            "Ahmet'te kalsın.",
            "Kitap ta kendisi.",
            "Ankara'da kalın.",
            "Sudaki taş görünüyor."
        ]
    },
    "ki written attached": {
        "hit": [
            "Biliyorumki süre doldu.",
            "Geldimki herkes çıkmış.",
            "Dediki yarın gelecek.",
            "Demekki kod yanlış.",
            "Umarımki beğenirsiniz.",
            "Gittiki dönmedi.",
            "Öyleki ekrana sığmıyor."
        ],
        "miss": [
            "Biliyorum ki süre doldu.",
            "Evdeki yazıcıyı seçin.",
            "Yarınki toplantı iptal.",
            "Benimki daha eski.",
            "Şimdiki sürüm 2.0.",
            "Sudaki yansımayı kırpın.",
            "Belki yarın gelir.",
            "Halbuki dosya açıktı.",
            "Sanki donmuş gibi.",
            "Mademki kaydettiniz, çıkabilirsiniz.",
            "Önceki ve sonraki sayfa.",
            "Bugünkü hedef tamam.",
            "Kedi ve kadı resimleri.",
            "Ankara'daki ofis.",
            "Mantıki bir sıra."
        ]
    },
    "ki written apart": {
        "hit": [
            "Evde ki yazıcıyı seçin.",
            "Ankara'da ki ofis açık.",
            "Bugün ki toplantı ertelendi.",
            "Oysa ki dosyayı kaydetmiştik.",
            "Madem ki hazırsınız, başlayalım."
        ],
        "miss": [
            "Evdeki yazıcıyı seçin.",
            "Öyle bir yolda ki gören şaşırır.",
            "Elbette ki haklısınız.",
            "Bu ifade ki anlamı taşır.",
            "Bugünkü toplantı ertelendi."
        ]
    },
    "wrong -ki spelling": {
        "hit": [
            "Dünki güncelleme sorunları çözdü.",
            "Bugünki toplantıya katılın."
        ],
        "miss": [
            "Dünkü güncelleme sorunları çözdü.",
            "Bugünkü toplantıya katılın.",
            "Yarınki sürümde yeni tema var."
        ]
    },
    "question particle attached": {
        "hit": [
            "Yarın gelecekmi?",
            "Bu doğrumu?",
            "Silmek istediğinize eminmisiniz?",
            "Ekte dosya varmı?",
            "Yükleme bitiyormu?",
            "Kaydedebilirmiyim?",
            "Böyle olmazmı?",
            "Kodu gördünmü?",
            "Yarın gelirmi?",
            "Yedek geldimi?",
            "İşlem oldumu?"
        ],
        "miss": [
            "Yarın gelecek mi?",
            "Bu doğru mu?",
            "Durumu kontrol edin.",
            "Kimi seçtiniz?",
            "Mimari belgeyi açın.",
            "Yirmi dosya seçildi.",
            "Paket yarın gelecekmiş.",
            "Kedi ve kadı resimleri.",
            "Ankara'da mısınız?",
            "Evdeki dosya hazır mı?",
            "Varmış.",
            "Adımı ve resmimi değiştirin.",
            "Kodumu mu kopyaladın?",
            "Mermi sesi duyuldu.",
            "Alarmı kapat.",
            "Platformu seçin.",
            "Hangi platformu?"
        ]
    },
    "question particle split": {
        "hit": [
            "Toplantıya gelecek mi sin?",
            "Bu saat uygun mu dur?",
            "Yarın hazır mı yız?"
        ],
        "miss": [
            "Toplantıya gelecek misin?",
            "Bu saat uygun mudur?",
            "Mi sesi ince ünlü taşır."
        ]
    },
    "wrong question particle": {
        "hit": [
            "Yeni okul mi açıldı?",
            "Bu bilgi doğru mi?",
            "Yedek dosya var mu?",
            "Güncelleme geliyor mı?"
        ],
        "miss": [
            "Yeni okul mu açıldı?",
            "Bu bilgi doğru mu?",
            "Yedek dosya var mı?",
            "Saat mi durdu?",
            "Kontrol mü edildi?"
        ]
    },
    "tdk spelling": {
        "hit": [
            "Herşey yolunda.",
            "Burada bir çok seçenek var.",
            "Bunu daha önce farkettim.",
            "Ekipler işbirliği yapıyor.",
            "Güncel dökümanları okuyun."
        ],
        "miss": [
            "Her şey yolunda.",
            "Burada birçok seçenek var.",
            "Bunu daha önce fark ettim.",
            "Ekipler iş birliği yapıyor.",
            "Güncel dokümanları okuyun."
        ]
    },
    "stock phrase": {
        "hit": [
            "Karanlık modu duyurmaktan heyecan duyuyoruz.",
            "Paylaşılan listeleri sizlerle buluşturmaktan mutluluk duyuyoruz.",
            "Çevrimdışı aramayı size sunmaktan gurur duyuyoruz.",
            "Yeni bir güncellemeyle karşınızdayız.",
            "Takvimdeki yeniliklerle karşınızdayız!",
            "Memnuniyetiniz bizim önceliğimizdir.",
            "MEMNUNİYETİNİZ ÖNCELİĞİMİZ.",
            "Önerileriniz bizim için çok değerli.",
            "Geri bildirimleriniz bizim için önemli.",
            "Yaşanan aksaklıktan dolayı özür dileriz.",
            "Özür dileriz.",
            "Arama yeniden çalışıyor (gecikme için özür dileriz).",
            "Şunu belirtmek gerekir ki kod tek kullanımlık.",
            "Vurgulamak önemlidir ki bu işlem ücretli.",
            "Unutulmamalıdır ki bağlantı yarın kapanır.",
            "Şifreler söz konusu olduğunda dikkat şart.",
            "Günümüz dünyasında zaman değerli.",
            "Günümüzün hızla değişen dünyasında gündemi yakalayın.",
            "Dijitalleşen çağımızda hız kazanın.",
            "Bu bağlamda renkleri yeniledik.",
            "Bu çerçevede izinleri daralttık.",
            "Bu doğrultuda seçim yapın.",
            "Bahsi geçen satırı silin.",
            "Boyut göz önünde bulundurulduğunda aktarım uzun sürer.",
            "Bununla birlikte iki sorun kaldı.",
            "Öte yandan arama hızlandı.",
            "Buna ek olarak PIN isteyin.",
            "Sonuç olarak başvurular kapandı.",
            "Son tahlilde iki yol var.",
            "Özetlemek gerekirse yayın bitti.",
            "Genel bir değerlendirme yapıldığında süre uzadı.",
            "İşte tam da bu noktada arama devreye girer.",
            "Asıl önemli olan şey şudur ki süre doldu.",
            "Ekran son derece sade.",
            "Bu adım oldukça önemli.",
            "Kodu saklamak oldukça önemlidir.",
            "Süre dikkat çekici bir şekilde kısaldı.",
            "Hızın etkisi yadsınamaz.",
            "Bu fark inkâr edilemez.",
            "Bu sonuç başarının en büyük kanıtıdır.",
            "Bu artış ilginin en büyük göstergesidir.",
            "Grafikleri derinlemesine inceleyelim.",
            "Verileri mercek altına alıyoruz.",
            "Geniş bir yazı tipi yelpazesi var.",
            "Filtreler zengin bir mozaik sunar.",
            "Ses kusursuz bir şekilde aktarılır.",
            "Titizlikle hazırlanmış listeleri deneyin.",
            "Şehrin kalbinde yer alan oteli bulun.",
            "Planlamada bütüncül bir yaklaşım benimsedik.",
            "Takımlar sinerji yaratıyor.",
            "Bu bir paradigma değişimi.",
            "Çığır açan ayarları keşfedin.",
            "Bu sürüm bir dönüm noktasıdır.",
            "Bu güncelleme bir kilometre taşı.",
            "Aracın potansiyelini ortaya çıkarın.",
            "Potansiyelinizi ortaya çıkarın.",
            "Tam potansiyelinize ulaşın.",
            "Çizimlerinizi bir üst seviyeye taşıyın.",
            "Bu sürüm âdeta bir devrim.",
            "Oyunun kurallarını değiştiren takvim.",
            "Notlar için tek durak noktası.",
            "İhtiyaçlarınıza göre özel olarak tasarlanmış kısayollar.",
            "Zamandan ve paradan tasarruf edin.",
            "Başlamaya hazır mısınız?",
            "Fırsattan istifade etmek için kaydolun.",
            "Veriyi kaldıraç olarak kullanmak istiyoruz.",
            "Bu araç günlük işinizi hızlandırır; bunun yanı sıra hata riskini azaltır.",
            "Dürüst olmak gerekirse kurulum oldukça basit.",
            "Bildiğiniz üzere yedekleme güvenliği sağlar.",
            "Tüm bunlar göz önüne alındığında yeni plan daha uygun.",
            "Yeni özellikler masaya getiriyor.",
            "Günün sonunda önemli olan hız.",
            "Sorunuz olursa aramaktan çekinmeyin.",
            "Kodu hemen denemek için sabırsızlanıyoruz.",
            "Ayarların doğru olduğundan emin olun.",
            "Uygulama verileri hızlı bir şekilde kaydeder.",
            "Sizin için vazgeçilmez bir araç hâline gelecek.",
            "Ekibimiz haftalık sprint için aksiyon aldı.",
            "Bu özellik adeta bir kılavuz gibi çalışır.",
            "İşte asıl mesele zaman yönetimi.",
            "Önemle belirtmek gerekir ki yedekler silinmez.",
            "Şüphesiz ki yeni düzen çok daha sade.",
            "Binlerce şablon, filtre ve çok daha fazlası!",
            "Olay güdümlü yapı yerine düz bir kuyruk kurun.",
            "Tek tıkla hayalinizdeki sayfayı oluşturun.",
            "Değişim kaçınılmazdır, yeni düzene geçin.",
            "Küçük işletmelerden dev şirketlere kadar herkes kullanır.",
            "Ürünü geri iade edebilirsiniz."
        ],
        "miss": [
            "Karanlık mod eklendi.",
            "Listelerinizi artık paylaşabilirsiniz.",
            "Sonuçları duyurmaktan sorumluyuz.",
            "Sizi yeniden görmekten mutluluk duyuyoruz.",
            "Yeni güncellemeyle takvim çevrimdışı çalışıyor.",
            "Önceliğimiz kayıp dosyaları kurtarmak.",
            "Memnuniyetinizi ankette belirtebilirsiniz.",
            "Önerilerinizi destek formundan iletebilirsiniz.",
            "Bu çizimler bizim için çok değerli.",
            "Görüşleriniz bizim için önemli bir veri kaynağı.",
            "Memnuniyetiniz bizim önceliğimiz olduğu için anketi kısa tuttuk.",
            "Anlayışınız için teşekkür ederiz.",
            "Yaşanan aksaklık giderildi.",
            "“Özür dileriz” ifadesini kaldırın.",
            "Süreyi belirtmek gerekir.",
            "Kodu yanınıza almayı unutmayın.",
            "Bu işlemde kesinti söz konusu değil.",
            "Çocukların dünyasında oyunun yeri ayrı.",
            "Günümüz bilim insanlarının notlarını okuyun.",
            "Sözcüğü bağlamda görün.",
            "Fotoğrafı bu çerçeveye sürükleyin.",
            "Geçen hafta iki satır silindi.",
            "Ekranı göz önünde tutun.",
            "İkinci dosyayı bununla birlikte gönderin.",
            "Bir yandan dinlerken öte yandan not alın.",
            "Dosyayı ek olarak gönderin.",
            "Arama sonuç olarak tek satır döndürür.",
            "Son tahlil sonucu geldi.",
            "Metni özetlemek için dokunun.",
            "Bu noktada sola dönün.",
            "Önemli olan süreyi aşmamak.",
            "Son dereceyi termometreden okuyun.",
            "Bu adım önemli.",
            "Tuşlar oldukça büyük.",
            "Dikkat çekici renkler seçin.",
            "Ödemeyi inkâr etti.",
            "Fiş, ödemenin kanıtıdır.",
            "Grafikleri inceleyin.",
            "Mercek ayarlarını açın.",
            "Yelpazeyi kapatın.",
            "Mozaik filtresini seçin.",
            "Ekranın pürüzsüz yüzünü silin.",
            "Listeyi özenle saklayın.",
            "Kalbinde yer alan damarı gösterin.",
            "Haritaya yaklaşın.",
            "Değişimi grafikte görün.",
            "Klasörü açan kişiyi bulun.",
            "Yol kenarında bir kilometre taşı var.",
            "Rotanın dönüm noktasını seçin.",
            "Pilin kapasitesini ölçün.",
            "Dosyayı bir üst klasöre taşıyın.",
            "Sanayi Devrimi sergisi açıldı.",
            "Oyunun kurallarını okuyun.",
            "Bir durak kaldı.",
            "Kısayolları ihtiyaçlarınıza göre sıralayın.",
            "Pilden tasarruf edin.",
            "Dosyalar hazır mı?",
            "İndirimden yararlanmak için kaydolun.",
            "Çubuğu kaldıraç olarak kullanmak mümkün.",
            "Ayarlardan bildirimleri açabilirsiniz.",
            "“Bu bağlamda” yerine ne yazılır?",
            "Metinde `son derece` ifadesini arayın.",
            "Günün sonunda eve döndük.",
            "Yeni önerileri masaya yatırdık.",
            "Bize telefonla ulaşabilirsiniz.",
            "Dosyaları hızla kaydeder.",
            "Ayarları kontrol etmek için menüyü açın."
        ]
    }
}
