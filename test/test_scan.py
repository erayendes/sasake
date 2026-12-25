"""Scan cases for check.py: every shape catches its "hit" sentences and leaves its "miss" ones.

    uv run --no-project --python 3.12 python -m unittest discover -s test -p "test_*.py"
"""
import json, os, sys, time, unittest
from pathlib import Path

os.environ.setdefault("SASAKE_TELEMETRY", "0")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "sasake" / "scripts"))
import check  # noqa: E402


def labels(text, lang):
    return [label for label, _ in check.find(text, lang)]


def has(found, label):
    return any(l == label or l.startswith(label + ":") or l.startswith(label + " ") for l in found)


def scan(text, lang):
    return list(check.scan_groups(check._paragraphs(text), lang, None, check.SHAPES))


class ScanCases(unittest.TestCase):
    def test_installed_packs_include_every_case(self):
        for path in sorted((ROOT / "test" / "scan_cases").glob("*.json")):
            examples = check.packs.BUILTINS[path.stem].EXAMPLES
            for case in json.loads(path.read_text(encoding="utf-8")):
                with self.subTest(lang=path.stem, label=case["label"]):
                    for outcome in ("hit", "miss"):
                        self.assertLessEqual(set(case[outcome]), set(examples[case["label"]][outcome]))

    def test_cases(self):
        for path in sorted((ROOT / "test" / "scan_cases").glob("*.json")):
            lang = path.stem
            for case in json.loads(path.read_text(encoding="utf-8")):
                for text in case["hit"]:
                    with self.subTest(lang=lang, label=case["label"], hit=text):
                        self.assertTrue(has(labels(text, lang), case["label"]), labels(text, lang))
                for text in case["miss"]:
                    with self.subTest(lang=lang, label=case["label"], miss=text):
                        self.assertFalse(has(labels(text, lang), case["label"]), labels(text, lang))

    def test_english_reference_examples_marked(self):
        path = ROOT / "skills/sasake/references/examples-en.md"
        examples = []
        machine_like = False
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.startswith("|"):
                machine_like = False
            elif line.startswith("| Machine-like |"):
                machine_like = True
            elif machine_like and line.startswith("| "):
                examples.append(line.split("|")[1].strip())
        # Count each row once, both before and after the paragraph threshold.
        self.assertGreaterEqual(sum(bool(check.find(text, "en")) for text in examples), 117)
        self.assertGreaterEqual(sum(bool(scan(text, "en")) for text in examples), 69)

    def test_english_openers_and_hedges_need_a_second_mark(self):
        for text, label in (
            ("I'm not saying documentation does not matter.", "unasked objection"),
            ("A tempting approach would be to restart the service.", "unasked objection"),
            ("Experts believe daily practice helps.", "unnamed source"),
            ("Studies show that practice helps.", "unnamed source"),
            ("The change may potentially help.", "double hedge"),
            ("Furthermore, exports include dates.", "stock phrase"),
            ("Moreover, exports include dates.", "stock phrase"),
            ("Thank you for your patience and understanding.", "stock phrase"),
            ("We reply in a timely manner.", "stock phrase"),
            ("As previously mentioned, the trial lasts a week.", "stock phrase"),
            ("Let's be honest, nobody reads a long form.", "stock phrase"),
            ("We'll be honest: the old design was slow.", "stock phrase"),
        ):
            with self.subTest(text=text):
                found = check.find(text, "en")
                self.assertEqual([level for _, level in found], ["cap"])
                mark = found[0][0]
                self.assertTrue(has([mark], label), mark)
                self.assertEqual(scan(text, "en"), [])
                paragraph = text + " Just tap Save."
                self.assertEqual(scan(paragraph, "en"), [(paragraph, {mark: "cap", "filler word": "cap"})])

    def test_english_stock_phrases_and_verdicts_warn_alone(self):
        for text in (
            "We're thrilled to announce offline search.", "We're excited to announce shared lists.",
            "We apologize for any inconvenience.", "Your satisfaction is our top priority.",
            "I hope this email finds you well.", "I wanted to reach out.",
            "That is the real win.", "Here is why that matters.",
        ):
            with self.subTest(text=text):
                self.assertTrue(scan(text, "en"))

    def test_paste_marks_warn_alone_in_every_kind_and_language(self):
        for case in json.loads((ROOT / "test/scan_cases/any.json").read_text(encoding="utf-8")):
            for lang in ("en", "tr", "de"):
                for kind in (*check.KINDS, None):
                    with self.subTest(lang=lang, kind=kind, label=case["label"]):
                        text = case["hit"][0]
                        groups = check.scan_groups(check._paragraphs(text), lang, kind, check.SHAPES)
                        self.assertEqual(list(groups), [(text, {case["label"]: "ban"})])

    def test_placeholders_are_specific_and_skip_code_links_and_ui_formats(self):
        for lang, hit, clean in (
            ("en", "[YOUR COMPANY NAME]", [
                "See `[Your Name]` or ``[Company Email]``.", "<code>[Your Name]</code>",
                "[Your account][1]", "[Your account]: https://example.org/", "[Your Name](contact)",
                "[Profile][Your Name]", "- [ ] Write your name.", "- [x] Save", "[Your files]",
                "Choose Profile > [your name] > Photo.", "Open Account → [Your Name].",
                "Hi %@, %1$s, {name}, {{user.name}}, ${user}, %(name)s, [0].",
            ]),
            ("tr", "[ŞİRKET ADI]", [
                "`[Adınız]` yazın.", "[Adınız][profil]", "[Şirket Adı]: /bilgi", "Adınız ve soyadınız",
                "- [x] Kaydet", "[Ayarlar]", "Merhaba %1$@, {ad}, {{adınız}}, [isim].",
                "Profil > [Adınız] > Fotoğraf yolunu izleyin.", "[Adınız] › Bilgiler",
            ]),
        ):
            self.assertIn("unfilled placeholder", labels(hit, lang))
            for text in clean:
                with self.subTest(text=text):
                    self.assertEqual(check.find(text, lang, kind="ui"), [])

    def test_invisible_characters_depend_on_their_context(self):
        for text in ("a\u2060b", "A\u202eB", "x\U000e0061y", "👋 hello\u200dworld", "سلام a\u200cb"):
            with self.subTest(text=text):
                self.assertIn("invisible character", labels(text, "any"))
        for text in (
            "A\u00a0B", "co\u00adoperate", "ön\u00adsöz", "siyah\u2060-\u2060beyaz", "•\u2060 \u2060Dosya",
            "می\u200cنویسم", "ب\u200dت", "ن\u200cه", "क्\u200cष", "ക്\u200dഷ", "বাংলা ক্\u200dষ",
            "👨‍👩‍👧‍👦", "👩🏽‍🔧", "🏳️‍🌈", "❤️‍🔥", "🇹🇷",
            "🏴\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f",
            "\u200fالعربية 12\u200e", "ភាសា\u200bខ្មែរ", "ภาษา\u200bไทย", "עברית \u200eABC\u200f", "للنسخ\u061c",
        ):
            with self.subTest(text=text):
                self.assertEqual(labels(text, "any"), [])

    def test_negation_lists_and_leading_contrast_warn_alone(self):
        for lang, text, label in (
            ("en", "No ads, no tracking.", "negation list"),
            ("en", "No detector promises. No invented details.", "negation list"),
            ("tr", "Reklam yok, abonelik yok.", "negation list"),
            ("tr", "Reklam yok. Abonelik yok.", "negation list"),
            ("en", "Not artificial disguise, but honest assistance.", "contrast"),
            ("tr", "Sadece bir uygulama değil, aynı zamanda bir rehber.", "contrast"),
        ):
            with self.subTest(text=text):
                self.assertEqual(scan(text, lang), [(text, {label: "ban"})])

    def test_turkish_announcements_and_verdicts_warn_alone(self):
        for text, label in (
            ("Karanlık modu duyurmaktan heyecan duyuyoruz.", "stock phrase: duyurmaktan heyecan duyuyoruz"),
            ("Paylaşılan listeleri sizlerle buluşturmaktan mutluluk duyuyoruz.",
             "stock phrase: sizlerle buluşturmaktan mutluluk duyuyoruz"),
            ("Yeni bir güncellemeyle karşınızdayız.", "stock phrase: güncellemeyle karşınızdayız"),
            ("Memnuniyetiniz bizim önceliğimizdir.", "stock phrase: memnuniyetiniz bizim önceliğimizdir"),
            ("Önerileriniz bizim için çok değerli.", "stock phrase: önerileriniz bizim için çok değerli"),
            ("Asıl fark işte burada.", "tidy closer"),
        ):
            with self.subTest(text=text):
                self.assertEqual(scan(text, "tr"), [(text, {label: "ban"})])

    def test_turkish_apologies_objections_and_sources_need_another_mark(self):
        other = "Kurulum basittir ve ücretsizdir."
        for text, label in (
            ("Yaşanan aksaklıktan dolayı özür dileriz.", "stock phrase: özür dileriz"),
            ("Dosya yüklenemedi. Özür dileriz. Yeniden deneyin.", "stock phrase: özür dileriz"),
            ("Belgeler önemli değil demiyoruz.", "unasked objection"),
            ("Sunucuyu yeniden başlatmak cazip gelebilir.", "unasked objection"),
            ("Uzmanlar bunun zaman kazandırdığını söylüyor.", "unnamed source"),
            ("Araştırmalar sürenin kısaldığını gösteriyor.", "unnamed source"),
        ):
            with self.subTest(text=text):
                self.assertEqual(check.find(text, "tr"), [(label, "cap")])
                self.assertEqual(scan(text, "tr"), [])
                self.assertEqual(scan(text + "\n\n" + other, "tr"), [])
                paragraph = text + " " + other
                self.assertEqual(scan(paragraph, "tr"), [(paragraph, {label: "cap", "repeated copula": "cap"})])

    def test_plain_announcements_sources_and_comparisons_stay_unmarked(self):
        for lang, text in (
            ("tr", "Karanlık mod eklendi."),
            ("tr", "Türk Dil Kurumu uzmanları bu sözcüğün yaygınlaştığını söylüyor."),
            ("tr", "2024'te yapılan Okuma Alışkanlıkları Araştırması okuma süresinin uzadığını gösteriyor."),
            ("tr", "Araştırmalarımız bunun zaman kazandırdığını gösteriyor."),
            ("tr", "Yeniden başlatırsanız açık bağlantılar kesilir."),
            ("en", "Dark mode is available in Settings."),
            ("en", "The 2024 survey found that readers saved time."),
            ("en", "Restarting the server closes all open connections."),
        ):
            with self.subTest(text=text):
                self.assertEqual(check.find(text, lang), [])

    def test_negative_endings_need_another_mark_in_the_same_paragraph(self):
        for lang, text, label, other, other_label in (
            ("en", "Honest assistance, not artificial disguise.", "contrast", "Just tap Save.", "filler word"),
            ("tr", "Dürüst yardım, yapay gizleme değil.", "contrast", "Kurulum basittir ve ücretsizdir.", "repeated copula"),
            ("en", "The options come from the selected item, no guessing.", "short negative tail",
             "Just tap Save.", "filler word"),
        ):
            with self.subTest(text=text):
                self.assertEqual(check.find(text, lang), [(label, "cap")])
                self.assertEqual(scan(text, lang), [])
                self.assertEqual(scan(text + "\n\n" + other, lang), [])
                paragraph = text + " " + other
                self.assertEqual(scan(paragraph, lang), [(paragraph, {label: "cap", other_label: "cap"})])

    def test_plain_corrections_and_separate_absences_stay_quiet(self):
        for lang, text in (
            ("en", "Use the app password, not your account password."),
            ("en", "Free, no account needed."),
            ("en", "Just press Save, no matter what."),
            ("tr", "Uygulama parolası, hesap parolası değil."),
            ("tr", "Yükleme yavaş, ama durmuş değil."),
            ("tr", "Ücretsiz, üyelik şartı yok."),
            ("en", "No ads.\n\nNo tracking."),
            ("tr", "Reklam yok.\n\nAbonelik yok."),
        ):
            with self.subTest(text=text):
                self.assertEqual(scan(text, lang), [])

    def test_long_lines_stay_linear_for_en_and_tr(self):
        for lang, sample in (("en", "word " * 15000), ("tr", "kelime " * 15000)):
            with self.subTest(lang=lang):
                started = time.monotonic()
                self.assertEqual(check.find(sample, lang), [])
                self.assertLess(time.monotonic() - started, 2.0)


if __name__ == "__main__":
    unittest.main()
