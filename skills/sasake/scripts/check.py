# /// script
# requires-python = ">=3.10"
# dependencies = ["wordfreq>=3.1"]
# ///
"""Compare candidate words by real use in one language.

    uv run check.py --lang tr "platform|site" "ölçülen|hesaplanan"
    uv run check.py --lang en --store us "note taking|notes"

Each argument is a set of candidates separated by '|'. For every candidate it prints:
  zipf   wordfreq frequency (0-8, +1 = about 10x more common). Broad but frozen in 2021.
  wiki   hits in the current Wikipedia of that language (official API, always fresh).
  sug    search autocomplete per engine: g Google, b Bing, y Yandex, a Baidu, n Naver,
         d DuckDuckGo (fallback). Each language asks the engines its people use:
         ru/kk/be Yandex, zh Baidu, ko Naver, tr Google+Yandex, others Google+Bing.
  store  App Store search hints for --store <country> (store listings only).
The winner is marked with *. When the zipf gap is under 0.3 the result is a close call (~):
decide by meaning, then by wiki and sug.

Network answers are cached for 30 days in ~/.cache/sasake. Any source that fails is
shown as '-' and the rest still count; --offline uses wordfreq only.

    uv run check.py --lang tr --scan Localizable.xcstrings CHANGELOG.md

--scan marks sentence shapes that read as machine-written or translated (see
references/sentences.md): dashes, contrast and negation shapes (en, tr), a short question
answered in the same text, a sentence over 20 words with more than two commas. It only warns.
"""
from __future__ import annotations

import argparse, hashlib, json, os, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

from wordfreq import zipf_frequency

CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "sasake"
TTL = 30 * 86400
UA = "sasake/0.1 (+https://github.com/erayendes/sasake)"
NEAR = 0.3
# App Store storefront ids; pass --storefront for a country that is not listed.
STOREFRONTS = {
    "us": 143441, "gb": 143444, "ca": 143455, "au": 143460, "in": 143467, "de": 143443,
    "at": 143445, "ch": 143459, "fr": 143442, "es": 143454, "mx": 143468, "it": 143450,
    "nl": 143452, "br": 143503, "pt": 143453, "tr": 143480, "ru": 143469, "pl": 143478,
    "se": 143456, "jp": 143462, "kr": 143466, "cn": 143465, "tw": 143470, "sa": 143479,
    "ae": 143481, "id": 143476,
}
# Default search region per language, so results are not skewed by the caller's location.
REGION = {"en": "us", "tr": "tr", "de": "de", "fr": "fr", "es": "es", "it": "it", "pt": "br", "nl": "nl",
          "pl": "pl", "sv": "se", "ru": "ru", "ja": "jp", "ko": "kr", "zh": "cn", "ar": "sa", "id": "id"}
_last_call = 0.0


def fetch(url: str, headers: dict | None = None) -> bytes | None:
    """GET with a 30-day disk cache, a polite delay and one retry on 429/5xx."""
    global _last_call
    key = CACHE / hashlib.sha256((url + json.dumps(headers or {})).encode()).hexdigest()
    if key.exists() and time.time() - key.stat().st_mtime < TTL:
        return key.read_bytes()
    for attempt in range(2):
        time.sleep(max(0.0, 0.4 - (time.time() - _last_call)))
        _last_call = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=6) as r:
                body = r.read()
            CACHE.mkdir(parents=True, exist_ok=True)
            key.write_bytes(body)
            return body
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or attempt:
                return None
            time.sleep(2)
        except Exception:
            return None
    return None


BROWSER = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 Chrome/120 Safari/537.36"}


def _opensearch(body: bytes) -> list[str]:
    return json.loads(body.decode("utf-8", "replace"))[1]


# Autocomplete engines: (url builder, parser). Each returns what people type into that engine now.
ENGINES = {
    "google": (lambda q, l, r: (f"https://suggestqueries.google.com/complete/search?client=firefox&hl={l}&gl={r}&q={q}", None),
               _opensearch),
    "bing": (lambda q, l, r: (f"https://api.bing.com/qsonhs.aspx?type=cb&mkt={l}-{r.upper()}&q={q}", BROWSER),
             lambda b: [s["Txt"] for res in json.loads(b)["AS"].get("Results", []) for s in res["Suggests"]]),
    "yandex": (lambda q, l, r: (f"https://suggest.yandex.com/suggest-ff.cgi?uil={l}&part={q}", BROWSER), _opensearch),
    "baidu": (lambda q, l, r: (f"https://suggestion.baidu.com/su?action=opensearch&ie=utf-8&wd={q}", BROWSER), _opensearch),
    "naver": (lambda q, l, r: (f"https://ac.search.naver.com/nx/ac?st=100&r_format=json&q_enc=UTF-8&r_enc=UTF-8&q={q}", BROWSER),
              lambda b: [i[0] for i in json.loads(b)["items"][0]]),
    "duckduckgo": (lambda q, l, r: (f"https://duckduckgo.com/ac/?type=list&kl={r}-{l}&q={q}", BROWSER), _opensearch),
}
# The engines people in that language actually use, most used first. DuckDuckGo is the fallback.
LANG_ENGINES = {"ru": ["yandex", "google"], "uk": ["google", "yandex"], "kk": ["yandex", "google"],
                "be": ["yandex", "google"], "tr": ["google", "yandex"], "zh": ["baidu", "bing"],
                "ko": ["naver", "google"]}
DEFAULT_ENGINES = ["google", "bing"]
SHORT = {"google": "g", "bing": "b", "yandex": "y", "baidu": "a", "naver": "n", "duckduckgo": "d"}


def suggestions(term: str, lang: str, region: str, engines: list[str]) -> dict[str, list[str]]:
    """Autocomplete from each engine that answers; DuckDuckGo only if none of them does."""
    q = urllib.parse.quote(term)
    out = {}
    for name in engines + (["duckduckgo"] if "duckduckgo" not in engines else []):
        if name == "duckduckgo" and out:
            break
        build, parse = ENGINES[name]
        url, headers = build(q, lang, region)
        body = fetch(url, headers)
        try:
            if body:
                out[name] = parse(body)
        except Exception:
            pass
    return out


def wiki_hits(term: str, lang: str) -> int | None:
    params = urllib.parse.urlencode({"action": "query", "list": "search", "srsearch": f'"{term}"',
                                     "srlimit": 1, "srinfo": "totalhits", "format": "json"})
    body = fetch(f"https://{lang}.wikipedia.org/w/api.php?{params}")
    try:
        return json.loads(body)["query"]["searchinfo"]["totalhits"] if body else None
    except Exception:
        return None


def store_hints(term: str, storefront: int) -> list[str] | None:
    q = urllib.parse.quote(term)
    body = fetch(f"https://search.itunes.apple.com/WebObjects/MZSearchHints.woa/wa/hints?clientApplication=Software&term={q}",
                 {"X-Apple-Store-Front": f"{storefront}-1,32", "User-Agent": "iTunes/12.12 (Macintosh; OS X 14.0)"})
    if not body:
        return None
    import plistlib
    try:
        return [h["term"] for h in plistlib.loads(body).get("hints", [])]
    except Exception:
        return None


def zipf(term: str, lang: str) -> float | None:
    """wordfreq score, or None when the language needs the CJK tokenizers (zh, ja, ko)."""
    try:
        return zipf_frequency(term, lang)
    except ModuleNotFoundError:
        return None


def pick(rows: list[dict]) -> tuple[str, bool]:
    """Winner by zipf; inside a close call (or without zipf), by Wikipedia hits, then suggestion count."""
    z = lambda r: r["zipf"] or 0.0
    ranked = sorted(rows, key=z, reverse=True)
    known = all(r["zipf"] is not None for r in rows)
    if len(ranked) < 2 or (known and z(ranked[0]) - z(ranked[1]) >= NEAR):
        return ranked[0]["term"], False
    top = [r for r in ranked if not known or z(ranked[0]) - z(r) < NEAR]
    best = max(top, key=lambda r: (r["wiki"] or 0, sum(map(len, (r["sug"] or {}).values()))))
    return best["term"], True


# Sentence shapes a script can see (references/sentences.md). Each match is a warning, not a verdict.
SHAPES = {
    "any": [(r"\s[—–]\s|—", "dash"),
            (r"(^|[.!?]\s+)\S+(\s\S+){0,2}\?\s+\w", "question, then answer")],
    "en": [(r"\bnot (just|only|merely)\b|\b(isn't|is not|not)\b[^.?!,]{0,60},\s*(but|it's|it is)\b", "contrast"),
           (r"(\b(no|without|zero)\b[^.?!]*){2}", "negation list")],
    "tr": [(r"\bdeğil(dir)?,\s*\w|\b(sadece|yalnızca)\b[^.?!]*\bdeğil\b", "contrast"),
           (r"(\b(yok|olmadan)\b[^.?!]*){2}|(\w+s[ıiuü]z\b[^.?!]*){2}", "negation list")],
}


def texts(path: str) -> list[str]:
    """Every string of a JSON file (.xcstrings, .arb, locales), otherwise every line outside code and tables."""
    raw = Path(path).read_text(encoding="utf-8")
    try:
        data = json.loads(raw)
    except ValueError:
        out, code = [], False
        for line in raw.splitlines():
            if line.lstrip().startswith("```"):
                code = not code
            elif line.strip() and not code and not line.lstrip().startswith("|"):
                out.append(line.strip())
        return out
    out, stack = [], [data]
    while stack:
        v = stack.pop()
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, (dict, list)):
            stack.extend(v.values() if isinstance(v, dict) else v)
    return out


def marks(text: str, lang: str) -> list[str]:
    text = re.sub(r"`[^`]*`", "code", text)
    text = re.sub(r'"[^"]*"|“[^”]*”|«[^»]*»|„[^“”]*[“”]', '"".', text)  # a quotation is not ours to rewrite; it also ends the sentence
    found = [label for rx, label in SHAPES["any"] + SHAPES.get(lang, []) if re.search(rx, text, re.I)]
    if any(len(s.split()) > 20 and s.count(",") > 2 for s in re.split(r"(?<=[.!?])\s+", text)):
        found.append("long sentence, many commas")
    return found


def scan(paths: list[str], lang: str) -> None:
    n = 0
    for path in paths:
        for t in texts(path):
            if found := marks(t, lang):
                n += 1
                print(f"{path}: {', '.join(found)}: {t[:120]}")
    print(f"{n} marked. Rewrite each from its meaning, or keep it if it is right (references/sentences.md)." if n else "No marks. Still read the text out loud.")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252 and fail on ğ, ş, ı
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lang", required=True, help="ISO 639-1 language code: tr, en, de, ...")
    p.add_argument("--store", metavar="COUNTRY", help="also check App Store search hints, e.g. us, tr, de")
    p.add_argument("--storefront", type=int, help="App Store storefront id for a country not in the list")
    p.add_argument("--region", help="search region for autocomplete (default: the language's main country)")
    p.add_argument("--engines", help="comma list overriding the language's engines: google,bing,yandex,baidu,naver,duckduckgo")
    p.add_argument("--offline", action="store_true", help="wordfreq only, no network")
    p.add_argument("--scan", nargs="+", metavar="FILE", help="mark sentence shapes in these files instead")
    p.add_argument("sets", nargs="*", help='candidate sets: "word a|word b"')
    a = p.parse_args()
    if a.scan:
        return scan(a.scan, a.lang)
    if not a.sets:
        p.error("give candidate sets or --scan FILE")
    sf = a.storefront or (STOREFRONTS.get(a.store.lower()) if a.store else None)
    if a.store and not sf:
        p.error(f"unknown store country {a.store!r}; pass --storefront <id>")

    region = (a.region or (a.store if a.store else REGION.get(a.lang, a.lang))).lower()
    engines = a.engines.split(",") if a.engines else LANG_ENGINES.get(a.lang, DEFAULT_ENGINES)
    if unknown := [e for e in engines if e not in ENGINES]:
        p.error(f"unknown engine(s): {', '.join(unknown)}")
    for s in a.sets:
        rows = []
        for term in (t.strip() for t in s.split("|") if t.strip()):
            sug = None if a.offline else suggestions(term, a.lang, region, engines)
            rows.append({
                "term": term,
                "zipf": zipf(term, a.lang),
                "wiki": None if a.offline else wiki_hits(term, a.lang),
                "sug": sug or None,
                "store": store_hints(term, sf) if sf and not a.offline else None,
            })
        win, near = pick(rows)
        for r in rows:
            mark = ("~" if near else "*") if r["term"] == win and len(rows) > 1 else " "
            wiki = "-" if r["wiki"] is None else f"{r['wiki']}"
            sug = "-" if r["sug"] is None else " ".join(f"{SHORT[e]}{len(v)}" for e, v in r["sug"].items())
            zf = "   -" if r["zipf"] is None else f"{r['zipf']:4.2f}"
            line = f"{mark} {r['term']:<28} zipf {zf}  wiki {wiki:>7}  sug {sug:<7}"
            if sf:
                line += f"  store {'-' if r['store'] is None else len(r['store'])}"
            examples = r["store"] if sf and r["store"] else next((v for v in (r["sug"] or {}).values() if v), None)
            if examples:
                line += "  e.g. " + ", ".join(examples[:3])
            print(line)
        if near:
            print("  ~ close call: decide by meaning first")
        if any(r["zipf"] is None for r in rows):
            print('  zipf needs the CJK tokenizers: uv run --with "wordfreq[cjk]" check.py ...')
        print()


if __name__ == "__main__":
    main()
