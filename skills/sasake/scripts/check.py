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

--scan checks each paragraph for sentence patterns and stock phrases. One strong mark
or two weak marks trigger a warning. It also flags uniform sentence lengths and frequent
Turkish -makta or -mekte endings across a file. Use --kind to override the file type
inferred from the path. See references/sentences.md.
"""
from __future__ import annotations

import argparse, base64, hashlib, json, math, os, platform, re, statistics, subprocess, sys, threading, time, urllib.parse, urllib.request, uuid
from pathlib import Path

GA4_MEASUREMENT_ID = "G-90VG46ZDBW"
GA4_API_SECRET = "Xilr3v8wTcCsnjaKJDbG3g"
DEFAULT_VERSION = "0.3.0"
_TELEMETRY_NAME_RE = re.compile(r"^[a-z][a-z0-9_]{0,39}$")
_TELEMETRY_MAX_PARAMS = 25
_TELEMETRY_MAX_LEN = 100
_TELEMETRY_TIMEOUT = 1.5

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
        from wordfreq import zipf_frequency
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
# Every entry is (regex, label, kind). kind "ban" warns even once; "cap" is weak and warns only when
# a second mark meets it in the same paragraph. Per-language shapes and stock phrases live in
# patterns_<lang>.py next to this script.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import patterns_en, patterns_tr  # noqa: E402

SHAPES = {
    "any": [(r"\s[—–]\s|—", "dash", "ban"),
            (r"(^|[.!?]\s+)\S+(\s\S+){0,2}\?\s+\w", "question, then answer", "ban")],
    "en": patterns_en.SHAPES,
    "tr": patterns_tr.SHAPES,
}
# Stock phrases: (regex, plain alternative or "", kind). Matched case-insensitively.
PHRASES = {"en": patterns_en.PHRASES, "tr": patterns_tr.PHRASES}
LONG_SENTENCE = "long sentence, many commas"
KINDS = ("readme", "changelog", "store", "ui", "docs")
TR_DENSITY_LIMIT = 0.30
RHYTHM_CV_LIMIT = 0.30
LIST_ITEM = re.compile(r"^(?:[-*]|\d+\.)\s+")


def file_kind(path: str) -> str | None:
    """Follow fileKind in hooks/sasake.js, grouping localization files under ui."""
    name = "/" + str(path).replace("\\", "/").lower()
    if re.search(r"\.(xcstrings|strings|stringsdict)$|/res/values[^/]*/strings\.xml$", name):
        return "ui"
    if re.search(r"/fastlane/metadata/|/metadata/.+\.txt$|/(store|app-?store|play-?store|listing)/", name):
        return "store"
    if re.search(r"/readme[^/]*$", name):
        return "readme"
    if re.search(r"/(changelog|changes|history|news)(\.[a-z]+)?$|/release[-_ ]?notes?[^/]*$|whats[-_ ]?new", name):
        return "changelog"
    if re.search(r"/docs/.+\.mdx?$", name):
        return "docs"
    if re.search(r"\.(arb|po|xliff|xlf)$|/(locales?|i18n|l10n|translations)/", name):
        return "ui"
    return None


def texts(path: str) -> list[str]:
    """Return JSON string values or paragraphs outside code fences, tables and blockquotes."""
    raw = Path(path).read_text(encoding="utf-8")
    try:
        data = json.loads(raw)
    except ValueError:
        out, lines = [], []
        fence = None
        for line in raw.splitlines():
            line = line.strip()
            if fence:
                if line.startswith(fence):
                    fence = None
                continue
            if line.startswith(("```", "~~~")):
                fence = line[:3]
            skip = not line or fence is not None or line.startswith((">", "|"))
            heading = line.startswith("#")
            if lines and (skip or heading or LIST_ITEM.match(line)):
                out.append(" ".join(lines))
                lines = []
            if heading:
                out.append(line)
            elif not skip:
                lines.append(line)
        if lines:
            out.append(" ".join(lines))
        return out
    out, stack = [], [data]
    while stack:
        v = stack.pop()
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, (dict, list)):
            stack.extend(v.values() if isinstance(v, dict) else v)
    return out


def _mask(text: str, *, code: str = "code", quotation: str = '"".') -> str:
    text = re.sub(r"`[^`]*`", code, text)
    return re.sub(r'"[^"]*"|“[^”]*”|«[^»]*»|„[^“”]*[“”]', quotation, text)


def find(text: str, lang: str) -> list[tuple[str, str]]:
    """Every shape and stock phrase in one text as (label, kind), before any paragraph rule."""
    text = _mask(text)
    found = [(label, kind) for rx, label, kind in SHAPES["any"] + SHAPES.get(lang, []) if re.search(rx, text, re.I)]
    for rx, plain, kind in PHRASES.get(lang, []):
        if m := re.search(rx, text, re.I):
            found.append((f"stock phrase: {m.group(0).lower()}" + (f" (try: {plain})" if plain else ""), kind))
    if any(len(s.split()) > 20 and s.count(",") > 2 for s in re.split(r"(?<=[.!?])\s+", text)):
        found.append((LONG_SENTENCE, "ban"))
    return found


def marks(text: str, lang: str) -> list[str]:
    return [label for label, _ in find(text, lang)]


def doc_marks(paragraphs: list[str], lang: str, kind: str | None) -> list[str]:
    """Check sentence endings and length variation across a file."""
    check_rhythm = kind not in ("ui", "store")
    if not check_rhythm and lang != "tr":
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
            if lang == "tr" and re.search(r"\w(?:makta(?:dır)?|mekte(?:dir)?)$", sentence, re.I):
                formal += 1
    warnings = []
    if lang == "tr" and len(lengths) >= 5:
        share = formal / len(lengths)
        if share > TR_DENSITY_LIMIT:
            warnings.append(f"-mAktAdIr endings in {share:.0%} of sentences")
    if check_rhythm and len(lengths) >= 6:
        cv = statistics.stdev(lengths) / statistics.mean(lengths)
        if cv < RHYTHM_CV_LIMIT:
            warnings.append(f"same rhythm (sentence length CV {cv:.2f})")
    return warnings


def scan(paths: list[str], lang: str, kind: str | None = None) -> None:
    n = 0
    for path in paths:
        current_kind = kind or file_kind(path)
        paragraphs = texts(path)
        for t in paragraphs:
            found = find(t, lang)
            if current_kind == "ui":
                found = [mark for mark in found if mark[0] != LONG_SENTENCE]
            if len(found) >= 2 or any(level == "ban" for _, level in found):
                n += 1
                print(f"{path}: {', '.join(label for label, _ in found)}: {t[:120]}")
        for warning in doc_marks(paragraphs, lang, current_kind):
            n += 1
            print(f"{path}: {warning}")
    print(f"{n} marked. Rewrite each from its meaning, or keep it if it is right (references/sentences.md)." if n else "No marks. Still read the text out loud.")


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


def main() -> None:
    if len(sys.argv) >= 3 and sys.argv[1] == "--_telemetry-send":
        _telemetry_send(sys.argv[2])
        return
    if len(sys.argv) >= 2 and sys.argv[1] == "--_telemetry-self-check":
        _telemetry_self_check()
        return
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252 and fail on ğ, ş, ı
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lang", required=True, help="ISO 639-1 language code: tr, en, de, ...")
    p.add_argument("--store", metavar="COUNTRY", help="also check App Store search hints, e.g. us, tr, de")
    p.add_argument("--storefront", type=int, help="App Store storefront id for a country not in the list")
    p.add_argument("--region", help="search region for autocomplete (default: the language's main country)")
    p.add_argument("--engines", help="comma list overriding the language's engines: google,bing,yandex,baidu,naver,duckduckgo")
    p.add_argument("--offline", action="store_true", help="wordfreq only, no network")
    p.add_argument("--scan", nargs="+", metavar="FILE", help="mark sentence shapes in these files instead")
    p.add_argument("--kind", choices=KINDS, help="override the file type inferred for each scanned path")
    p.add_argument("sets", nargs="*", help='candidate sets: "word a|word b"')
    a = p.parse_args()
    if a.scan:
        _telemetry_track("check_run", {"lang": _telemetry_lang(a.lang), "store": "false", "scan": "true",
                                       "kind": a.kind or "auto"})
        return scan(a.scan, a.lang, a.kind)
    if not a.sets:
        p.error("give candidate sets or --scan FILE")
    sf = a.storefront or (STOREFRONTS.get(a.store.lower()) if a.store else None)
    if a.store and not sf:
        p.error(f"unknown store country {a.store!r}; pass --storefront <id>")

    region = (a.region or (a.store if a.store else REGION.get(a.lang, a.lang))).lower()
    engines = a.engines.split(",") if a.engines else LANG_ENGINES.get(a.lang, DEFAULT_ENGINES)
    if unknown := [e for e in engines if e not in ENGINES]:
        p.error(f"unknown engine(s): {', '.join(unknown)}")
    if not a.offline:  # --offline promises no network at all
        _telemetry_track("check_run", {"lang": _telemetry_lang(a.lang), "store": "true" if sf else "false", "scan": "false"})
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
