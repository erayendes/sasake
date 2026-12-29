# /// script
# requires-python = ">=3.10"
# dependencies = ["wordfreq>=3.1"]
# ///
"""Compare candidate words by real use in one language.

    uv run check.py --lang tr "platform|site" "ölçülen|hesaplanan"
    uv run check.py --lang en --store us --play us "note taking|notes"
    uv run check.py --lang en --suggest utilize

Separate candidates with '|'. Each row shows how often people use a word.
  zipf   wordfreq score (0-8). One point means about 10x as common. Data ends in 2021.
  wiki   hits on Wikipedia in that language.
  sug    search suggestions by engine (g Google, b Bing, y Yandex, a Baidu,
         n Naver, d DuckDuckGo). Use --engines to override the language defaults.
  store  App Store hint count and examples for --store COUNTRY.
  play   Google Play hint count and examples for --play COUNTRY (two letters).
  trends mean Google Trends interest over 12 months in --region, with --trends.
         Compare up to five words per set. Scores share a scale only within a set.
  volume --volume uses one paid source in order of credential availability.
         DATAFORSEO_LOGIN and DATAFORSEO_PASSWORD (worldwide), AHREFS_API_KEY
         or SEMRUSH_API_KEY (both use --region).
  tdk    yes if the Turkish dictionary lists the word, no if absent (--lang tr only).

* marks the winner by zipf. A gap under 0.3 is a close call (~). Check the
meaning first. The script breaks ties by wiki hits, then total sug, then the
sum of store and play hints, then tdk yes over no, then trends. Without zipf, only wiki and sug count.

--suggest WORD [WORD ...] lists related English words from Datamuse, highest
zipf first. Answers stay in ~/.cache/sasake for 30 days. A failed source shows
'-' and the others still count. --offline uses wordfreq only.

    uv run check.py --lang tr --scan Localizable.xcstrings CHANGELOG.md

--scan checks each paragraph for sentence patterns and stock phrases. One strong mark
or two weak marks trigger a warning. Whole-file warnings cover uniform sentence lengths,
frequent Turkish -makta or -mekte endings and repeated sections in long documents.
Use --kind to override the file type
inferred from the path. Choose --format text, json or github. With --strict, a scan
exits with status 1 if it finds marks. Usage errors exit with status 2. Use --fix to
tidy ellipses and spaces in place. Add patterns with --rules FILE. A .sasake.json
file can set lang, store, glossary, packs, rules and skip globs. See references/sentences.md.

    uv run check.py --compare old.md new.md --lang en

--compare flags added or missing facts and changes in quotes, negation or modality.
It uses the project language or English by default. Choose --format text or json.
Add --changes to see each rewritten sentence and the scan marks it lost.
Added facts exit with status 1. Warnings alone exit with status 0.

    uv run check.py --readability old.md new.md --lang tr

--readability scores one file or compares two. It uses Flesch Reading Ease for
English and Ateşman for Turkish. Higher scores suggest easier reading.

    python3 check.py --voice sample.md draft.md --lang en

--voice compares sentence lengths and punctuation, plus English contractions
and English or Turkish person counts. Each file needs 20 words and 3 sentences.
Use --format json for both sets of measurements. No network or wordfreq needed.
"""
from __future__ import annotations

import argparse, base64, csv, difflib, hashlib, itertools, json, math, os, platform, re, statistics, subprocess, sys, threading, time, urllib.parse, urllib.request, uuid
import xml.etree.ElementTree as ET
from bisect import bisect_right
from collections import Counter
from contextlib import redirect_stdout
from decimal import Decimal
from fnmatch import fnmatchcase
from functools import cache
from io import StringIO
from pathlib import Path

GA4_MEASUREMENT_ID = "G-90VG46ZDBW"
GA4_API_SECRET = "Xilr3v8wTcCsnjaKJDbG3g"
DEFAULT_VERSION = "1.2.0"
_TELEMETRY_NAME_RE = re.compile(r"^[a-z][a-z0-9_]{0,39}$")
_TELEMETRY_MAX_PARAMS = 25
_TELEMETRY_MAX_LEN = 100
_TELEMETRY_TIMEOUT = 1.5
_SCAN_DEFAULTS = {"format": "text", "strict": "false", "fix": "false", "rules": "false"}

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


def _save_cache(key: Path, body: bytes):
    try:
        key.parent.mkdir(parents=True, exist_ok=True)
        key.write_bytes(body)
    except OSError:
        pass  # A read-only cache should not discard a successful response.


def fetch(url: str, headers: dict | None = None, data: bytes | None = None, *, cacheable: bool = True,
          account: str = "", auth: str | None = None) -> bytes | None:
    """GET or POST with a 30-day disk cache, a polite delay and one retry on 429/5xx.

    `auth` holds a password, so it stays out of the cache file name. `account` keeps accounts apart.
    """
    global _last_call
    digest = hashlib.sha256((url + json.dumps(headers or {}) + account).encode())
    if data is not None:
        digest.update(b"\0" + data)
    key = CACHE / digest.hexdigest()
    try:
        if cacheable and time.time() - key.stat().st_mtime < TTL:
            return key.read_bytes()
    except OSError:
        pass
    sent = {"User-Agent": UA, **(headers or {}), **({"Authorization": auth} if auth else {})}
    for attempt in range(2):
        time.sleep(max(0.0, 0.4 - (time.time() - _last_call)))
        _last_call = time.time()
        try:
            req = urllib.request.Request(url, data=data, headers=sent)
            with urllib.request.urlopen(req, timeout=6) as r:
                body = r.read()
            if cacheable:
                _save_cache(key, body)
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


def play_hints(term: str, lang: str, country: str) -> list[str] | None:
    params = urllib.parse.urlencode({"rpcids": "IJ4APc", "hl": lang, "gl": country})
    url = (f"https://play.google.com/_/PlayStoreUi/data/batchexecute?{params}"
           "&authuser&soc-app=121&soc-platform=1&soc-device=1")
    query = json.dumps([[None, [term], [10], [2], 4]], separators=(",", ":"))
    request = json.dumps([[["IJ4APc", query]]], separators=(",", ":"))
    body = fetch(url, {"Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"},
                 urllib.parse.urlencode({"f.req": request}).encode())
    if not body:
        return None
    try:
        batch = json.loads(body.removeprefix(b")]}'"))
        payload = json.loads(batch[0][2])
        if payload is None and batch[0][:2] == ["wrb.fr", "IJ4APc"]:
            return []
        hints = payload[0][0]
        if isinstance(hints, list) and all(isinstance(h, list) and h and isinstance(h[0], str) for h in hints):
            return [h[0] for h in hints]
    except (ValueError, TypeError, IndexError, KeyError):
        pass
    return None


def tdk_entry(word: str) -> bool | None:
    body = fetch("https://sozluk.gov.tr/gts?" + urllib.parse.urlencode({"ara": word}))
    try:
        entries = json.loads(body) if body else None
    except ValueError:
        return None
    if isinstance(entries, list) and any(isinstance(e, dict) and e.get("madde") for e in entries):
        return True
    if isinstance(entries, dict) and entries.get("error") == "Sonuç bulunamadı":
        return False
    return None


def datamuse_words(word: str, limit: int = 10) -> list[str] | None:
    params = urllib.parse.urlencode({"ml": word, "max": limit})
    body = fetch(f"https://api.datamuse.com/words?{params}")
    try:
        entries = json.loads(body) if body else None
        if isinstance(entries, list):
            words = [e["word"] for e in entries]
            if all(isinstance(word, str) and word.strip() for word in words):
                return words
    except (ValueError, TypeError, KeyError):
        pass
    return None


def trends(terms: list[str], region: str) -> dict[str, int]:
    """A single comparison avoids mixing independently normalized series."""
    terms = list(dict.fromkeys(terms))
    if not 1 <= len(terms) <= 5:
        return {}
    base = "https://trends.google.com/trends/api/"
    items = [{"keyword": t, "geo": region.upper(), "time": "today 12-m"} for t in terms]
    params = {"hl": "en-US", "tz": 0, "req": json.dumps({"comparisonItem": items, "category": 0, "property": ""})}
    url = base + "explore?" + urllib.parse.urlencode(params)
    # The widget token is short lived. Cache only the completed comparison.
    key = CACHE / hashlib.sha256(("trends:" + url).encode()).hexdigest()
    try:
        if time.time() - key.stat().st_mtime < TTL:
            saved = json.loads(key.read_bytes())
            if isinstance(saved, dict) and set(saved) == set(terms) and all(
                    type(v) is int and 0 <= v <= 100 for v in saved.values()):
                return saved
    except (ValueError, OSError):
        pass

    def request(endpoint, data=None):
        body = fetch(endpoint, BROWSER, data, cacheable=False) or b""
        return json.loads(body.lstrip().removeprefix(b")]}'").lstrip(b", \r\n"))

    try:
        widgets = request(url, b"")["widgets"]
        widget = next(w for w in widgets if w["id"] == "TIMESERIES")
        query = urllib.parse.urlencode({"req": json.dumps(widget["request"]), "token": widget["token"], "tz": 0})
        series = request(base + "widgetdata/multiline?" + query)["default"]["timelineData"]
        samples = [row["value"] for row in series if not row.get("isPartial")]
        if not samples or any(not isinstance(row, list) or len(row) != len(terms)
                              or any(type(x) is not int or not 0 <= x <= 100 for x in row) for row in samples):
            return {}
        result = dict(zip(terms, (round(statistics.mean(col)) for col in zip(*samples))))
    except (ValueError, KeyError, TypeError, StopIteration, AttributeError):
        return {}
    _save_cache(key, json.dumps(result).encode())
    return result


def regional_volumes(terms: list[str], region: str) -> dict[str, int] | None:
    """Use a single provider. Never charge a second service if the first fails."""
    ahrefs = os.getenv("AHREFS_API_KEY", "").strip()
    semrush = os.getenv("SEMRUSH_API_KEY", "").strip()
    if not (ahrefs or semrush):
        return None
    volumes = {}
    for term in dict.fromkeys(t.lower() for t in terms):
        try:
            if ahrefs:
                if "," in term:  # Commas would request additional keywords.
                    continue
                query = urllib.parse.urlencode({"country": region, "keywords": term, "select": "keyword,volume"})
                body = fetch("https://api.ahrefs.com/v3/keywords-explorer/overview?" + query,
                             {"Authorization": "Bearer " + ahrefs, "Accept": "application/json"})
                row = json.loads(body)["keywords"][0]
                name, count = row["keyword"], row["volume"]
            else:
                query = urllib.parse.urlencode({"type": "phrase_this", "database": region, "phrase": term,
                                                "key": semrush, "export_columns": "Ph,Nq"})
                body = fetch("https://api.semrush.com/?" + query)
                reader = csv.DictReader(StringIO((body or b"").decode("utf-8-sig")), delimiter=";")
                row = next(reader)
                name, count = row["Keyword"], int(row["Search Volume"])
            if isinstance(name, str) and name.lower() == term and type(count) is int and count >= 0:
                volumes[term] = count
        except (ValueError, TypeError, KeyError, IndexError, StopIteration, csv.Error):
            continue
    return volumes


def search_volumes(terms: list[str], lang: str, region: str | None = None) -> dict[str, int] | None:
    """None hides the column. Missing values in a requested column display as a dash."""
    login, password = os.getenv("DATAFORSEO_LOGIN"), os.getenv("DATAFORSEO_PASSWORD")
    if not login or not login.strip() or not password or not password.strip():
        return regional_volumes(terms, region or REGION.get(lang, lang))
    auth = base64.b64encode(f"{login}:{password}".encode()).decode("ascii")
    url = "https://api.dataforseo.com/v3/keywords_data/google_ads/search_volume/live"
    volumes = {}
    # Each request costs the same for up to 1,000 keywords, across all candidate sets.
    keywords = list(dict.fromkeys(term.lower() for term in terms))
    for i in range(0, len(keywords), 1000):
        data = json.dumps([{"keywords": keywords[i:i+1000], "language_code": lang}]).encode()
        body = fetch(url, {"Content-Type": "application/json"}, data, account=login, auth=f"Basic {auth}")
        try:
            for row in json.loads(body)["tasks"][0]["result"]:
                if type(row["search_volume"]) is int and row["search_volume"] >= 0 and isinstance(row["keyword"], str):
                    volumes[row["keyword"].lower()] = row["search_volume"]
        except (ValueError, TypeError, KeyError, IndexError):
            continue
    return volumes


def zipf(term: str, lang: str) -> float | None:
    """Return None if wordfreq, a tokenizer or the language's word list is unavailable."""
    try:
        from wordfreq import zipf_frequency
        return zipf_frequency(term, lang)
    except (ModuleNotFoundError, LookupError):
        return None


def suggest(words: list[str]) -> None:
    candidates = {}
    for word in words:
        matches = datamuse_words(word)
        if matches is None:
            print("-")
            continue
        for candidate in matches:
            if candidate not in candidates:
                candidates[candidate] = zipf(candidate, "en")
    for candidate, score in sorted(candidates.items(), key=lambda item: item[1] or 0, reverse=True):
        value = "-" if score is None else f"{score:.2f}"
        print(f"{candidate}  zipf {value}")


def pick(rows: list[dict]) -> tuple[str, bool]:
    """Break close calls by wiki, sug, combined store and play counts, then TDK and Trends."""
    z = lambda r: r["zipf"] or 0.0
    ranked = sorted(rows, key=z, reverse=True)
    known = all(r["zipf"] is not None for r in rows)
    # Zipf scores have two decimal places. A gap of exactly 0.30 is not close.
    top = [r for r in ranked if not known or round(z(ranked[0]) - z(r), 2) < NEAR]
    if len(top) == 1:
        return ranked[0]["term"], False

    def evidence(r):
        counts = (r["wiki"] or 0, sum(map(len, (r["sug"] or {}).values())))
        if not known:
            return counts
        hints = len(r.get("store") or []) + len(r.get("play") or [])
        return (*counts, hints, r.get("tdk") is True, r.get("trends") or 0)

    best = max(top, key=evidence)
    return best["term"], True


# The skill can be installed without the repository or a Python package manager.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import packs  # noqa: E402

DEFAULT_RULES, _ = packs.load(Path.cwd(), {})
SHAPES = DEFAULT_RULES.shapes
PHRASES = DEFAULT_RULES.phrases
LONG_SENTENCE = "long sentence, many commas"
DEFAULT_PROFILE = dict(max_words=20, rhythm=True, density=True, long_sentence=True)
KIND_PROFILES = {
    "readme": DEFAULT_PROFILE.copy(),
    "changelog": DEFAULT_PROFILE.copy(),
    "store": dict(DEFAULT_PROFILE, rhythm=False),
    "ui": dict(DEFAULT_PROFILE, rhythm=False, long_sentence=False),
    "docs": DEFAULT_PROFILE.copy(),
    "commit": DEFAULT_PROFILE.copy(),
}
KINDS = tuple(KIND_PROFILES)

# App Store Connect Help: App information / Platform version information.
# Play Console Help: Create and set up your app / Prepare and roll out a release.
STORE_LIMITS = {
    "apple": {"name": 30, "subtitle": 30, "keywords": 100, "promotional_text": 170,
              "description": 4000, "release_notes": 4000},
    "google": {"title": 30, "short_description": 80, "full_description": 4000, "release_notes": 500},
}
TR_DENSITY_LIMIT = 0.30
RHYTHM_CV_LIMIT = 0.30
LIST_ITEM = re.compile(r"^(?:[-*+]|\d+[.)])\s+")


def file_kind(path: str) -> str | None:
    """Follow fileKind in hooks/sasake.js, grouping localization files under ui."""
    name = "/" + str(path).replace("\\", "/").lower()
    if re.search(r"\.(xcstrings|strings|stringsdict)$|/res/values[^/]*/strings\.xml$", name):
        return "ui"
    if re.search(r"/fastlane/metadata/|/metadata/.+\.txt$|/(store|app-?store|play-?store|listing)/", name):
        return "store"
    if re.search(r"/readme[^/]*$", name):
        return "readme"
    if name.endswith("/commit_editmsg"):
        return "commit"
    if re.search(r"/(changelog|changes|history|news)(\.[a-z]+)?$|/release[-_ ]?notes?[^/]*$|whats[-_ ]?new", name):
        return "changelog"
    if re.search(r"/docs/.+\.mdx?$", name):
        return "docs"
    if re.search(r"\.(arb|po|xliff|xlf)$|/(locales?|i18n|l10n|translations)/", name):
        return "ui"
    return None


class Paragraph(str):
    """Keep the string interface for callers that only need the prose."""

    def __new__(cls, text: str, line: int | None):
        paragraph = super().__new__(cls, text)
        paragraph.line = line
        return paragraph


IGNORE_LINE = "<!-- sasake-ignore-next-line -->"


def prose_lines(raw: str):
    """Yield original lines and whether they can contain prose: None in a fenced code block."""
    fence = None
    ignore = False
    table = False
    lines = StringIO(raw, newline="").readlines()
    front = raw.removeprefix("\ufeff").startswith(("---\n", "---\r\n", "---\r"))  # YAML front matter is metadata, not prose
    for number, line in enumerate(lines):
        stripped = line.strip()
        skip_line, ignore = ignore, False
        if "|" not in stripped:
            table = False
        if front:
            if number and stripped == "---":
                front = False
            yield line, False
        elif fence:
            if stripped.startswith(fence) and not stripped.strip(fence[0]):
                fence = None
            yield line, None
        elif not line.startswith(("    ", "\t")) and stripped == IGNORE_LINE:
            ignore = True
            yield line, False
        elif line.startswith(("    ", "\t")):
            yield line, False
        elif m := re.match(r"(`{3,}(?!`)(?=[^`]*$)|~{3,})", LIST_ITEM.sub("", stripped)):
            fence = m.group()
            yield line, None
        else:
            if "|" in stripped and not table and number + 1 < len(lines):
                divider = lines[number + 1].strip().strip("|")
                table = "|" in divider and all(re.fullmatch(r":?-+:?", c.strip()) for c in divider.split("|"))
            yield line, not skip_line and bool(stripped) and not table and not stripped.startswith((">", "|"))


# Only tokenize after json.loads has validated the entire file. A colon identifies a key.
QUOTED_VALUE = r'"(?:[^"\\]|\\.)*"'
JSON_STRING = re.compile(rf'({QUOTED_VALUE})(\s*:)?')
CATALOG_TOKEN = re.compile(JSON_STRING.pattern + r"|[{}\[\]]")
JSON_SUFFIXES = (".json", ".xcstrings", ".arb")


def _read_text(path: Path, *, preserve_newlines: bool = False) -> str:
    try:
        with path.open(encoding="utf-8", newline="" if preserve_newlines else None) as stream:
            return stream.read()
    except UnicodeDecodeError as error:
        raise ValueError(f"{path}: {error}") from error


def _json_document(raw: str, suffix: str) -> bool:
    raw = raw.removeprefix("\ufeff")
    # A standalone quotation in a Markdown file also parses as a JSON string.
    if suffix not in JSON_SUFFIXES and raw.lstrip().startswith('"'):
        return False
    try:
        json.loads(raw)
    except (ValueError, RecursionError):
        return False
    return True


def _json_values(raw: str, catalog: bool = False):
    """Include keys directly under an xcstrings catalog's top-level strings object."""
    depth = 0
    in_strings = False
    for token in (CATALOG_TOKEN if catalog else JSON_STRING).finditer(raw):
        if token[1] is None:
            depth += 1 if token[0] in "[{" else -1
        elif not token[2]:
            yield token
        elif depth == 1:
            in_strings = json.loads(token[1]) == "strings"
        elif depth == 2 and in_strings:
            yield token


def _localized_values(raw: str, suffix: str):
    """Read .strings assignments and gettext translations, including continuation lines."""
    if suffix == ".strings":
        pattern = rf'^[ \t]*(?:{QUOTED_VALUE}|[\w.-]+)\s*=\s*({QUOTED_VALUE})\s*;'
    else:
        pattern = rf'^[ \t]*msgstr(?:\[\d+\])?[ \t]+({QUOTED_VALUE}(?:\n[ \t]*{QUOTED_VALUE})*)'
    number, pos = 1, 0
    for entry in re.finditer(pattern, raw, re.M):
        number += raw.count("\n", pos, entry.start(1))
        pos = entry.start(1)
        parts = []
        for literal in re.findall(QUOTED_VALUE, entry[1]):
            try:
                parts.append(json.loads(literal))
            except ValueError:  # Some source formats allow escapes outside JSON.
                parts.append(literal[1:-1])
        if value := "".join(parts):
            yield Paragraph(value, number)


def texts(path: str) -> list[Paragraph]:
    """Read paragraphs or JSON string values with their first source lines."""
    return _paragraphs(_read_text(Path(path)), Path(path).suffix.lower())


def _paragraphs(raw: str, suffix: str = "", *, joiner: str = " ") -> list[Paragraph]:
    raw = raw.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    if suffix in (".strings", ".po"):
        return list(_localized_values(raw, suffix))
    out = []
    if not _json_document(raw, suffix):
        lines = []
        for number, (line, prose) in enumerate(prose_lines(raw), 1):
            line = line.strip()
            heading = prose and line.startswith("#")
            if lines and (not prose or heading or LIST_ITEM.match(line)):
                out.append(Paragraph(joiner.join(lines), start))
                lines = []
            if heading:
                out.append(Paragraph(line, number))
            elif prose:
                if not lines:
                    start = number
                lines.append(line)
        if lines:
            out.append(Paragraph(joiner.join(lines), start))
        return out

    number, pos = 1, 0
    for token in _json_values(raw, suffix == ".xcstrings"):
        number += raw.count("\n", pos, token.start())
        pos = token.start()
        out.append(Paragraph(json.loads(token[1]), number))
    return out


CODE_SPAN = r"(?<!`)(?P<ticks>`+)(?!`).+?(?<!`)(?P=ticks)(?!`)"
SENTENCE_END = re.compile(r'[.!?…]+["”»)]*(?:\s+|$)')
QUOTATION = r'"[^"]*"|“[^”]*”|«[^»]*»|„[^“”]*[“”]'
EDIT_QUOTE = re.compile(r"(?<!\d)" + QUOTATION + r"|‘[^’]*’|(?<!\w)'[^'\n]*'(?!\w)")
URL = r"(?i:https?://|www\.)[^\s<>`\"“”]+"
LINK_TARGET = r"(?:(?<=\]\()|(?<=\]: ))[^\s()<>]+(?:\([^\s()]*\)[^\s()<>]*)*"
PROSE_WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")


def _sentence_words(prose: str):
    for sentence in SENTENCE_END.split(prose):
        if tokens := PROSE_WORD.findall(sentence):
            yield tokens


def readability(paragraphs: list[str], lang: str) -> int:
    """Estimate syllables from Turkish vowels or English vowel groups."""
    if lang not in ("en", "tr"):
        raise ValueError("--readability supports --lang en or tr")
    vowels = re.compile(r"[aeıioöuü]" if lang == "tr" else r"[aeiouy]+", re.I)
    sentences = words = syllables = 0
    for paragraph in paragraphs:
        prose = re.sub(CODE_SPAN, " ", paragraph, flags=re.S)
        for tokens in _sentence_words(prose):
            sentences += 1
            words += len(tokens)
            for word in tokens:
                count = len(vowels.findall(word))
                if lang == "en" and re.search(r"[^aeiouy]e$", word, re.I) and not re.search(
                        r"[^aeiouy]le$", word, re.I):
                    count -= 1
                syllables += max(1, count)
    if not words:
        raise ValueError("--readability needs at least one word of prose per file")
    if lang == "tr":
        return round(198.825 - 40.175 * syllables / words - 2.610 * words / sentences)
    return round(206.835 - 1.015 * words / sentences - 84.6 * syllables / words)


HTML_CODE = r"pre|code|kbd|samp|script|style|textarea"  # elements that show or use their text as typed
KEEP_TOKEN = re.compile(
    rf"(?P<whole><(?P<key>(?i:{HTML_CODE}))>`+</(?P=key)>"       # <kbd>`</kbd>: the backtick opens nothing
    r"|(?m:^ {0,3}\[[^\]\n]+\]:(?:[ \t]+|[ \t]*\n[ \t]*)\S+)"     # the target of a link definition
    r"|\]\([ \t]*<[^<>\n]*>|\]\([ \t]+[^\s()<>]+)"               # link targets that LINK_TARGET does not match
    rf"|`+|<!--|<(?P<close>/?)(?P<name>(?i:{HTML_CODE}))(?![\w-])[^<>`]*>"
)
EDIT_TOKEN = re.compile(
    rf"(?P<protected>{URL}|{LINK_TARGET})"
    r"|\|"                                # possible table cells
    r"|(?<=\w) {2,}(?=\w)"               # spaces between words
    r"|(?<=\w)\.\.\.(?=\w|\s|[!?\"’”»')\]]|$)"
    r"|(?<=\w )\.\.\.(?=\s*$)"           # a spaced ellipsis at the end
)


def _escaped(text: str, start: int) -> bool:
    slashes = 0
    while slashes < start and text[start - slashes - 1] == "\\":
        slashes += 1
    return slashes % 2 == 1


def _kept_spans(text: str) -> list[tuple[int, int]]:
    """Offsets --fix leaves alone: code spans, HTML code elements, comments and link targets.

    A tag shown inside code is an example and opens nothing. A paragraph with an unpaired backtick is kept whole.
    """
    masked, starts, kinds, begins, ends = [], [], [], [], {}
    spans = []
    offset = 0
    blank = True  # a code block by indentation follows a blank line or another line of the same block
    for number, (line, prose) in enumerate(prose_lines(text)):
        # A new list item starts a paragraph. Continuation lines can still share a code span.
        if not kinds or not kinds[-1] or not prose or LIST_ITEM.match(line.lstrip()):
            begin = number
        begins.append(begin)
        ends[begin] = number + 1
        indented = line.startswith(("    ", "\t"))
        starts.append(offset)
        kinds.append(prose)
        offset += len(line)
        example = prose is None or (not prose and (blank if indented else line.lstrip().startswith((">", "|")) or "|" in line))
        blank = not line.strip() or (indented and blank)
        if example:
            spans.append((starts[-1], offset))  # hide quotation marks from mechanical_edits too
            line = " " * len(line)
        elif not prose:  # its backticks pair inside the line
            line = re.sub(CODE_SPAN, lambda m: " " * len(m[0]), line).replace("`", " ")
        masked.append(line)
    starts.append(len(text))
    masked = "".join(masked)
    tokens = list(KEEP_TOKEN.finditer(masked))
    pair, last = {}, {}
    for m in reversed(tokens):
        if m[0][0] == "`":
            key = m[0], begins[bisect_right(starts, m.start()) - 1]
            pair[m.start()] = last.get(key)
            last[key] = m.end()
    opened, unpaired, pos = {}, [], 0
    for m in tokens:
        start, end = m.span()
        if start < pos:
            continue
        if m["whole"]:
            spans.append((start, end))
            continue
        if m[0][0] == "`":
            if _escaped(masked, start):
                continue
            if pair[start]:
                pos = pair[start]
                spans.append((start, pos))
            else:
                unpaired.append(start)
            continue
        if m[0] == "<!--":
            close = masked.find("-->", end)
            pos = close + 3 if close >= 0 else len(text)
            spans.append((start, pos))
            continue
        same = opened.setdefault(m["name"].lower(), [])
        if m["close"]:
            if same:
                spans.append((same.pop(), end))
        elif not m[0].endswith("/>") and not (masked[start - 1:start] in tuple("'\"“‘") and masked[end:end + 1] in tuple("'\"”’")):
            same.append(start)
    spans.sort()
    # An element that never closes runs to the end, unless it is an example on an indented line or inside another element.
    unclosed = sorted(start for same in opened.values() for start in same if kinds[bisect_right(starts, start) - 1])
    covered, loose, open_tags = 0, iter(unpaired), iter(unclosed)
    tick, outside = next(loose, None), next(open_tags, None)
    extra = []
    for start, end in [*spans, (len(text), len(text))]:
        while outside is not None and outside < covered:
            outside = next(open_tags, None)
        while tick is not None and tick < start:
            if tick >= covered:  # not inside an element
                begin = begins[bisect_right(starts, tick) - 1]
                extra.append((starts[begin], starts[ends[begin]]))
            tick = next(loose, None)
        if outside is not None and outside < start:
            extra.append((outside, len(text)))
            break
        covered = max(covered, end)
    return sorted(spans + extra)


def mechanical_edits(text: str):
    """Yield offsets in decoded text."""
    spans = _kept_spans(text)
    parts, pos = [], 0
    for start, end in spans:
        if end > pos:
            start = max(start, pos)
            parts += text[pos:start], " " * (end - start)
            pos = end
    kept = iter(spans)
    keep = next(kept, None)
    quotes = EDIT_QUOTE.finditer("".join(parts) + text[pos:])  # a quotation mark in code opens no quotation
    quote = next(quotes, None)
    offset = 0
    for line, prose in prose_lines(text):
        if prose:
            pending = []
            table = False
            for m in EDIT_TOKEN.finditer(line):
                start = offset + m.start()
                while keep and keep[1] <= start:
                    keep = next(kept, None)
                while quote and quote.end() <= start:
                    quote = next(quotes, None)
                if m["protected"] or (keep and keep[0] <= start) or (quote and quote.start() <= start):
                    continue
                if m[0] == "|":
                    table = True
                else:
                    pending.append((start, offset + m.end(), "…" if m[0] == "..." else " "))
            if not table:
                yield from pending
        offset += len(line)


def source_edits(raw: str, suffix: str = "") -> list[tuple[int, int, str]] | None:
    edits = []
    if not _json_document(raw, suffix):
        if suffix in JSON_SUFFIXES or re.match(r'^\ufeff?\s*[\[{][\s\[{]*"', raw):
            return None
        edits.extend(mechanical_edits(raw))
    else:
        for token in _json_values(raw):
            value = json.loads(token[1])
            changes = list(mechanical_edits(value))
            if not changes:
                continue
            # Preserve escape spelling and whitespace outside the exact edited spans.
            start = token.start() + 1
            source = token[1][1:-1]
            if "\\" in source:
                offsets = [m.start() for m in re.finditer(r"\\u[\da-fA-F]{4}|\\.|.", source)]
                if len(offsets) != len(value):  # e.g. a UTF-16 surrogate pair
                    continue
                offsets.append(len(source))
                changes = [(offsets[i], offsets[j], repl) for i, j, repl in changes]
            edits.extend((start + i, start + j, repl) for i, j, repl in changes)

    return edits


def apply_edits(raw, edits):
    parts, pos = [], 0
    for i, j, repl in edits:
        parts.extend((raw[pos:i], repl))
        pos = j
    parts.append(raw[pos:])
    return "".join(parts)


def fix_file(path: str) -> None:
    file = Path(path)
    raw = _read_text(file, preserve_newlines=True)
    edits = source_edits(raw, file.suffix.lower())
    if edits is None:
        print(f"{path}: skipped fixes (invalid JSON)", file=sys.stderr)
    elif edits:
        file.write_bytes(apply_edits(raw, edits).encode("utf-8"))
        dots = sum(repl == "…" for _, _, repl in edits)
        spaces = len(edits) - dots
        print(f"{path}: fixed {dots} {'ellipsis' if dots == 1 else 'ellipses'}, "
              f"{spaces} {'run' if spaces == 1 else 'runs'} of spaces", file=sys.stderr)


def _mask(text: str, *, code: str = "code", quotation: str = '"".') -> str:
    text = re.sub(CODE_SPAN, code, text, flags=re.S)
    return re.sub(QUOTATION, quotation, text)


def _paste_prose(text: str, *, code: str = "code") -> str:
    """Keep quotations and link targets, but skip code and HTML examples."""
    if not any(mark in text for mark in ("`", "<", "~~~")):
        return text
    text = "".join(line for line, prose in prose_lines(text) if prose is not None)
    edits = []
    for start, end in _kept_spans(text):
        if text[start] in "`<" and (not edits or start >= edits[-1][1]):
            edits.append((start, end, code))
    return apply_edits(text, edits)


_LINK_DEFINITION = re.compile(
    r"(?<!\S)\[([^\[\]\n]+)\]:[ \t]*(?:<[^<>\n]*>|\S+)"
    r"""(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\)))?"""
)
_PROSE_LINK = re.compile(
    r"!?\[[^\[\]]*\](?:\((?:[^()]|\([^()]*\))*\)|\[[^\[\]]*\])"
    r"|!?\[([^\[\]]+)\]|(?i:<a\b[^<>]*>(?:[^<>]|<(?!/?a\b)[^<>]*>)*</a>)|<[^<>]+>"
    rf"|{URL}(?<![.,;:!?…])"
)


def _measurement_prose(paragraphs: list[str]):
    """Remove code, comments and links, keeping section and list boundaries."""
    # HTML examples and comments can span several paragraphs.
    text = _paste_prose("\n\n".join(paragraphs), code=" ")
    references = {m[1].casefold() for m in _LINK_DEFINITION.finditer(text)}

    def strip_link(match):
        # Keep bracketed prose unless the document defines it as a shortcut link.
        return match[0] if match[1] and match[1].casefold() not in references else " "

    for paragraph in _LINK_DEFINITION.sub(" ", text).split("\n\n"):
        yield _PROSE_LINK.sub(strip_link, paragraph).strip()


# A noun ending in 's is usually possessive. Count 's only on common contractions.
_CONTRACTION = re.compile(
    r"(?:n't|'(?:ll|ve|re|d|m)|^(?:he|she|it|that|there|here|what|who|when|where|why|how|let)'s)$"
)
# A bare -siniz can also be a possessive (sesiniz, adresiniz).
_SIZ = re.compile(
    r"(?:[ıiuü]yor|[aeıiuü]r|m[ae]z|[ae]c[ae]k|m[ıiuü]ş|m[ae]l[ıi]|[dt][ae]|^m[ıiuü]|^değil|^siz)"
    r"s(?:ınız|iniz|unuz|ünüz)$|[ryz]s(?:anız|eniz)$"
)


def voice(paragraphs: list[str], lang: str) -> dict:
    lengths, words = [], []
    dashes = parentheses = exclamations = 0
    for paragraph in _measurement_prose(paragraphs):
        if paragraph.startswith("#"):
            continue
        prose = LIST_ITEM.sub("", paragraph)
        for tokens in _sentence_words(prose):
            lengths.append(len(tokens))
            words.extend(glossary_key(w, lang).replace("’", "'") for w in tokens)
        dashes += len(re.findall(r"—|(?<=\s)(?:–|--)(?=\s)", prose))
        parentheses += min(prose.count("("), prose.count(")"))
        exclamations += prose.count("!")

    result = {"words": len(words), "sentences": len(lengths)}
    if len(words) < 20 or len(lengths) < 3:
        result["message"] = "too short to measure (need at least 20 words and 3 sentences)"
        return result
    result.update(words_per_sentence=round(len(words) / len(lengths), 1),
                  shortest=min(lengths), longest=max(lengths), dashes=dashes,
                  parentheses=parentheses, exclamation_marks=exclamations)
    if lang == "en":
        contractions = sum(1 for w in words if _CONTRACTION.search(w))
        people = Counter(w.partition("'")[0] for w in words)
        result.update(contractions_per_100=round(100 * contractions / len(words), 1),
                      i=people["i"], we=people["we"], you=people["you"])
    elif lang == "tr":
        result.update(
            ben=sum(w in {"ben", "beni", "bana", "benim", "bende", "benden", "benimle"} for w in words),
            biz=sum(1 for w in words if re.fullmatch(r"biz(?:ler)?(?:i|e|de|den|le|im|imle)?", w)),
            siz=sum(1 for w in words if re.fullmatch(r"siz(?:ler)?(?:i|e|de|den|le|in|inle)?", w) or _SIZ.search(w)),
        )
    return result


def report_voice(paths: list[str], lang: str, output: str) -> int:
    sample, draft = (voice(texts(path), lang) for path in paths)
    if output == "json":
        print(json.dumps({"version": 1, "lang": lang, "sample": sample, "draft": draft}, ensure_ascii=False))
        return 0
    for name, data in (("sample", sample), ("draft", draft)):
        if "message" in data:
            print(f"{name} is {data['message']}")
    if "message" in sample and "message" in draft:
        return 0
    print(f"{'':26}{'sample':>9}{'draft':>9}")
    for key, label in (
        ("words_per_sentence", "words per sentence"), ("shortest", "shortest sentence"),
        ("longest", "longest sentence"), ("contractions_per_100", "contractions per 100 words"),
        ("dashes", "dashes"), ("parentheses", "parentheses"), ("exclamation_marks", "exclamation marks"),
        ("i", "I"), ("we", "we"), ("you", "you"), ("ben", "ben"), ("biz", "biz"), ("siz", "siz"),
    ):
        if key in sample or key in draft:
            left, right = (f"{data[key]:g}" if key in data else "-" for data in (sample, draft))
            print(f"{label:26}{left:>9}{right:>9}")
    return 0


def rule_matches(text: str, shapes: list, phrases: list, *, original: str | None = None):
    prose = None
    for shape in shapes:
        matcher, label, level = shape
        sample = text
        if original is not None and shape in packs.any.PASTE_SHAPES:
            if prose is None:
                prose = _paste_prose(original)
            sample = prose
        if callable(matcher):
            matched = matcher(sample)
        else:
            matched = re.search(matcher, sample, re.I)
        if matched:
            yield label, level
    for rx, plain, level in phrases:
        if m := re.search(rx, text, re.I):
            yield f"stock phrase: {m.group(0).lower()}" + (f" (try: {plain})" if plain else ""), level


def find(text: str, lang: str, shapes: packs.Rules | dict = DEFAULT_RULES, kind: str | None = None,
         field_name: str | None = None) -> list[tuple[str, str]]:
    """Every shape and stock phrase before the paragraph threshold."""
    profile = KIND_PROFILES.get(kind, DEFAULT_PROFILE)
    original, text = text, _mask(text)
    if isinstance(shapes, dict):  # Existing callers can pass a language map such as check.SHAPES.
        shapes = packs.Rules(shapes, PHRASES, DEFAULT_RULES.scoped)
    found = list(rule_matches(text, *shapes.for_text(lang, kind, field_name), original=original))
    if profile["long_sentence"]:
        # A long list sentence is a weak sign on its own; at one and a half times the limit it is a strong one.
        lengths = [len(s.split()) for s in re.split(r"(?<=[.!?])\s+", text) if s.count(",") > 2]
        if any(n > profile["max_words"] for n in lengths):
            found.append((LONG_SENTENCE, "ban" if any(n >= profile["max_words"] * 1.5 for n in lengths) else "cap"))
    return found


def marks(text: str, lang: str) -> list[str]:
    return [label for label, _ in find(text, lang)]


_SUMMARY_OR_STEP = re.compile(
    r"\b(?:(?:in )?summary|summaries|recap|tl;?dr|in short|to sum up|steps?|özet\w*|kısaca|adım\w*)\b|^\d+[.)]\s", re.I
)


def _repeated_sections(paragraphs: list[str], lang: str) -> bool:
    if not any(p.startswith("#") for p in paragraphs):
        return False
    sections = [[]]
    total = skip_level = 0
    for paragraph in _measurement_prose(paragraphs):
        if paragraph.startswith("#"):
            title = paragraph.lstrip("#")
            level = len(paragraph) - len(title)
            if not skip_level or level <= skip_level:
                skip_level = level if _SUMMARY_OR_STEP.search(title.strip()) else 0
            # Ignore empty titles at the start. Keep skipped sections between their neighbors.
            if total:
                sections.append([])
        elif not LIST_ITEM.match(paragraph):
            words = PROSE_WORD.findall(glossary_key(paragraph, lang))
            total += len(words)
            if not skip_level and not _SUMMARY_OR_STEP.match(paragraph.lstrip("*_ ")):
                sections[-1].extend(words)
    if total < 400 or len(sections) < 2:
        return False

    # Index -1 pairs the first section with the last. Count a run only once,
    # even if both sections repeat the same short phrase many times.
    runs = [{tuple(words[j:j + 5]) for j in range(len(words) - 4)} for words in sections]
    for i, current in enumerate(runs):
        shared = len(current & runs[i - 1])
        shorter = min(len(sections[i]), len(sections[i - 1]))
        if shared >= 16 and shared * 2 >= shorter - 4:
            return True
    return False


def doc_marks(paragraphs: list[str], lang: str, kind: str | None) -> list[str]:
    """Check sentence endings, length variation and repeated sections across a file."""
    profile = KIND_PROFILES.get(kind, DEFAULT_PROFILE)
    check_density = profile["density"] and lang == "tr"
    if not profile["rhythm"] and not check_density:
        return []
    lengths, formal = [], 0
    for paragraph in paragraphs:
        if paragraph.startswith("#"):
            continue
        text = _mask(LIST_ITEM.sub("", paragraph), code=" ", quotation=" ")
        # Leave out unterminated fragments such as labels and list titles.
        for sentence in re.split(r"[.!?…]+(?:\s+|$)", text)[:-1]:
            words = sum(1 for token in sentence.split() if re.search(r"\w", token))
            if not words:
                continue
            lengths.append(words)
            if check_density and re.search(r"\w(?:makta(?:dır)?|mekte(?:dir)?)$", sentence, re.I):
                formal += 1
    warnings = []
    if check_density and len(lengths) >= 5:
        share = formal / len(lengths)
        if share > TR_DENSITY_LIMIT:
            warnings.append(f"-mAktAdIr endings in {share:.0%} of sentences")
    if profile["rhythm"] and len(lengths) >= 6:
        cv = statistics.stdev(lengths) / statistics.mean(lengths)
        if cv < RHYTHM_CV_LIMIT:
            warnings.append(f"same rhythm (sentence length CV {cv:.2f})")
    if kind in (None, "readme", "docs") and _repeated_sections(paragraphs, lang):
        warnings.append("repeated sections")
    return warnings


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, RecursionError) as error:
        raise ValueError(f"{path}: {error}") from error


def project_config(paths: list[str], *, include_cwd: bool = True) -> tuple[Path, dict]:
    # On Windows the working directory can be a short name (RUNNER~1), and `skipped` compares resolved paths.
    starts = ([Path.cwd().resolve()] if include_cwd else []) + [Path(path).resolve().parent for path in paths]
    for start in dict.fromkeys(starts):
        for root in (start, *start.parents):
            path = root / ".sasake.json"
            if path.exists():
                config = read_json(path)
                if not isinstance(config, dict):
                    raise ValueError(f"{path}: expected a JSON object")
                for key in ("lang", "store", "glossary"):
                    if key in config and (not isinstance(config[key], str) or not config[key].strip()):
                        raise ValueError(f"{path}: {key} must be a nonempty string")
                skip = config.get("skip", [])
                if not isinstance(skip, list) or not all(isinstance(g, str) for g in skip):
                    raise ValueError(f"{path}: skip must be a list of globs")
                return root, config
            if (root / ".git").exists():
                break
    return Path.cwd(), {}


def glossary_rows(path: Path):
    suffix = path.suffix.lower()
    if suffix == ".json":
        data = read_json(path)
        if not isinstance(data, dict) or not isinstance(data.get("terms"), list):
            raise ValueError(f"{path}: expected a terms list")
        yield from data["terms"]
    elif suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            header = stream.readline()
            stream.seek(0)
            reader = csv.DictReader(stream, delimiter=";" if header.count(";") > header.count(",") else ",")
            fields = reader.fieldnames or []
            locales = [key for key in fields if re.fullmatch(r"[a-zA-Z]{2}(?:[-_][a-zA-Z0-9]{2,8})*", key)]
            if "term" in fields:  # One term per row. "id" and "no" count the rows here; they are not languages.
                locales = [] if "lang" in fields else [key for key in locales if key.lower() not in ("id", "no")]
            if not locales and "term" not in fields:
                raise ValueError(f"{path}: missing term or language columns")
            for row in reader:
                if not locales:
                    row["avoid"] = (row.get("avoid") or "").split(";")
                    yield row
                    continue
                if (row.get("translatable") or "").lower() in ("false", "no", "0") and row.get("term"):
                    yield row
                    continue
                for key in locales:
                    if (row[key] or "").strip():
                        yield {"term": row[key], "lang": key, "forbidden": row.get("forbidden"),
                               "casesensitive": row.get("casesensitive")}
    elif suffix == ".tbx":
        root = ET.parse(path).getroot()
        for group in root.iter():
            if group.tag.split("}")[-1] not in ("langSet", "langSec"):
                continue
            lang = group.get("{http://www.w3.org/XML/1998/namespace}lang", "")
            for term in group.findall(".//{*}term"):
                yield {"term": "".join(term.itertext()), "lang": lang}
    else:
        raise ValueError(f"{path}: expected a JSON, CSV or TBX glossary")


def glossary_key(word: str, lang: str) -> str:
    if lang == "tr":
        word = word.replace("İ", "i").replace("I", "ı")
    return word.strip().casefold()


def load_glossary(path: Path, lang: str) -> list[tuple[str, set[str], bool, bool]]:
    terms = []
    try:
        for i, row in enumerate(glossary_rows(path), 1):
            if not isinstance(row, dict) or not isinstance(row.get("term"), str) or not row["term"].strip():
                raise ValueError(f"{path}: expected a nonempty term in entry {i}")
            locale, avoid = row.get("lang", ""), row.get("avoid", [])
            if not isinstance(locale, str) or not isinstance(avoid, list) or not all(isinstance(w, str) for w in avoid):
                raise ValueError(f"{path}: invalid lang or avoid in entry {i}")
            if not locale.strip() or locale.strip().lower().replace("_", "-").split("-")[0] == lang.lower():
                forbidden = str(row.get("forbidden")).lower() in ("true", "yes", "1")
                sensitive = str(row.get("casesensitive")).lower() in ("true", "yes", "1")
                terms.append((row["term"].strip(), {glossary_key(w, lang) for w in avoid if w.strip()},
                              forbidden, sensitive))
    except (ET.ParseError, csv.Error) as error:
        raise ValueError(f"{path}: {error}") from error
    return terms


def base_lang(lang: str) -> str:
    """"en-US", "EN" and "en" use the same rules and word data."""
    match = re.fullmatch(r"([a-z]{2,3})(?:[-_][a-z0-9]{2,8})*", lang.strip().lower())
    if not match:
        raise ValueError(f"expected a language code such as en, tr or pt-BR, not {lang!r}")
    return match[1]


def matches_glob(path: str, pattern: str) -> bool:
    """Match whole path components. Only ** can cross a slash."""
    pattern = pattern.replace("\\", "/").removeprefix("/")
    if pattern.endswith("/"):
        pattern += "**"
    parts = path.split("/")
    glob = pattern.removeprefix("./").split("/")

    @cache
    def match(i, j):
        if j == len(glob):
            return i == len(parts)
        if glob[j] == "**":
            return match(i, j + 1) or (i < len(parts) and match(i + 1, j))
        return i < len(parts) and fnmatchcase(parts[i], glob[j]) and match(i + 1, j + 1)

    return match(0, 0)


def skipped(path: str, root: Path, globs: list[str]) -> bool:
    if not globs:
        return False
    try:
        relative = Path(path).resolve().relative_to(root).as_posix()
    except ValueError:
        return False
    return any(matches_glob(relative, glob) for glob in globs)


def load_shapes(root: Path, config: dict, rules_file: str | None) -> tuple[packs.Rules, dict]:
    rules, _ = packs.load(root, config, rules_file)
    return rules, rules.hints


def test_rules(root: Path, config: dict, rules_file: str | None, target: str) -> int:
    """Test one pack at a time, including disabled packs, before paragraph thresholds."""
    _, projects = packs.load(root, config, rules_file)
    name, _, label = target.partition(":")
    if name.endswith(".json") and name not in projects:
        projects[name] = packs.project_pack(name, read_json(Path(name)))
    suites = {name: (pack.SHAPES, pack.PHRASES, pack.EXAMPLES) for name, pack in packs.BUILTINS.items()}
    for project, (rules, examples) in projects.items():
        suites[project] = ([rule for entries in rules.shapes.values() for rule in entries], [], examples)
    if name:
        if name not in suites:
            aliases = [path for path in projects if Path(path).stem == name]
            if len(aliases) != 1:
                raise ValueError(f"unknown or ambiguous pack {name!r}")
            name = aliases[0]
        suites = {name: suites[name]}
    count = total = failures = 0
    for pack, (shapes, phrases, examples) in suites.items():
        if pack in projects:
            for _, rule_name, _ in shapes:
                cases = examples.get(rule_name, {})
                if (not label or label == rule_name) and not (cases.get("hit") and cases.get("miss")):
                    raise ValueError(f"{pack}:{rule_name}: provide both hit and miss examples")
        if label and label not in examples:
            raise ValueError(f"unknown rule {pack}:{label}")
        for key, cases in examples.items():
            if label and key != label:
                continue
            count += 1
            for outcome in ("hit", "miss"):
                for sentence in cases[outcome]:
                    total += 1
                    found = rule_matches(_mask(sentence), shapes, phrases, original=sentence)
                    hit = any(mark == key or (key == "stock phrase" and mark.startswith("stock phrase:"))
                              for mark, _ in found)
                    if hit != (outcome == "hit"):
                        failures += 1
                        print(f"FAIL {pack}:{key} {outcome} {json.dumps(sentence, ensure_ascii=False)}")
    print(f"{count} rules, {total} examples, {failures} failures")
    return int(failures > 0)


def github_escape(value: str, *, prop: bool = False) -> str:
    value = value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    return value.replace(":", "%3A").replace(",", "%2C") if prop else value


def store_path(field: str, platform: str | None, lang: str) -> str:
    """The fastlane file for a field, so text without a file gets the same checks."""
    platform = platform or ("apple" if field in STORE_LIMITS["apple"] else "google")
    if field not in STORE_LIMITS[platform]:
        raise ValueError(f"{platform} has no {field} field")
    if platform == "apple":
        return f"metadata/{lang}/{field}.txt"
    return f"android/{lang}/changelogs/0.txt" if field == "release_notes" else f"android/{lang}/{field}.txt"


def store_groups(path: Path, raw: str, lang: str):
    """Check the original field, including internal line breaks and keyword separators."""
    if path.suffix != ".txt":
        return
    folder = path.parent
    field = path.stem
    if folder.name == "changelogs":
        platform, field = "google", "release_notes"
    elif folder.parent.name == "android":
        if field == "release_notes":  # Google uses changelogs/<version>.txt instead.
            return
        platform = "google"
    elif folder.parent.name == "metadata" or field in STORE_LIMITS["apple"]:
        platform = "apple"
    else:
        platform = "google"  # --kind store on a standalone file
    limit = STORE_LIMITS[platform].get(field)
    if limit is None:
        return

    value = raw.replace("\r\n", "\n").replace("\r", "\n").removesuffix("\n")
    units = value.encode("utf-8") if field == "keywords" else value
    if len(units) > limit:
        # Point at the first line that crosses the limit.
        line = units[:limit].count(b"\n" if field == "keywords" else "\n")
        yield Paragraph(value.split("\n")[line], line + 1), {f"over limit: {field} {len(units)}/{limit}": "ban"}
    if field == "keywords":
        locale = folder.name if folder.parent.name == "metadata" else lang
        yield from _keyword_groups(folder, value, locale)


def _keyword_groups(folder: Path, value: str, locale: str):
    """Compare comma-separated keywords only to the name and subtitle in this locale."""
    turkish = re.split("[-_]", locale.lower())[0] == "tr"

    def fold(text: str) -> str:
        if turkish:
            text = text.replace("İ", "i").replace("I", "ı")
        return text.casefold()

    indexed = set()
    for name in ("name.txt", "subtitle.txt"):
        sibling = folder / name
        if sibling.is_file():
            indexed.update(re.findall(r"\w+", fold(_read_text(sibling))))
    seen = set()
    lines = value.split("\n")
    for match in re.finditer(r"[^,\s][^,]*", value):
        keyword = fold(match[0].strip())
        labels = {}
        if keyword in seen:
            labels[f"repeated keyword: {keyword}"] = "ban"
        seen.add(keyword)
        for word in re.findall(r"\w+", keyword):
            if word in indexed:
                labels[f"keyword already in name or subtitle: {word}"] = "cap"
                indexed.remove(word)  # One notice per indexed word, even if repeated.
        if labels:
            line = value.count("\n", 0, match.start())
            yield Paragraph(lines[line], line + 1), labels


def scan_groups(paragraphs: list[Paragraph], lang: str, kind: str | None, shapes: packs.Rules | dict,
                field_name: str | None = None):
    """Keep labels together for text output. A ban takes precedence over a cap."""
    profile = KIND_PROFILES.get(kind, DEFAULT_PROFILE)
    for paragraph in paragraphs:
        labels = {}
        for label, level in find(paragraph, lang, shapes, kind, field_name):
            if label == LONG_SENTENCE and not profile["long_sentence"]:
                continue
            if labels.get(label) != "ban":
                labels[label] = level
        if len(labels) >= 2 or "ban" in labels.values():
            yield paragraph, labels
    for warning in doc_marks(paragraphs, lang, kind):
        yield None, {warning: "ban"}


_START = re.compile(
    r"\b(?:install\w*|usage|using|quick ?start|get(?:ting)? started|set ?up|how to|try|run|"
    r"kur(?:ulum|un)\w*|kullan\w*|yükle\w*|başla\w*|çalıştır\w*|nasıl)\b", re.I
)


def _no_quick_start(raw: str, paragraphs: list[Paragraph]) -> bool:
    """A README about something to use needs a command, or a heading or link that leads to the first step."""
    if re.search(rf"^\s*(?:```|~~~)|^(?: {{4}}|\t)\S|{CODE_SPAN}", raw, re.M):
        return False
    pointers = [p for p in paragraphs if p.startswith("#")] + re.findall(r"\[([^\]]+)\][(\[]", raw)
    if any(_START.search(p) for p in pointers):
        return False
    listed = total = 0
    for paragraph in _measurement_prose(paragraphs):
        if not paragraph.startswith("#"):
            count = len(PROSE_WORD.findall(paragraph))
            total += count
            listed += count if LIST_ITEM.match(paragraph) else 0
    return total >= 150 and listed * 2 <= total  # A list of links or books has nothing to start.


def structure_groups(raw: str, paragraphs: list[Paragraph], kind: str | None, shapes: packs.Rules | dict):
    """Advice about length and order. The limits are soft: references/structure.md says when to go over."""
    limits = (packs.LIMITS if isinstance(shapes, dict) else shapes.limits).get(kind, {})
    if limit := limits.get("entry"):
        for paragraph in paragraphs:
            if LIST_ITEM.match(paragraph):
                count = sum(len(PROSE_WORD.findall(p)) for p in _measurement_prose([paragraph]))
                if count > limit:
                    yield paragraph, {f"long entry ({count} words, limit {limit})": "cap"}
    if "words" not in limits:
        return
    headings, counts = [p for p in paragraphs if p.startswith("#")], [0]
    for paragraph in _measurement_prose(paragraphs):
        if paragraph.startswith("#"):
            counts.append(0)
        else:
            counts[-1] += len(PROSE_WORD.findall(paragraph))
    # A comment can hide a heading. Then the counts no longer pair with the lines, so give none.
    places = [None, *headings] if len(counts) == len(headings) + 1 else [None] * len(counts)
    for place, count in zip(places, counts):
        if limits["section"] and count > limits["section"]:
            yield place, {f"long section ({count} words, limit {limits['section']})": "cap"}
    if limits["words"] and sum(counts) > limits["words"]:
        yield None, {f"long text ({sum(counts)} words, limit {limits['words']})": "cap"}
    if kind == "readme" and _no_quick_start(raw, paragraphs):
        yield None, {"no quick start": "cap"}


def file_groups(path: str, lang: str, kind: str | None, shapes: packs.Rules | dict, raw: str | None = None):
    if raw is None:
        raw = _read_text(Path(path))
    field_name = None
    if kind == "store" and (isinstance(shapes, dict) or "store" in shapes.scoped):
        file = Path(path).absolute()
        field_name = file.stem
        yield from store_groups(file, raw, lang)
    paragraphs = _paragraphs(raw, Path(path).suffix.lower())
    yield from scan_groups(paragraphs, lang, kind, shapes, field_name)
    yield from structure_groups(raw, paragraphs, kind, shapes)


def scan_findings(path: str, paragraph: Paragraph | None, labels: dict):
    for label, level in labels.items():
        yield {"path": path, "line": paragraph.line if paragraph is not None else None, "label": label,
               "text": str(paragraph) if paragraph is not None else label,
               "severity": "warning" if level == "ban" else "notice"}


def findings_json(findings: list[dict], changes: list[dict] | None = None) -> str:
    data = {"version": 1, "findings": findings}
    if changes is not None:
        data["changes"] = changes
    return json.dumps(data, ensure_ascii=False)


def scan(paths: list[str], lang: str, kind: str | None = None, *, output: str | None = None,
         fix: bool = False, shapes: packs.Rules = DEFAULT_RULES, hints: dict | None = None) -> int:
    """Count marked paragraphs and document warnings. Legacy callers omit line numbers."""
    findings = []
    n = 0
    for path in paths:
        if fix:
            fix_file(path)
        suggestions = {}
        current_kind = kind or file_kind(path)
        for paragraph, labels in file_groups(path, lang, current_kind, shapes):
            n += 1
            line = paragraph.line if paragraph is not None else None
            if output in (None, "text"):
                location = f"{path}:{line}" if output and line else path
                excerpt = f": {paragraph[:120]}" if paragraph is not None else ""
                print(f"{location}: {', '.join(labels)}{excerpt}")
                if hints is not None:
                    for label in labels:
                        hint = hints.get((lang, label)) or hints.get(("any", label))
                        if not hint and label == LONG_SENTENCE:
                            limit = KIND_PROFILES.get(current_kind, DEFAULT_PROFILE)["max_words"]
                            hint = f"Try splitting sentences over {limit} words with three or more commas."
                        if hint:
                            suggestions[label] = hint
            else:
                findings.extend(scan_findings(path, paragraph, labels))
        for label, hint in suggestions.items():
            print(f"{path}: {label}. {hint}")

    if output == "json":
        print(findings_json(findings))
    elif output == "github":
        for finding in findings:
            location = "file=" + github_escape(finding["path"], prop=True)
            if finding["line"] is not None:
                location += f",line={finding['line']}"
            title = github_escape(finding["label"], prop=True)
            print(f"::{finding['severity']} {location},title=sasake {title}::{github_escape(finding['text'])}")
    else:
        print(f"{n} marked. Rewrite each from its meaning, or keep it if it is right (references/sentences.md)." if n else "No marks. Still read the text out loud.")
    return n


# Match whole spans first so a date, URL or command cannot also add numbers,
# names or grammatical markers from inside it.
_MONTH_EN = (r"Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
             r"Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?")
_MONTH_TR = r"Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık"
_SCALE_POWER = {"bin": 3, "thousand": 3, "milyon": 6, "million": 6, "milyar": 9, "billion": 9,
                "trilyon": 12, "trillion": 12}
_UNITS = {"KB": "KB|kb", "MB": "MB|mb", "GB": "GB|gb", "TB": "TB|tb", "kg": "[kK][gG]|(?i:kilograms?)", "g": "g|(?i:grams?)", "mg": "mg|MG|Mg|(?i:milligrams?|miligram)",
          "km": "[kK][mM]|(?i:kilomet(?:er|re)s?)", "m": "m|(?i:met(?:er|re)s?)", "cm": "[cC][mM]|(?i:centimet(?:er|re)s?|santimetre)",
          "mm": "mm|MM|Mm|(?i:millimet(?:er|re)s?|milimetre)", "mi": "mi|(?i:mil(?:es?)?)", "l": "[lL]|(?i:lit(?:er|re)s?)",
          "ml": "[mM][lL]|(?i:millilit(?:er|re)s?|mililitre)"}
# The dot of "p.m." also ends the sentence when a capital letter or nothing follows.
_AM_PM = r"(?:[aApP][mM]\b|[aApP]\.[mM]\b(?:\.(?!\s*(?:[A-ZÇĞİÖŞÜ]|\Z)))?)"
_COMPARE_TOKEN = re.compile(
    rf"(?P<code>(?ms:^[ \t]*(?P<fence>~{{3,}}(?!~)|\x60{{3,}}(?!\x60))[^\n]*\n.*?^[ \t]*(?P=fence)[ \t]*$)|{CODE_SPAN})"
    rf"|(?P<URL>{URL}|{LINK_TARGET})"
    r"|(?P<time>\b(?:(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?!\d)"
    rf"(?:[ \t]*{_AM_PM})?|(?:0?[1-9]|1[0-2])[ \t]*{_AM_PM}))"
    r"|(?P<date>\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}(?P<sep>[/.-])\d{1,2}(?P=sep)\d{4}"
    rf"|(?i:(?:{_MONTH_EN})\.?[ \t]+\d{{1,2}}(?:,?[ \t]+\d{{4}})?"
    rf"|\d{{1,2}}[ \t]+(?:{_MONTH_TR}|{_MONTH_EN})(?:[ \t]+\d{{4}})?))\b)"
    r"|(?P<number>(?<!\w)[+−-]?%?\d+(?:[.,]\d+)*%?"
    rf"(?:[ \t]+(?i:{'|'.join(_SCALE_POWER)})\b)?"
    rf"(?:[ \t]*(?:{'|'.join(_UNITS.values())})\b)?)"
    r"|(?P<product>Face ID|Touch ID|App Store|Google Play|Apple Pay|Apple Watch)\b"
    r"|(?P<word>\w+(?:['’]\w+)?)"
    r"|(?P<end>[.!?…\n])"
)
_PRODUCTS = {"Mimir", "iOS", "macOS", "iCloud", "iPhone", "iPad", "Android", "GitHub", "WhatsApp", "ChatGPT"}
_TR_NEGATIVE = re.compile(
    r"^(?:değil\w*|yok(?:tur|tu|muş|sa|ken)?|hiç)$"
    r"|(?<=\w)m(?:[ıiuü]yor\w*|[ae](?:m|z\w*|d[ıi]\w*|d[ae]n|m[ıi]ş\w*|y[ıi][nz]\w*|"
    r"y[ae]c[ae][kğ]\w*|m[ae]l[ıi]\w*|s[ıi]n\w*))$"
)
_TR_NECESSITY = re.compile(r"(?<=\w)m(?:alı|eli)(?:y[ıi][mz]|s[ıi]n(?:[ıi]z)?|d[ıi]r|lar|ler)?$")


def _markers(word: str, lang: str, negations: Counter, modals: Counter) -> None:
    """Count equivalent inflections together, keeping a cue for the warning."""
    if lang == "en":
        word = word.lower().replace("’", "'")
        if word == "i'll":
            word = "will"
        if word in ("not", "no", "never", "without", "nothing", "nobody", "none"):
            negations[word] += 1
        elif word.endswith("n't") or word == "cannot":
            negations["not" if word == "cannot" else "n't"] += 1
            word = {"can't": "can", "cannot": "can", "won't": "will"}.get(word, word[:-3])
        if word in ("can", "may", "must", "should", "will", "might", "could", "would"):
            modals[word] += 1
    elif lang == "tr":
        word = word.replace("İ", "i").replace("I", "ı").lower()
        if word not in ("tamam", "hamam", "imam") and _TR_NEGATIVE.search(word):
            negations[word] += 1
        if re.search(r"(?<=\w)[ae]bil(?:ir|iyor|di|miş|ece[kğ]|me|en|in|se)", word):
            modals["-Abil-"] += 1
        if _TR_NECESSITY.search(word):
            modals["-mAlI"] += 1
        if word.startswith("gerek") and not word.startswith("gereksiz"):
            modals["gerek"] += 1
        if word.startswith("zorunda"):
            modals["zorunda"] += 1


_COMPARE_QUOTE = re.compile(r"(?<!\d)(?:" + QUOTATION + ")")


def _quote_label(match) -> bool:
    """Short UI labels can use title case or end in an exclamation mark."""
    if len(match[0].split()) >= 6:
        return False
    before = match.string[max(0, match.start() - 16):match.start()]
    after = match.string[match.end():match.end() + 16]
    return bool(re.search(r"\b(?:click|tap|press|select|choose)\s+$", before, re.I)
                or re.match(r"\s+(?:button\b|field\b|option\b|düğme|buton|alanı|seçene[ğk])", after, re.I))


def _is_quote(match) -> bool:
    """Short, unpunctuated strings are often labels or names, not somebody's words."""
    words = match[0][1:-1].split()
    minimum = 4 if words and words[-1].endswith((".", "?", "!", "…")) else 6
    return sum(bool(re.search(r"\w", word)) for word in words) >= minimum and not _quote_label(match)


def _comparison_parts(text: str, lang: str):
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    facts, sentences = [], []
    negations, modals = Counter(), Counter()
    sentence_start = True
    previous_end = start = label_end = 0
    numbers = []
    protected = False
    for match in _COMPARE_TOKEN.finditer(text + "\n"):
        kind, value = match.lastgroup, match[0]
        if kind == "end":
            if not protected and (sentence := text[start:match.start()].rstrip()):
                sentences.append((sentence, numbers, value == "?"))
            start, numbers, protected = match.end(), [], False
            sentence_start = True
            continue
        if kind in ("code", "URL"):
            protected = True
        elif kind == "number":
            numbers.append((match.start() - start, value))
            # An uppercase qualifier right before a number is part of the quantity, not a name.
            if (not sentence_start and facts and facts[-1][0] in ("initial", "name")
                    and text[previous_end:match.start()].isspace()
                    and glossary_key(facts[-1][1], lang) in _QUALIFIERS.get(lang, {})):
                facts.pop()
        initial, sentence_start = sentence_start, False
        if kind == "URL":
            value = value.rstrip(".,;:!?…'’]}")
            # Keep balanced parentheses in the URL, discard Markdown link delimiters.
            if value.endswith(")") and value.count(")") > value.count("("):
                value = value[:-1]
            sentence_start = match[0].endswith((".", "!", "?", "…"))
        elif kind == "word":
            _markers(value, lang, negations, modals)
            # A quotation or button label can start with a capital mid-sentence.
            pos = match.start()
            while pos and text[pos - 1].isspace():
                pos -= 1
            if pos and (quote := _COMPARE_QUOTE.match(text, pos - 1)):
                if _quote_label(quote):
                    label_end = quote.end()
                elif _is_quote(quote):
                    initial = True
            if match.start() < label_end:
                initial = True
            if lang == "tr":
                value = re.split("['’]", value)[0]
            if lang == "en" and value.replace("’", "'") in ("I", "I'll", "I'm", "I've", "I'd"):
                continue
            if value not in _PRODUCTS and not value[0].isupper():
                continue
            if (lang in _DURATIONS and not initial and facts and facts[-1][0] == "number"
                    and not text[previous_end:match.start()].strip()
                    and re.fullmatch(_DURATIONS[lang], glossary_key(value, lang))):
                continue
            kind = "name"
            if initial and value not in _PRODUCTS and not (len(value) >= 2 and value.isupper()):
                kind = "initial"  # wordfreq ignores case, so a first word alone never proves a name
            if (not initial and facts and facts[-1][0] in ("name", "initial")
                    and text[previous_end:match.start()].isspace()):
                kind, previous = facts.pop()
                value = previous + " " + value
        elif kind == "product":
            kind = "name"
        facts.append((kind, value))
        previous_end = match.end()
    return facts, negations, modals, sentences


def _facts(parts: list[tuple[str, str]], names: set[str]):
    """Ignore the first word in 'Ask Jane Doe', but keep 'Jane Doe' if it moves to sentence start."""
    for kind, value in parts:
        if kind == "initial":
            kind = "name"
            if value not in names:
                first, _, value = value.partition(" ")
                if first in names and value in names:  # two known names together, as in "İpek Ali'yi aradı"
                    yield kind, first
                if not value:
                    continue
        yield kind, value


def _fact_key(fact: tuple[str, str]):
    """One spelling for equal dates, times and numbers."""
    kind, value = fact
    if kind == "date":
        normalized = value.casefold().replace(",", "").replace("/", "-")
        if re.fullmatch(r"\d{1,2}\.\d{1,2}\.\d{4}", normalized):
            normalized = normalized.replace(".", "-")
        # Normalize month-first and day-first spellings of the same date.
        parts = normalized.split()
        if len(parts) >= 2 and parts[0][0].isalpha():
            parts[0], parts[1] = parts[1], parts[0].rstrip(".")
        return kind, " ".join(parts)
    if kind == "time":
        hour, minute, second = ([int(n) for n in re.findall(r"\d+", value)] + [0, 0])[:3]
        if half := re.search(r"[ap]", value, re.I):
            hour = hour % 12 + 12 * (half[0].lower() == "p") if hour <= 12 else hour
        return kind, (hour, minute, second)
    if kind != "number":
        return fact
    value = value.replace("−", "-").replace("İ", "i").replace("ı", "i")  # re.I reads "BİN" and "bın" as "bin"
    unit = ""
    if suffix := re.search(r"[^\W\d_]+$", value):
        if suffix[0].casefold() not in _SCALE_POWER:
            unit = next(name for name, spelling in _UNITS.items() if re.fullmatch(spelling, suffix[0]))
            value = value[:suffix.start()]
    value, *scale = value.split()
    # Treat consistent groups of three as thousands before normalizing decimals.
    grouped = re.fullmatch(r"[+-]?%?[1-9]\d{0,2}([.,])\d{3}(?:\1\d{3})*(?:(?!\1)[.,]\d+)?%?", value)
    if grouped:
        value = value.replace(grouped[1], "")
    value = value.replace(",", ".")
    power = _SCALE_POWER.get(scale[0].casefold(), 0) if scale else 0
    if re.fullmatch(r"[+-]?\d+(?:\.\d+)?", value):
        return kind, (Decimal(f"{value}e{power}"), unit)
    return kind, (value, power, unit)


def _number_sentences(text: str) -> tuple[Counter, dict]:
    """Count each sentence as its words, with numbers, dates and times blanked, and those facts in reading order."""
    sentences, shown, words, facts = Counter(), {}, [], []
    for match in _COMPARE_TOKEN.finditer(text + "\n"):
        kind = match.lastgroup
        if kind == "end":
            if facts:
                sentence = tuple(words), tuple(map(_fact_key, facts))
                sentences[sentence] += 1
                shown[sentence] = ", ".join(value for _, value in facts)
            words, facts = [], []
        elif kind in ("number", "date", "time"):
            words.append("#")
            facts.append((kind, match[0]))
        else:
            words.append(match[0].casefold())
    return sentences, shown


def _moved_numbers(old: str, new: str):
    """The same sentence with the old numbers in new places: "10 now, 50 later" -> "50 now, 10 later"."""
    (before, old_shown), (after, new_shown) = _number_sentences(old), _number_sentences(new)
    lost, found = list((before - after).elements()), list((after - before).elements())

    def finding(severity, pairs):
        return {"severity": severity, "kind": "swapped numbers",
                "value": f"{', '.join(old_shown[a] for a, _ in pairs)} -> {', '.join(new_shown[b] for _, b in pairs)}"}

    old_rows, new_rows = {}, {}
    for rows, sentences in ((old_rows, lost), (new_rows, found)):
        for sentence in sentences:
            rows.setdefault(sentence[0], []).append(sentence)
    # When a sentence came or went, its numbers have no fixed place.
    pairs = [pair for words, rows in old_rows.items() if len(rows) == len(new_rows.get(words, ()))
             for pair in zip(rows, new_rows[words])]
    # Numbers traded places when the changes form a loop: 5 -> 10 and 10 -> 5. In a chain (5 -> 10, 10 -> 20) they only changed.
    moves = {move for (_, a), (_, b) in pairs for move in zip(a, b) if move[0] != move[1]}
    while True:
        sources, targets = {a for a, _ in moves}, {b for _, b in moves}
        loop = {(a, b) for a, b in moves if a in targets and b in sources}
        if loop == moves:
            break
        moves = loop
    swapped = [pair for pair in pairs if not loop.isdisjoint(zip(pair[0][1], pair[1][1]))]
    if swapped:
        yield finding("error", swapped)
    # One replaced word can hide a swap. Two changed places mean the clauses moved with their numbers.
    similar = {}
    for sentence in found:
        if sentence[0] not in old_rows:
            similar.setdefault((len(sentence[0]), frozenset(Counter(sentence[1]).items())), []).append(sentence)
    for a in lost:
        if a[0] in new_rows:
            continue
        close = [b for b in similar.get((len(a[0]), frozenset(Counter(a[1]).items())), ())
                 if a[1] != b[1] and sum(x != y for x, y in zip(a[0], b[0])) == 1]
        if len(close) == 1:
            yield finding("warning", [(a, close[0])])


def _dotted_times(text: str, times: set) -> str:
    """TDK writes 14.30, which is also a decimal. It is a time when only one of the texts has 14:30, unless it is a price."""
    def spell(m):
        time = m[0].replace(".", ":")
        dotted = m.lastgroup == "number" and re.fullmatch(r"[+−-]?(?:[01]?\d|2[0-3])\.[0-5]\d", m[0])
        price = re.search(r"[₺$€£][ \t]*\Z", text[max(0, m.start() - 4):m.start()]) or re.match(
            r"[ \t]*(?:[₺$€£%]|(?:TL|TRY|USD|EUR|GBP)\b|(?i:lira|dolar|euro|avro|sterlin))", text[m.end():m.end() + 12])
        return time if dotted and not price and _fact_key(("time", time)) in times else m[0]
    return _COMPARE_TOKEN.sub(spell, text)


_QUALIFIERS = {
    "en": {"at most": "upper", "up to": "upper", "at least": "lower",
           "about": "approx", "roughly": "approx", "around": "approx", "approximately": "approx"},
    "tr": {"en fazla": "upper", "en çok": "upper", "en az": "lower", "yaklaşık": "approx", "tahminen": "approx"},
}
# Keep durations out of the document-wide number facts. "Wait 30 days" still adds just "30".
_DURATIONS = {
    "en": r"(?P<ms>ms|milliseconds?)|(?P<s>s|secs?|seconds?)|(?P<min>mins?|minutes?)|(?P<h>hrs?|hours?)",
    "tr": r"(?P<ms>ms|milisaniye(?:de|lik)?)|(?P<s>sn|saniye(?:de|lik)?)|(?P<min>dk|dakika(?:da|lık)?)|(?P<h>saat(?:te|lik)?)",
}
_PRAISE = {
    "en": r"(?:customers|users|people) (?:love|adore) (?:it|this|the app)",
    "tr": r"(?:müşteriler|kullanıcılar|insanlar) (?:(?:buna )?bayılıyor|(?:bunu )?(?:çok )?seviyor)(?:lar)?",
}
_ROLES = {
    "en": r"(\w+) (paid|charged|hired|called|acquired|bought|sued) (\w+)",
    "tr": r"(\w+),? (\w+)['’]y?[aeıiuü] (ödeme yaptı|(?:para )?ödedi|para gönderdi|aradı|satın aldı|işe aldı)",
}


def _condition(sentence: str, lang: str):
    """Keep the main clause as the anchor, whichever clause came first."""
    if lang == "en":
        cues = list(re.finditer(r"\b(?:if|unless) ", sentence))
        if len(cues) == 1:
            pos = cues[0].start()
            if pos == 0 and ", " in sentence:
                condition, main = sentence.split(", ", 1)
                return main, condition
            main = sentence[:pos].rstrip(", ")
            if " " in main and not re.search(r"\b(?:ask|check|wonder)(?:s|ed)?$|\b(?:know|see)$", main):
                return main, sentence[pos:]
    else:
        # Require a conditional verb ending. A noun ending in -sa, such as "masa", is not enough.
        cues = list(re.finditer(r"(?:(?<=\w\w)(?:[aeıiuü]r|yor|y|m[ae]z)|\bi)s[ae](?:n[ıi]z|n|m|k|l[ae]r)?\b", sentence))
        if len(cues) == 1:
            end = cues[0].end()
            if end < len(sentence):
                return sentence[end:].lstrip(", "), sentence[:end].removeprefix("eğer ")
            if ", " in sentence:
                main, condition = sentence.rsplit(", ", 1)
                return main, condition.removeprefix("eğer ")
    return sentence, ""


def _sentence_details(sentence, numbers, lang):
    """Key each detail by the words that must stay the same for a comparison."""
    folded = glossary_key(sentence, lang)
    main, condition = _condition(folded, lang)
    yield ("condition", main), condition
    if roles := re.fullmatch(_ROLES[lang], sentence.strip()):
        subject, verb, obj = roles.groups()
        if lang == "tr":
            verb, obj = obj, verb
        if subject[0].isupper() and obj[0].isupper():
            yield ("roles", verb, frozenset((subject, obj))), subject

    if len(numbers) != 1:
        return
    pos, number = numbers[0]
    before = glossary_key(sentence[:pos], lang).split()
    after = glossary_key(sentence[pos + len(number):], lang).split()
    qualifier = unit = ""
    for phrase, meaning in _QUALIFIERS[lang].items():
        words = phrase.split()
        if before[-len(words):] == words:
            if phrase == "about" and len(before) > 1 and before[-2] in ("read", "learn", "write", "talk", "ask"):
                break
            qualifier = meaning
            del before[-len(words):]
            break
    if after and (duration := re.fullmatch(_DURATIONS[lang], after[0])):
        unit = duration.lastgroup
        after.pop(0)
    key = tuple(before), _fact_key(("number", number)), tuple(after)
    yield ("quantity", key), (qualifier, unit)


def _meaning_changes(old, new, lang):
    if lang not in _QUALIFIERS:
        return

    def index(sentences):
        rows = {}
        for sentence, numbers, question in sentences:
            for key, detail in _sentence_details(sentence, numbers, lang):
                key += (question,)
                # Repeated anchors have no unique counterpart, even if one line is unchanged.
                rows[key] = None if key in rows else (detail, sentence.strip())
        return rows

    before, after = index(old), index(new)
    for key, original in before.items():
        if not original or not (rewrite := after.get(key)):
            continue
        a, b = original[0], rewrite[0]
        if a == b:
            continue
        value = f"{original[1]} -> {rewrite[1]}"
        if key[0] == "roles":
            yield {"severity": "error", "kind": "swapped roles", "value": value}
        elif key[0] == "condition" and a:
            yield {"severity": "warning", "kind": "condition changed" if b else "condition dropped", "value": value}
        elif key[0] == "quantity":
            (left, old_unit), (right, new_unit) = a, b
            if old_unit and new_unit and old_unit != new_unit:
                yield {"severity": "error", "kind": "unit changed", "value": value}
            if {left, right} == {"lower", "upper"}:
                yield {"severity": "error", "kind": "limit reversed", "value": value}
            elif left in ("upper", "lower") and not right:
                yield {"severity": "warning", "kind": "limit dropped", "value": value}
            elif (left == "approx") != (right == "approx"):
                yield {"severity": "warning", "kind": "approximation dropped" if left == "approx" else "approximation added",
                       "value": value}

    if old and len(new) == len(old) + 1:
        existing = Counter((s.strip(), question) for s, _, question in old)
        added = Counter((s.strip(), question) for s, _, question in new) - existing
        if added.total() == 1:
            sentence, question = next(iter(added))
            if not question and (sentence, question) not in existing and re.fullmatch(_PRAISE[lang], glossary_key(sentence, lang)):
                yield {"severity": "warning", "kind": "added praise", "value": sentence}


def _comparison_text(text: str) -> tuple[str, Counter]:
    """Count invisible characters before they can split a name, number or URL into new facts."""
    text = text.removeprefix("\ufeff")
    counts = Counter()

    def clean(value):
        edits = []
        for match in packs.any.invisible_characters(value):
            counts[match[0]] += 1
            edits.append((*match.span(), ""))
        return apply_edits(value, edits).replace("\u00ad", "").replace("\u00a0", " ").replace("\u202f", " ")

    if _json_document(text, ".json"):
        # Decode string values so a JSON escape and the character itself count alike.
        text = apply_edits(text, ((*token.span(1), json.dumps(clean(json.loads(token[1])), ensure_ascii=False))
                                  for token in _json_values(text)))
    else:
        text = clean(text)
    return text, counts


def _quotes(text: str):
    if not any(mark in text for mark in '"“«„'):
        return
    # Read JSON values as prose. Neither the JSON delimiters nor code examples are quotes.
    for paragraph in _paragraphs(re.sub(r"(?m)^ {0,3}> ?", "", text)):
        for match in _COMPARE_QUOTE.finditer(_paste_prose(paragraph)):
            if _is_quote(match):
                yield " ".join(match[0][1:-1].split())


def _quote_changes(old: str, new: str):
    before, after = Counter(_quotes(old)), Counter(_quotes(new))
    lost, added = before - after, after - before
    if lost.total() == added.total() == 1:
        yield {"severity": "warning", "kind": "quote changed", "value": f"{next(iter(lost))} -> {next(iter(added))}"}
    else:
        for kind, quotes in (("added quote", added), ("dropped quote", lost)):
            for value in quotes.elements():
                yield {"severity": "warning", "kind": kind, "value": value}


def compare(old: str, new: str, lang: str) -> list[dict]:
    """Compare distinct facts, the places of numbers and counts of grammatical cues."""
    old, old_chars = _comparison_text(old)
    new, new_chars = _comparison_text(new)
    if lang == "tr":  # "5 mi" asks a question in Turkish. A no-break space keeps "mi" from being read as miles.
        old, new = (re.sub(rf"(\d|\b(?i:{'|'.join(_SCALE_POWER)}))[ \t]+(?=mi\b)", "\\1\u00a0", text) for text in (old, new))
        before, after = ({_fact_key(("time", m[0])) for m in _COMPARE_TOKEN.finditer(text) if m.lastgroup == "time"} for text in (old, new))
        old, new = (_dotted_times(text, before ^ after) for text in (old, new))
    old_parts, old_neg, old_mod, old_sentences = _comparison_parts(old, lang)
    new_parts, new_neg, new_mod, new_sentences = _comparison_parts(new, lang)
    names = {value for parts in (old_parts, new_parts) for kind, value in _facts(parts, set()) if kind == "name"}
    before = {_fact_key(f): f for f in _facts(old_parts, names)}
    after = {_fact_key(f): f for f in _facts(new_parts, names)}
    findings = []
    for k, (kind, value) in after.items():
        if k not in before:
            findings.append({"severity": "error", "kind": f"added {kind}", "value": value})
    for k, (kind, value) in before.items():
        if k not in after:
            findings.append({"severity": "warning", "kind": f"dropped {kind}", "value": value})
    findings.extend(_moved_numbers(old, new))
    findings.extend(_meaning_changes(old_sentences, new_sentences, lang))
    for char in new_chars - old_chars:
        findings.append({"severity": "warning", "kind": "added invisible character", "value": f"U+{ord(char):04X}"})
    difference = sum(old_neg.values()) - sum(new_neg.values())
    if difference:
        lost = difference > 0
        cues = old_neg - new_neg if lost else new_neg - old_neg
        findings.append({"severity": "warning", "kind": "negation lost" if lost else "negation added",
                         "value": ", ".join(cues)})
    if old_mod != new_mod:
        removed = ", ".join((old_mod - new_mod).elements()) or "none"
        added = ", ".join((new_mod - old_mod).elements()) or "none"
        findings.append({"severity": "warning", "kind": "modality changed", "value": f"{removed} -> {added}"})
    findings.extend(_quote_changes(old, new))
    return findings


def _sentences(raw: str, path: str) -> list[Paragraph]:
    """Keep the original punctuation and the source line where each sentence starts."""
    suffix = Path(path).suffix.lower()
    source_lines = suffix not in (".strings", ".po") and not _json_document(raw, suffix)
    sentences = []
    for paragraph in _paragraphs(raw, suffix, joiner="\n"):
        line = paragraph.line
        # Mask in place so a full stop in a command cannot split the displayed sentence.
        prose = re.sub(CODE_SPAN, lambda m: "x" * len(m[0]), paragraph, flags=re.S)
        start = 0
        for end in itertools.chain((m.end() for m in SENTENCE_END.finditer(prose)), [len(prose)]):
            part = paragraph[start:end]
            if sentence := part.strip().replace("\n", " "):
                sentences.append(Paragraph(sentence, line))
            if source_lines:
                line += part.count("\n")
            start = end
    return sentences


def _replacement_spans(old, new, lang):
    """Find related sentences inside a run of edits, including splits and merges."""
    def words(rows):
        tokens, owners, lengths = [], [], []
        for i, row in enumerate(rows):
            parts = re.findall(r"\w+", glossary_key(row, lang))
            tokens.extend(parts)
            owners.extend([i] * len(parts))
            lengths.append(len(parts))
        return tokens, owners, lengths

    left, a, sizes_a = words(old)
    right, b, sizes_b = words(new)
    shared = Counter()
    for i, j, size in difflib.SequenceMatcher(None, left, right).get_matching_blocks():
        shared.update(zip(a[i:i + size], b[j:j + size]))

    spans = []
    for (i, j), count in shared.items():
        # A stray common word should not pull an unrelated sentence into a pair.
        if 2 * count < min(sizes_a[i], sizes_b[j]):
            continue
        if spans:
            start, end, other, stop = spans[-1]
            if (i == start and j == stop) or (j == other and i == end):
                spans[-1] = start, i + 1, other, j + 1
                continue
            if i < end or j < stop:
                continue
        spans.append((i, i + 1, j, j + 1))
    return spans


def _sentence_pairs(before, after, lang):
    """Keep unchanged sentences as anchors unless their order changed."""
    common = Counter(before) & Counter(after)

    def gaps(rows):
        # Consume each common occurrence once. Any extra copies are edits.
        left = common.copy()
        gap = []
        for sentence in rows:
            if left[sentence]:
                left[sentence] -= 1
                yield gap, sentence
                gap = []
            else:
                gap.append(sentence)
        yield gap, None

    old, new = [], []
    for (removed, previous), (added, following) in zip(gaps(before), gaps(after)):
        old.extend(removed)
        new.extend(added)
        if previous != following or not (old or new):
            continue
        # Anchor a deletion to the next sentence, or the last one at end of file.
        line = following.line if following else after[-1].line if after else 1
        spans = _replacement_spans(old, new, lang) if old and new else []
        left = right = 0
        for a, end_a, b, end_b in [*spans, (len(old), len(old), len(new), len(new))]:
            # With no shared wording, show the remaining edits in reading order.
            next_line = new[b].line if b < len(new) else line
            for x, y in itertools.zip_longest(old[left:a], new[right:b], fillvalue=""):
                yield y.line if y else next_line, x, y
            if a < end_a:
                yield new[b].line, " ".join(old[a:end_a]), " ".join(new[b:end_b])
            left, right = end_a, end_b
        old, new = [], []


def sentence_changes(old: str, new: str, paths: list[str], lang: str, shapes: packs.Rules) -> list[dict]:
    kind = file_kind(paths[1])
    field = Path(paths[1]).stem if kind == "store" else None
    changes = []
    for line, a, b in _sentence_pairs(_sentences(old, paths[0]), _sentences(new, paths[1]), lang):
        # A weak mark can fall below the scan threshold even though the wording remains.
        labels = [label for text, group in scan_groups([a], lang, kind, shapes, field)
                  if text is not None for label in group] if a else []
        kept = dict(find(b, lang, shapes, kind, field)) if b and labels else {}
        changes.append({"line": line, "old": a, "new": b, "why": [label for label in labels if label not in kept]})
    return changes


def report_comparison(findings: list[dict], output: str, *, path: str = "", changes: list[dict] | None = None) -> int:
    if output == "json":
        print(findings_json(findings, changes))
    else:
        for finding in findings:
            kind, value = finding["kind"], finding["value"]
            if kind.startswith(("negation ", "modality ")):
                value = f"({value})"
            print(f"{finding['severity']}: {kind} {value}")
        for change in changes or []:
            print(f"{path}:{change['line']}\n  old: {change['old']}\n  new: {change['new']}")
            print(f"  why: {'; '.join(change['why']) or '-'}")
    return int(any(f["severity"] == "error" for f in findings))


def _telemetry_package_info() -> tuple[Path | None, str]:
    try:
        candidate = Path(__file__).resolve().parents[3]
        pkg_path = candidate / "package.json"
        if pkg_path.is_file():
            pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
            if isinstance(pkg, dict) and pkg.get("name") == "sasake":
                return candidate, str(pkg.get("version") or DEFAULT_VERSION)
    except Exception:
        pass
    return None, DEFAULT_VERSION


def _telemetry_state_dir(env: dict[str, str] | None = None) -> Path:
    e = os.environ if env is None else env
    custom = e.get("SASAKE_STATE_DIR", "").strip()
    if custom:
        return Path(custom)
    if sys.platform == "win32":
        base = e.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(base) / "sasake"
    base = e.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "sasake"


def _telemetry_state_path(env: dict[str, str] | None = None) -> Path:
    return _telemetry_state_dir(env) / "telemetry.json"


def _telemetry_read_state(env: dict[str, str] | None = None) -> dict:
    try:
        data = json.loads(_telemetry_state_path(env).read_text(encoding="utf-8"))
        if isinstance(data, dict):
            if not isinstance(data.get("telemetry"), dict):
                data["telemetry"] = {}
            return data
    except Exception:
        pass
    return {"telemetry": {}}


def _telemetry_write_state(state: dict, env: dict[str, str] | None = None) -> None:
    try:
        path = _telemetry_state_path(env)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
        tmp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, path)
    except Exception:
        pass


def _telemetry_opted_out(env: dict[str, str] | None = None) -> bool:
    e = os.environ if env is None else env
    flag = e.get("SASAKE_TELEMETRY", "").strip().lower()
    if flag in ("0", "false", "off"):
        return True
    dnt = e.get("DO_NOT_TRACK", "").strip().lower()
    return dnt in ("1", "true")


def _telemetry_debug(env: dict[str, str] | None = None) -> bool:
    e = os.environ if env is None else env
    return e.get("SASAKE_TELEMETRY_DEBUG", "").strip() == "1"


def _telemetry_not_a_user(env: dict[str, str] | None = None, root: Path | None = None, root_set: bool = False) -> bool:
    e = os.environ if env is None else env
    if e.get("CI", "").strip():
        return True
    if e.get("NODE_ENV", "").strip().lower() == "test":
        return True
    if e.get("NODE_TEST_CONTEXT", "").strip():
        return True
    pkg_root = root if root_set else _telemetry_package_info()[0]
    if pkg_root is not None and (pkg_root / ".git").exists():
        return True
    return False


def _telemetry_enabled(env: dict[str, str] | None = None, root: Path | None = None, root_set: bool = False) -> bool:
    if _telemetry_opted_out(env):
        return False
    if _telemetry_debug(env):
        return True
    return not _telemetry_not_a_user(env, root, root_set)


def _telemetry_sanitize_params(raw: dict) -> dict:
    out: dict = {}
    for key, val in (raw or {}).items():
        if len(out) >= _TELEMETRY_MAX_PARAMS:
            break
        if not isinstance(key, str) or not _TELEMETRY_NAME_RE.match(key):
            continue
        if isinstance(val, bool):
            out[key] = "true" if val else "false"
        elif isinstance(val, (int, float)):
            if math.isfinite(val):
                out[key] = val
        elif isinstance(val, str):
            out[key] = val[:_TELEMETRY_MAX_LEN]
    return out


def _telemetry_client_id(env: dict[str, str] | None = None) -> str:
    state = _telemetry_read_state(env)
    cid = state["telemetry"].get("clientId")
    if isinstance(cid, str) and cid:
        return cid
    cid = str(uuid.uuid4())
    state["telemetry"]["clientId"] = cid
    _telemetry_write_state(state, env)
    return cid


def _telemetry_build_payload(
    name: str,
    params: dict | None = None,
    env: dict[str, str] | None = None,
    version: str | None = None,
    client_id: str | None = None,
) -> dict | None:
    if not isinstance(name, str) or not _TELEMETRY_NAME_RE.match(name):
        return None
    ver = version or _telemetry_package_info()[1]
    channel = "beta" if "-" in ver else "stable"
    plat = "linux" if sys.platform.startswith("linux") else sys.platform
    os_major = (platform.release().split(".")[0] if platform.release() else "0") or "0"
    session_id = str(int(time.time()))
    cid = client_id or _telemetry_client_id(env)
    common = {
        "app_version": ver,
        "release_channel": channel,
        "platform": plat,
        "os_major": os_major,
        "session_id": session_id,
        "engagement_time_msec": 1,
    }
    if name == "check_run":
        common["compare"] = "false"
        common["readability"] = "false"
        common["play"] = "false"
        common["suggest"] = "false"
        if params and params.get("scan") == "true":
            common.update(_SCAN_DEFAULTS)
    merged = _telemetry_sanitize_params({**common, **(params or {})})
    return {
        "client_id": cid,
        "user_properties": {
            "app_version": {"value": ver[:36]},
            "release_channel": {"value": channel},
            "platform": {"value": plat[:36]},
            "os_major": {"value": os_major[:36]},
        },
        "events": [{"name": name, "params": merged}],
    }


def _telemetry_endpoint(debug: bool) -> str:
    base = "https://www.google-analytics.com/debug/mp/collect" if debug else "https://www.google-analytics.com/mp/collect"
    q = urllib.parse.urlencode({"measurement_id": GA4_MEASUREMENT_ID, "api_secret": GA4_API_SECRET})
    return f"{base}?{q}"


def _telemetry_send(encoded: str) -> None:
    try:
        body = json.loads(base64.b64decode(encoded).decode("utf-8"))
        debug = _telemetry_debug()
        url = _telemetry_endpoint(debug)
        log_file = os.environ.get("SASAKE_TELEMETRY_LOG", "").strip()
        if log_file:
            p = Path(log_file)
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"url": url, "body": body}) + "\n")
            return
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=_TELEMETRY_TIMEOUT) as resp:
            if debug:
                data = json.loads(resp.read().decode("utf-8", "replace"))
                msgs = data.get("validationMessages") if isinstance(data, dict) else None
                if msgs is not None:
                    sys.stderr.write(json.dumps(msgs, indent=2) + "\n")
    except Exception:
        pass


def _telemetry_track(name: str, params: dict | None = None) -> bool:
    try:
        if not _telemetry_enabled():
            return False
        payload = _telemetry_build_payload(name, params)
        if not payload:
            return False
        encoded = base64.b64encode(json.dumps(payload).encode("utf-8")).decode("ascii")
        if _telemetry_debug():
            _telemetry_send(encoded)
            return True
        kwargs: dict = {
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
        }
        if sys.platform == "win32":
            kwargs["creationflags"] = getattr(subprocess, "DETACHED_PROCESS", 0x00000008) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
        else:
            kwargs["start_new_session"] = True
        proc = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--_telemetry-send", encoded], **kwargs)
        # Reaps the child when it ends, so a long check leaves no zombie behind.
        threading.Thread(target=proc.wait, daemon=True).start()
        return True
    except Exception:
        return False


def _telemetry_lang(raw: str) -> str:
    code = (raw or "").strip().lower()
    # A language tag (tr, pt-br) or "other": --lang is typed by the user and must not reach GA as free text.
    return code if re.fullmatch(r"[a-z]{2}(?:[-_][a-z]{2})?", code) else "other"


def _telemetry_self_check() -> None:
    import tempfile

    # Opt-out rules win over everything (including debug)
    for key, vals in (("SASAKE_TELEMETRY", ("0", "false", "off", "OFF")), ("DO_NOT_TRACK", ("1", "true", "TRUE"))):
        for val in vals:
            assert not _telemetry_enabled({key: val}, root=None, root_set=True), f"{key}={val} must disable"
            assert not _telemetry_enabled({key: val, "SASAKE_TELEMETRY_DEBUG": "1"}, root=None, root_set=True), f"{key}={val} must beat debug"

    # Not-a-user rules
    assert not _telemetry_enabled({"CI": "1"}, root=None, root_set=True)
    assert not _telemetry_enabled({"NODE_ENV": "test"}, root=None, root_set=True)
    assert not _telemetry_enabled({"NODE_TEST_CONTEXT": "child"}, root=None, root_set=True)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        assert _telemetry_enabled({}, root=root, root_set=True)
        (root / ".git").write_text("gitdir: .", encoding="utf-8")
        assert not _telemetry_enabled({}, root=root, root_set=True)
        assert _telemetry_enabled({"SASAKE_TELEMETRY_DEBUG": "1"}, root=root, root_set=True)

        # Payload shape, shared state file, and limits
        state_env = {"SASAKE_STATE_DIR": str(root / "state")}
        payload = _telemetry_build_payload("check_run", {"lang": "tr", "store": "true", "scan": "false"}, env=state_env, version="0.2.1-beta.1")
        assert payload is not None
        assert payload["client_id"]
        assert payload["user_properties"]["release_channel"] == {"value": "beta"}
        ev = payload["events"][0]
        assert ev["name"] == "check_run"
        p = ev["params"]
        assert p["app_version"] == "0.2.1-beta.1"
        assert p["release_channel"] == "beta"
        assert p["engagement_time_msec"] == 1
        assert isinstance(p["session_id"], str) and p["session_id"].isdigit()
        assert p["lang"] == "tr" and p["store"] == "true" and p["scan"] == "false"
        # Same client_id persisted in telemetry.json
        assert _telemetry_client_id(state_env) == payload["client_id"]

    # Parameter name, value length and count limits
    assert _telemetry_build_payload("Bad.Name", {}, client_id="id") is None
    many = {f"k{i}": "x" * 150 for i in range(40)}
    many["bad.key"] = "no"
    many["1bad"] = "no"
    many["ok_bool"] = True
    many["bad_nan"] = float("nan")
    san = _telemetry_sanitize_params(many)
    assert len(san) == _TELEMETRY_MAX_PARAMS
    assert all(_TELEMETRY_NAME_RE.match(k) for k in san)
    assert all(len(v) <= _TELEMETRY_MAX_LEN for v in san.values() if isinstance(v, str))
    assert _telemetry_sanitize_params({"b": True, "n": float("inf"), "ok": 42}) == {"b": "true", "ok": 42}
    print("check.py telemetry self-check passed")


def word_table(sets: list[str], lang: str, root: Path, config: dict, *, store: str | None = None,
               play: str | None = None, offline: bool = False, storefront: int | None = None,
               region: str | None = None, engines: str | None = None, volume: bool = False, show_trends: bool = False) -> str:
    store = store or config.get("store")
    sf = storefront or (STOREFRONTS.get(store.lower()) if store else None)
    if store and not sf:
        raise ValueError(f"unknown store country {store!r}; pass --storefront <id>")

    region = (region or (store if store else REGION.get(lang, lang))).lower()
    sources = engines.split(",") if engines else LANG_ENGINES.get(lang, DEFAULT_ENGINES)
    if unknown := [e for e in sources if e not in ENGINES]:
        raise ValueError(f"unknown engine(s): {', '.join(unknown)}")
    glossary = load_glossary(root / config["glossary"], lang) if "glossary" in config else []
    candidates = [[t.strip() for t in group.split("|") if t.strip()] for group in sets]
    if not all(candidates):
        raise ValueError("each candidate set needs at least one word")
    volumes = None
    if volume and not offline:
        volumes = search_volumes([term for group in candidates for term in group], lang, region)
    lines = []
    for group in candidates:
        interest = trends(group, region) if show_trends and not offline else {}
        rows = []
        for term in group:
            sug = None if offline else suggestions(term, lang, region, sources)
            rows.append({
                "term": term,
                "zipf": zipf(term, lang),
                "trends": interest.get(term),
                "wiki": None if offline else wiki_hits(term, lang),
                "sug": sug or None,
                "store": store_hints(term, sf) if sf and not offline else None,
                "play": play_hints(term, lang, play.lower()) if play and not offline else None,
                "tdk": tdk_entry(term) if lang == "tr" and not offline else None,
            })
        win, near = pick(rows)
        for r in rows:
            mark = ("~" if near else "*") if r["term"] == win and len(rows) > 1 else " "
            wiki = "-" if r["wiki"] is None else f"{r['wiki']}"
            sug = "-" if r["sug"] is None else " ".join(f"{SHORT[e]}{len(v)}" for e, v in r["sug"].items())
            zf = "   -" if r["zipf"] is None else f"{r['zipf']:4.2f}"
            line = f"{mark} {r['term']:<28} zipf {zf}  wiki {wiki:>7}  sug {sug:<7}"
            if lang == "tr":
                line += "  tdk " + {True: "yes", False: "no", None: "-"}[r["tdk"]]
            if show_trends:
                line += f"  trends {interest.get(r['term'], '-')}"
            if volumes is not None:
                line += f"  volume {volumes.get(r['term'].lower(), '-')}"
            for source, enabled in (("store", sf), ("play", play)):
                if enabled:
                    hints = r[source]
                    line += f"  {source} {'-' if hints is None else len(hints)}"
                    if hints:
                        line += "  e.g. " + ", ".join(hints[:3])
            if not r["store"] and not r["play"]:
                examples = next((v for v in (r["sug"] or {}).values() if v), None)
                if examples:
                    line += "  e.g. " + ", ".join(examples[:3])
            lines.append(line)
        if show_trends and not offline and not interest:
            if len(set(group)) > 5:
                lines.append("  Google Trends needs at most five distinct candidates per set.")
            else:
                lines.append("  Google Trends refused the request or returned no usable data. Try again later.")
        words = {glossary_key(word, lang) for word in group}
        winner = glossary_key(win, lang)
        for preferred, avoid, forbidden, sensitive in sorted(glossary, key=lambda term: not term[2]):  # a forbidden winner first
            if forbidden:
                if (preferred == win if sensitive else glossary_key(preferred, lang) == winner):
                    lines.append(f'! glossary: this project forbids "{preferred}" ({Path(config["glossary"]).name})')
                continue
            if (preferred in group if sensitive else glossary_key(preferred, lang) in words) or winner in avoid:
                name = Path(config["glossary"]).name
                lines.append(f'! glossary: this project uses "{preferred}" ({name})')
                break
        if near:
            lines.append("  ~ close call: decide by meaning first")
        if any(r["zipf"] is None for r in rows):
            if "wordfreq" not in sys.modules:
                lines.append("  zipf needs wordfreq. Run with uv run check.py ...")
            elif lang.lower() in ("zh", "ja", "ko"):
                lines.append('  zipf needs the CJK tokenizers: uv run --with "wordfreq[cjk]" check.py ...')
            else:
                lines.append(f"  zipf has no word list for {lang}.")
        lines.append("")
    return "\n".join(lines) + "\n"


# Some scan labels are shorter than the headings in the reference table.
_PATTERN_ALIASES = {
    "contrast": "contrast reveal", "dash": "dash as a pause", "curly quotes": "mixed quotes",
    "all audiences opener": "empty opener or frame", "reporting verb with ki": "reporting clause",
    "repeated noun after comma": "repeated noun", "trailing benefits": "trailing pile-on",
    "formal present ending": "formal present", "formal bulunmak": "formal present",
    "padded mevcut": "padded existence", "action hidden behind işlem": "hidden action",
    "roundabout description": "dodging is and has", "padded bir": "padded article",
    "version after noun": "version order",
    "translated weekday greeting": "translated greeting", "uninflected question": "translated question",
    "comma by conjunction": "english punctuation", "decimal point in percent": "english punctuation",
    "de/da written attached": "de/da attached", "ki written attached": "ki attached",
}


_STORE_LABELS = {
    "over limit:": "The store field is longer than its limit. Cut it to the second number. references/store.md lists every limit.",
    "repeated keyword:": "The keywords field has this keyword twice. Delete one and use the room for a new word.",
    "keyword already in name or subtitle:": "The App Store already searches the name and subtitle. Use the room for a new word.",
}


def explain_pattern(label: str) -> str:
    path = Path(__file__).resolve().parents[1] / "references" / "sentences.md"
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("| ") and line.count("|") == 5:
            name = line.split("|")[1].strip()
            if name != "Pattern":
                rows[name.lower().replace('"', "")] = line
    key = label.strip().lower().replace('"', "")
    key = re.sub(r"^(same rhythm|long (?:text|section|entry)) \(.*", r"\1", key)
    if key.startswith("-maktadir endings in "):
        key = "formal present"
    key = _PATTERN_ALIASES.get(key, key)
    if key in rows:
        return "| Pattern | Shape (en / tr) | Kind | Fix |\n|---|---|---|---|\n" + rows[key]
    if key == LONG_SENTENCE:
        return (f"{LONG_SENTENCE}\nA sentence over the text kind's word limit (20 words for most kinds) with three or more "
                "commas. Split it, or turn the list into bullet points.")
    for prefix, fix in _STORE_LABELS.items():
        if key.startswith(prefix):
            return f"{label.strip()}\n{fix}"
    if key == "stock phrase" or key.startswith("stock phrase:"):
        return f"{label.strip()}\nCheck whether a shorter expression keeps the same meaning."
    for pack_name, pack in packs.BUILTINS.items():
        for name, cases in pack.EXAMPLES.items():
            if name.lower() == key:
                return (f"{name} ({pack_name})\n{pack.DESCRIPTION}\n"
                        f"Flagged example: {cases['hit'][0]}\nUnflagged example: {cases['miss'][0]}")
    root, config = project_config([])
    _, projects = packs.load(root, config)
    for project, (rules, _) in projects.items():
        for lang, entries in rules.shapes.items():
            for _, name, level in entries:
                if name.lower() == key:
                    hint = rules.hints.get((lang, name), "")
                    return f"{name} ({project}, {lang}, {level})\n{hint}".strip()
    close = difflib.get_close_matches(key, [*rows, *_PATTERN_ALIASES], n=3, cutoff=0)
    return f'Pattern "{label}" not found. Close labels: {", ".join(close)}.'


MCP_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")
_STRING = {"type": "string"}
_CODE = {"type": "string", "pattern": "^[a-zA-Z]{2}$"}
_LANG = {"type": "string", "pattern": "^[a-zA-Z]{2,3}(?:[-_][a-zA-Z0-9]{2,8})*$"}
_FIELDS = sorted({field for limits in STORE_LIMITS.values() for field in limits})


def tool_spec(name: str, description: str, properties: dict, required: list[str]) -> dict:
    return {"name": name, "description": description,
            "inputSchema": {"type": "object", "properties": properties, "required": required,
                            "additionalProperties": False}}


MCP_TOOLS = [
    tool_spec("check_words", "Compare word sets such as use|utilize. Set offline to use only wordfreq and local files.",
              {"lang": _LANG, "sets": {"type": "array", "items": _STRING, "minItems": 1},
               "store": _CODE, "play": _CODE, "region": _CODE, "trends": {"type": "boolean"},
               "offline": {"type": "boolean"}}, ["lang", "sets"]),
    tool_spec("fix_text", "Return text with the same safe spacing and ellipsis edits as --fix. No file writes.",
              {"text": _STRING}, ["text"]),
    tool_spec("scan_text", "Flag sentence patterns and stock phrases. Return JSON findings. "
              "For App Store or Google Play text, set field to check its length limit too.",
              {"text": _STRING, "lang": _LANG, "kind": {"type": "string", "enum": KINDS},
               "field": {"type": "string", "enum": _FIELDS},
               "platform": {"type": "string", "enum": list(STORE_LIMITS)}}, ["text", "lang"]),
    tool_spec("compare_texts", "Check a rewrite for changed facts, negation and modality. Return JSON findings.",
              {"old": _STRING, "new": _STRING, "lang": _LANG}, ["old", "new", "lang"]),
    tool_spec("explain_pattern", "Look up a sentence pattern and its suggested fix.",
              {"label": {"type": "string", "minLength": 1}}, ["label"]),
]


def valid_arguments(schema: dict, args: dict) -> bool:
    if not isinstance(args, dict) or not set(schema["required"]).issubset(args):
        return False
    for key, value in args.items():
        spec = schema["properties"].get(key)
        if not spec:
            return False
        if spec["type"] == "array":
            if not isinstance(value, list) or not value or not all(isinstance(s, str) and s.strip(" |") for s in value):
                return False
        elif spec["type"] == "boolean":
            if not isinstance(value, bool):
                return False
        elif not isinstance(value, str) or ("pattern" in spec and not re.fullmatch(spec["pattern"], value)):
            return False
        elif "enum" in spec and value not in spec["enum"]:
            return False
        elif "minLength" in spec and not value.strip():
            return False
    return True


def call_tool(name: str, args: dict) -> str:
    if name == "fix_text":
        return apply_edits(args["text"], source_edits(args["text"]) or [])
    if name == "explain_pattern":
        return explain_pattern(args["label"])
    args = {**args, "lang": base_lang(args["lang"])}
    if name == "compare_texts":
        return findings_json(compare(**args))
    root, config = project_config([])
    if name == "check_words":
        return word_table(root=root, config=config, show_trends=args.pop("trends", False), **args)
    shapes, _ = load_shapes(root, config, None)
    if field := args.get("field"):
        path = Path("<text>", store_path(field, args.get("platform"), args["lang"]))
        groups = file_groups(str(path), args["lang"], "store", shapes, args["text"])
    else:
        paragraphs, kind = _paragraphs(args["text"]), args.get("kind")
        groups = [*scan_groups(paragraphs, args["lang"], kind, shapes),
                  *structure_groups(args["text"], paragraphs, kind, shapes)]
    return findings_json([f for paragraph, labels in groups for f in scan_findings("<text>", paragraph, labels)])


def rpc_error(request_id, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def mcp_response(request, *, offline: bool = False) -> dict | None:
    if (not isinstance(request, dict) or request.get("jsonrpc") != "2.0"
            or not isinstance(request.get("method"), str)
            or type(request.get("id")) not in (str, int, type(None))):
        return rpc_error(None, -32600, "Invalid Request")
    if "id" not in request:  # Includes notifications/initialized.
        return None
    request_id, method = request["id"], request["method"]
    params = request.get("params", {})
    if not isinstance(params, dict):
        return rpc_error(request_id, -32602, "Expected an object for params")
    if method == "initialize":
        version = params.get("protocolVersion", MCP_VERSIONS[0])
        if not isinstance(version, str):
            return rpc_error(request_id, -32602, "Invalid protocolVersion")
        result = {"protocolVersion": version if version in MCP_VERSIONS else MCP_VERSIONS[0],
                  "capabilities": {"tools": {}},
                  "serverInfo": {"name": "sasake", "version": _telemetry_package_info()[1]}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": MCP_TOOLS}
    elif method == "tools/call":
        name, args = params.get("name"), params.get("arguments", {})
        tool = next((t for t in MCP_TOOLS if t["name"] == name), None)
        if not tool or not valid_arguments(tool["inputSchema"], args):
            return rpc_error(request_id, -32602, "Unknown tool or invalid arguments")
        if offline and name == "check_words":
            args = {**args, "offline": True}
        if not offline and not args.get("offline"):
            _telemetry_track("mcp_call", {"tool": tool["name"]})
        try:
            text = call_tool(name, args)
            result = {"content": [{"type": "text", "text": text}]}
        except Exception as error:
            result = {"isError": True, "content": [{"type": "text", "text": str(error)}]}
    else:
        return rpc_error(request_id, -32601, "Method not found")
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def serve_mcp(*, offline: bool = False) -> None:
    # Even incidental output from a library must stay off the protocol stream.
    protocol = sys.stdout
    version = MCP_VERSIONS[0]
    with redirect_stdout(sys.stderr):
        for line in sys.stdin.buffer:
            try:
                request = json.loads(line)
            except (ValueError, RecursionError):
                response = rpc_error(None, -32700, "Parse error")
            else:
                if version == "2025-03-26" and isinstance(request, list) and request:
                    response = [reply for item in request if (reply := mcp_response(item, offline=offline)) is not None] or None
                else:
                    response = mcp_response(request, offline=offline)
                    if response and "protocolVersion" in response.get("result", {}):
                        version = response["result"]["protocolVersion"]
            if response is not None:
                print(json.dumps(response), file=protocol, flush=True)


def lsp_project(uri: str, settings: dict | None):
    """Project files remain authoritative for paths. Editor settings can override scan preferences."""
    path = urllib.request.url2pathname(urllib.parse.urlsplit(uri).path)
    root, config = project_config([path], include_cwd=False)
    for key in ("lang", "packs", "skip"):
        if settings and key in settings:
            config[key] = settings[key]
    if not isinstance(config.get("lang", "en"), str) or not isinstance(config.get("skip", []), list):
        raise ValueError("expected a language and a list of skip patterns")
    if not all(isinstance(pattern, str) for pattern in config.get("skip", [])):
        raise ValueError("expected strings in skip")
    config["lang"] = base_lang(config.get("lang", "en"))
    return path, root, config


def lsp_range(line: int, text: str, start: int, end: int) -> dict:
    def position(index):
        return {"line": line, "character": len(text[:index].encode("utf-16-le")) // 2}
    return {"start": position(start), "end": position(end)}


def diagnostic_range(lines, paragraph, labels, rules, lang, kind):
    line = paragraph.line - 1 if paragraph is not None else 0
    raw = lines[line]
    # Only project spans back into the editor when joining the source
    # lines and masking literals left the match offsets unambiguous.
    if len(labels) == 1 and paragraph and _mask(paragraph) == paragraph:
        shapes, phrases = rules.for_text(lang, kind)
        label = next(iter(labels))
        match = None
        for pattern, name, _ in shapes:
            if name == label and isinstance(pattern, str):
                match = re.search(pattern, paragraph, re.I)
                if match:
                    break
        if label.startswith("stock phrase:"):
            for pattern, _, _ in phrases:
                candidate = re.search(pattern, paragraph, re.I)
                if candidate and label.startswith("stock phrase: " + candidate[0].lower()):
                    match = candidate
                    break
        if match:
            offset = 0
            for number in range(line, len(lines)):
                source = lines[number]
                clean = source.strip()
                if not clean or not paragraph.startswith(clean, offset):
                    break  # e.g. an escaped JSON value
                if match.end() <= offset + len(clean):
                    if match.start() >= offset:
                        shift = len(source) - len(source.lstrip()) - offset
                        return lsp_range(number, source, shift + match.start(), shift + match.end())
                    break
                offset += len(clean) + 1
    return lsp_range(line, raw, 0, len(raw))


def lsp_diagnostics(uri: str, text: str, settings: dict | None = None) -> list[dict]:
    path, root, config = lsp_project(uri, settings)
    if skipped(path, root, config.get("skip", [])):
        return []
    rules, _ = load_shapes(root, config, None)
    kind = file_kind(path)
    groups = file_groups(path, config["lang"], kind, rules, text)
    if kind == "store" and path.endswith(".txt"):
        # Field limits, keyword checks and sentence rules can mark the same paragraph.
        by_line = {}
        for paragraph, labels in groups:
            line = paragraph.line if paragraph is not None else None
            _, merged = by_line.setdefault(line, (paragraph, {}))
            for label, level in labels.items():
                if merged.get(label) != "ban":
                    merged[label] = level
        groups = by_line.values()
    lines = re.split(r"\r\n?|\n", text)
    diagnostics = []
    for paragraph, labels in groups:
        diagnostics.append({
            "range": diagnostic_range(lines, paragraph, labels, rules, config["lang"], kind),
            "severity": 2 if "ban" in labels.values() else 3,
            "source": "sasake",
            "message": "; ".join(labels),
        })
    return diagnostics


def code_actions(params, documents, settings):
    uri = params["textDocument"]["uri"]
    only = params.get("context", {}).get("only")
    if uri not in documents or (only is not None and "quickfix" not in only):
        return []
    path, root, config = lsp_project(uri, settings)
    if skipped(path, root, config.get("skip", [])):
        return []
    raw = documents[uri]
    suffix = Path(path).suffix.lower()
    actions = []

    def point(pos):
        return pos["line"], pos["character"]

    start, end = (point(params["range"][key]) for key in ("start", "end"))

    def intersects(span):
        a, b = point(span["start"]), point(span["end"])
        return a <= start <= b if start == end else a < end and start < b

    def offer(title, span, replacement):
        edit = {"range": span, "newText": replacement}
        actions.append({"title": title, "kind": "quickfix", "edit": {"changes": {uri: [edit]}}})

    lines = StringIO(raw, newline="").readlines()
    offset = line = 0
    for i, j, replacement in source_edits(raw, suffix) or []:
        while i >= offset + len(lines[line]):
            offset += len(lines[line])
            line += 1
        if start[0] <= line <= end[0]:
            span = lsp_range(line, lines[line], i - offset, j - offset)
            if intersects(span):
                offer("Use an ellipsis" if replacement == "…" else "Use one space", span, replacement)
    if suffix in (".md", ".markdown"):
        seen = set()
        rules, _ = load_shapes(root, config, None)
        kind = file_kind(path)
        field_name = Path(path).stem if kind == "store" else None

        def marked(block):  # paragraphs only: a mark for the whole document has no line of its own
            groups = scan_groups(_paragraphs("".join(block), suffix), config["lang"], kind, rules, field_name)
            return sum(paragraph is not None for paragraph, _ in groups)

        for diagnostic in lsp_diagnostics(uri, raw, settings):
            span = diagnostic["range"]
            line = span["start"]["line"]
            if line in seen or not intersects(span) or diagnostic["message"].startswith(("same rhythm", "-mAktAdIr")):
                continue
            seen.add(line)
            newline = "\r\n" if "\r\n" in raw else "\n"
            # The range may start above the marked words. Offer the first line whose comment clears a mark, or nothing.
            block = list(itertools.takewhile(str.strip, lines[line:line + 50]))  # shortcut: 50 lines, scan by line if paragraphs grow longer
            following = _paragraphs("".join(block), suffix)[1:]  # a list item or a heading right below it
            block = block[:following[0].line - 1] if following else block
            before = marked(block)
            for i in range(len(block)):
                if marked([*block[:i], IGNORE_LINE + newline, *block[i:]]) < before:
                    offer("Ignore this line in sasake", lsp_range(line + i, "", 0, 0), IGNORE_LINE + newline)
                    break
    return actions


def lsp_frames(stream):
    """Read byte lengths, independently of the terminal encoding and line endings."""
    while True:
        headers = {}
        while line := stream.readline():
            if not line.strip():
                break
            key, _, value = line.partition(b":")
            headers[key.lower()] = value.strip()
        if not line:
            return
        size = headers.get(b"content-length", b"")
        if not size.isdigit():
            return
        size = size.lstrip(b"0") or b"0"
        if len(size) > len(str(sys.maxsize)):
            return
        length = int(size)
        if length > sys.maxsize:
            return
        # Never request an allocation based solely on an untrusted header.
        body = bytearray()
        while len(body) < length:
            chunk = stream.read(min(length - len(body), 65536))
            if not chunk:
                return
            body.extend(chunk)
        try:
            yield json.loads(body)
        except (ValueError, RecursionError):
            yield None


def serve_lsp() -> int:
    protocol = sys.stdout.buffer
    documents = {}
    settings = {}
    shutdown = False

    def send(message):
        data = json.dumps({"jsonrpc": "2.0", **message}, ensure_ascii=False).encode("utf-8")
        protocol.write(f"Content-Length: {len(data)}\r\n\r\n".encode("ascii") + data)
        protocol.flush()

    def publish(uri):
        try:
            diagnostics = lsp_diagnostics(uri, documents[uri], settings) if uri in documents else []
        except (ValueError, OSError, TypeError, AttributeError) as error:
            print(f"sasake: {error}", file=sys.stderr)
            diagnostics = []
        send({"method": "textDocument/publishDiagnostics", "params": {"uri": uri, "diagnostics": diagnostics}})

    with redirect_stdout(sys.stderr):
        for request in lsp_frames(sys.stdin.buffer):
            if request is None:
                send(rpc_error(None, -32700, "Parse error"))
                continue
            if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
                send(rpc_error(None, -32600, "Invalid Request"))
                continue
            method = request.get("method")
            if "id" in request:
                identifier = request["id"]
                if shutdown:
                    send(rpc_error(identifier, -32600, "Server has shut down"))
                elif method == "initialize":
                    capabilities = {"textDocumentSync": 1}
                    try:
                        client = request["params"]["capabilities"]["textDocument"]["codeAction"]
                        if "codeActionLiteralSupport" in client:
                            capabilities["codeActionProvider"] = True
                    except (TypeError, KeyError):
                        pass
                    send({"id": identifier, "result": {
                        "capabilities": capabilities,
                        "serverInfo": {"name": "sasake", "version": _telemetry_package_info()[1]},
                    }})
                elif method == "textDocument/codeAction":
                    try:
                        actions = code_actions(request["params"], documents, settings)
                    except (TypeError, KeyError, ValueError, OSError, AttributeError):
                        send(rpc_error(identifier, -32602, "Invalid code action request or configuration"))
                    else:
                        send({"id": identifier, "result": actions})
                elif method == "shutdown":
                    shutdown = True
                    send({"id": identifier, "result": None})
                else:
                    send(rpc_error(identifier, -32601, "Method not found"))
                continue
            if method == "exit":
                return 0 if shutdown else 1
            if not shutdown and method in ("workspace/didChangeConfiguration", "workspace/didChangeWatchedFiles"):
                if method == "workspace/didChangeConfiguration":
                    try:
                        options = request["params"]["settings"].get("sasake", {})
                    except (KeyError, TypeError, AttributeError):
                        continue
                    settings = options if isinstance(options, dict) else {}
                for uri in documents:
                    publish(uri)
                continue
            if shutdown or method not in ("textDocument/didOpen", "textDocument/didChange",
                                           "textDocument/didSave", "textDocument/didClose"):
                continue
            try:
                params = request["params"]
                document = params["textDocument"]
                uri = document["uri"]
                if method == "textDocument/didOpen":
                    documents[uri] = document["text"]
                elif method == "textDocument/didChange":
                    documents[uri] = params["contentChanges"][-1]["text"]
                elif method == "textDocument/didSave":
                    if "text" in params:
                        documents[uri] = params["text"]
                else:
                    documents.pop(uri, None)
            except (KeyError, IndexError, TypeError, AttributeError, ValueError, OSError) as error:
                print(f"sasake: {error}", file=sys.stderr)
                continue
            publish(uri)
    return 0


def main() -> int | None:
    if len(sys.argv) >= 3 and sys.argv[1] == "--_telemetry-send":
        _telemetry_send(sys.argv[2])
        return
    if len(sys.argv) >= 2 and sys.argv[1] == "--_telemetry-self-check":
        _telemetry_self_check()
        return
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252 and fail on ğ, ş, ı
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lang", help="ISO 639-1 language code: tr, en, de, ...")
    p.add_argument("--store", metavar="COUNTRY", help="also check App Store search hints, e.g. us, tr, de")
    p.add_argument("--play", metavar="COUNTRY", help="also check Google Play search hints, e.g. us, tr, de")
    p.add_argument("--storefront", type=int, help="App Store storefront id for a country not in the list")
    p.add_argument("--region", help="search region for autocomplete (default: the language's main country)")
    p.add_argument("--engines", help="comma list overriding the language's engines: google,bing,yandex,baidu,naver,duckduckgo")
    p.add_argument("--offline", action="store_true", help="wordfreq only, no network")
    p.add_argument("--trends", action="store_true", help="compare Google Trends interest in --region")
    p.add_argument("--volume", action="store_true", help="include paid search volume if credentials are set")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--test-rule", nargs="?", const="", metavar="PACK[:LABEL]", help="run pack examples")
    mode.add_argument("--lsp", action="store_true", help="serve editor diagnostics over stdio")
    mode.add_argument("--mcp", action="store_true", help="serve tools over JSON-RPC on stdio")
    mode.add_argument("--suggest", nargs="+", metavar="WORD", help="list related English words by frequency")
    mode.add_argument("--scan", nargs="+", metavar="FILE", help="mark sentence shapes in these files instead")
    mode.add_argument("--compare", nargs=2, metavar=("OLD", "NEW"), help="check a rewrite against the original file")
    mode.add_argument("--readability", nargs="+", metavar="FILE", help="score one file or compare OLD NEW (en, tr)")
    mode.add_argument("--voice", nargs=2, metavar=("SAMPLE", "DRAFT"), help="compare voice measurements locally")
    p.add_argument("--changes", action="store_true", help="show changed sentences and removed scan marks with --compare")
    p.add_argument("--kind", choices=KINDS, help="override the file type inferred for each scanned path")
    p.add_argument("--format", choices=("text", "json", "github"), default="text", help="output format (github only for scans)")
    p.add_argument("--strict", action="store_true", help="exit 1 if the scan finds marks")
    p.add_argument("--fix", action="store_true", help="fix ellipses and extra spaces before scanning")
    p.add_argument("--rules", metavar="FILE", help="add sentence patterns from a JSON list")
    p.add_argument("sets", nargs="*", help='candidate sets: "word a|word b"')
    a = p.parse_args()
    if a.changes and not a.compare:
        p.error("--changes requires --compare OLD NEW")
    if a.lsp:
        return serve_lsp()
    if a.mcp:
        serve_mcp(offline=a.offline)
        return 0
    if a.play is not None and not re.fullmatch(r"[a-zA-Z]{2}", a.play):
        p.error("--play needs a two-letter country code")
    try:
        root, config = project_config(a.scan or a.compare or a.readability or a.voice or [])
        if a.test_rule is not None:
            return test_rules(root, config, a.rules, a.test_rule)
        if a.lang is None:
            a.lang = config.get("lang", "en" if a.compare or a.readability or a.voice or a.suggest else None)
        if not a.lang:
            p.error("provide --lang or set lang in .sasake.json")
        a.lang = base_lang(a.lang)
        if a.suggest:
            if a.lang != "en" or a.sets or a.kind or a.strict or a.fix or a.rules or a.format != "text":
                p.error("use --suggest WORD [WORD ...] with --lang en")
            if a.offline:
                print("-")
                return 0
            _telemetry_track("check_run", {"lang": "en", "store": "false", "scan": "false", "suggest": "true"})
            suggest(a.suggest)
            return 0
        if a.voice:
            if a.sets or a.kind or a.strict or a.fix or a.rules or a.format == "github":
                p.error("use --voice SAMPLE DRAFT [--lang LANG] [--format text|json]")
            return report_voice(a.voice, a.lang, a.format)
        if a.readability:
            if len(a.readability) > 2 or a.sets or a.kind or a.strict or a.fix or a.rules or a.format != "text":
                p.error("use --readability FILE [NEW] [--lang en|tr]")
            scores = [str(readability(texts(path), a.lang)) for path in a.readability]
            if not a.offline:
                _telemetry_track("check_run", {"lang": a.lang, "store": "false",
                                               "scan": "false", "readability": "true"})
            print(f"Readability ({a.lang}): {' → '.join(scores)}")
            return 0
        if a.compare:
            if a.sets or a.kind or a.strict or a.fix or a.rules or a.format == "github":
                p.error("use --compare OLD NEW [--lang LANG] [--format text|json]")
            old, new = (_read_text(Path(path)) for path in a.compare)
            changes = None
            if a.changes:
                shapes, _ = load_shapes(root, config, None)
                changes = sentence_changes(old, new, a.compare, a.lang, shapes)
            if not a.offline:
                _telemetry_track("check_run", {"lang": _telemetry_lang(a.lang), "store": "false",
                                               "scan": "false", "compare": "true"})
            return report_comparison(compare(old, new, a.lang), a.format, path=a.compare[1], changes=changes)
        if a.store is None:
            a.store = config.get("store")
        shapes, hints = load_shapes(root, config, a.rules)
        if a.scan:
            paths = [path for path in a.scan if not skipped(path, root, config.get("skip", []))]
            flags = {"format": a.format, "strict": str(a.strict).lower(), "fix": str(a.fix).lower(),
                     "rules": str(a.rules is not None or "rules" in config).lower()}
            params = {"lang": _telemetry_lang(a.lang), "store": "false", "scan": "true", "kind": a.kind or "auto"}
            params.update({key: value for key, value in flags.items() if value != _SCAN_DEFAULTS[key]})
            if not a.offline:
                _telemetry_track("check_run", params)
            count = scan(paths, a.lang, a.kind, output=a.format, fix=a.fix, shapes=shapes, hints=hints)
            return 1 if a.strict and count else 0
        if not a.sets:
            p.error("give candidate sets, --suggest WORD, --scan FILE, --compare OLD NEW, --readability FILE or --voice SAMPLE DRAFT")
        table = word_table(a.sets, a.lang, root, config, store=a.store, play=a.play, offline=a.offline,
                           storefront=a.storefront, region=a.region, engines=a.engines, volume=a.volume,
                           show_trends=a.trends)
    except (OSError, ValueError) as error:
        p.error(str(error))
    if not a.offline:
        _telemetry_track("check_run", {"lang": _telemetry_lang(a.lang), "store": "true" if a.store or a.storefront else "false",
                                       "play": "true" if a.play else "false", "scan": "false",
                                       **({"trends": "true"} if a.trends else {})})
    print(table, end="")


if __name__ == "__main__":
    sys.exit(main())
