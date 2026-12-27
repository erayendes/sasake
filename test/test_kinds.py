"""Store fields, UI labels and document profiles for check.py --scan."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "sasake" / "scripts"))
import check  # noqa: E402


def scan(*paths, lang="en", kind=None, output="json"):
    with redirect_stdout(io.StringIO()) as stream:
        check.scan(list(map(str, paths)), lang, kind, output=output)
    result = stream.getvalue()
    return json.loads(result)["findings"] if output == "json" else result


class StoreTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.metadata = Path(tmp.name) / "fastlane" / "metadata"

    def write(self, name, text):
        path = self.metadata / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_each_locale_uses_its_own_fields_and_case_rules(self):
        self.write("tr-TR/name.txt", "İz Defteri")
        subtitle = self.write("tr-TR/subtitle.txt", "Ş" * 34 + "\n")
        keywords = self.write("tr-TR/keywords.txt", "iz,İNCİ,IŞIK,\n inci,ışık")
        clean = [self.write("en-US/name.txt", "Map"),
                 self.write("en-US/subtitle.txt", "Trip planner"),
                 self.write("en-US/keywords.txt", "iz,maps,planning"),
                 self.write("android/tr-TR/title.txt", "İz"),
                 self.write("android/tr-TR/short_description.txt", "ı" * 80 + "\n")]
        notes = self.write("android/tr-TR/changelogs/25.txt", "a" * 499 + "\nç\n")
        findings = scan(subtitle, keywords, *clean, notes)
        self.assertEqual([(f["path"], f["line"], f["severity"], f["label"]) for f in findings], [
            (str(subtitle), 1, "warning", "over limit: subtitle 34/30"),
            (str(keywords), 1, "notice", "keyword already in name or subtitle: iz"),
            (str(keywords), 2, "warning", "repeated keyword: inci"),
            (str(keywords), 2, "warning", "repeated keyword: ışık"),
            (str(notes), 2, "warning", "over limit: release_notes 501/500"),
        ])

    def test_keyword_bytes_include_commas_but_not_final_newline(self):
        value = "ş" * 48 + ",abc"
        path = self.write("tr-TR/keywords.txt", value + "\n")
        self.assertEqual(scan(path), [])
        path.write_text(value + "ğ\n", encoding="utf-8")
        self.assertEqual([f["label"] for f in scan(path, kind="store")], ["over limit: keywords 102/100"])
        self.assertEqual(scan(path, kind="docs"), [])

    def test_prices_are_scoped_to_titles_and_subtitles(self):
        titles = [self.write("en-US/name.txt", "Free maps"),
                  self.write("tr-TR/subtitle.txt", "Harita 99 TL"),
                  self.write("android/en-US/title.txt", "Maps $1.99")]
        description = self.write("en-US/description.txt", "Free for the first week.")
        self.assertEqual([f["label"] for f in scan(*titles, description)], ["price in name or subtitle"] * 3)
        description.write_text("Best app for trips", encoding="utf-8")
        self.assertEqual([f["label"] for f in scan(description)], ["store ranking claim"])
        self.assertEqual(scan(*titles, description, kind="docs"), [])

    def test_keyword_notice_and_repeat_use_existing_output_formats(self):
        self.write("en-US/subtitle.txt", "Trip Planner")
        path = self.write("en-US/keywords.txt", "planner,\n INK,ink")
        self.assertIn(f"{path}:1: keyword already in name or subtitle: planner", scan(path, output="text"))
        github = scan(path, lang="tr", output="github")
        path = str(path).replace(":", "%3A")  # the drive letter on Windows
        self.assertIn(f"::notice file={path},line=1,title=sasake keyword already in name or subtitle%3A planner", github)
        self.assertIn(f"::warning file={path},line=2,title=sasake repeated keyword%3A ink", github)

    def test_remaining_field_boundaries(self):
        for field, limit in [("tr-TR/name", 30), ("tr-TR/promotional_text", 170), ("tr-TR/description", 4000),
                             ("tr-TR/release_notes", 4000), ("android/tr-TR/title", 30),
                             ("android/tr-TR/short_description", 80), ("android/tr-TR/full_description", 4000)]:
            with self.subTest(field=field):
                path = self.write(field + ".txt", "ü" * limit + "\n")
                self.assertEqual(scan(path), [])
                path.write_text("ü" * (limit + 1), encoding="utf-8")
                self.assertEqual([f["label"] for f in scan(path)], [f"over limit: {path.stem} {limit + 1}/{limit}"])


class KindTests(unittest.TestCase):
    def test_version_history_only_in_docs_and_readme(self):
        for lang, text in (
            ("en", "This function was added to replace the previous approach of looping over all items."),
            ("en", "This option was introduced to replace the old implementation."),
            ("tr", "Bu işlev, eski yöntemin yerini almak için eklendi."),
            ("tr", "Toplu okuma, önceki sürümlerdeki satır satır okuma yönteminin yerini aldı."),
            ("tr", "Önceki sürümde kullanılan döngünün yerine bu fonksiyon eklendi."),
            ("tr", "Eski yaklaşımın yerine yeni bir önbellek getirildi."),
            ("tr", "Bu seçenek, eski yöntemin yerine kullanılmak üzere eklenmiştir."),
            ("tr", "BU İŞLEV ESKİ YÖNTEMİN YERİNİ ALMASI İÇİN EKLENDİ."),
        ):
            for kind in ("docs", "readme"):
                with self.subTest(text=text, kind=kind):
                    self.assertIn(("version history", "ban"), check.find(text, lang, kind=kind))
            for kind in ("ui", "store", "changelog", "commit", None):
                with self.subTest(text=text, kind=kind):
                    self.assertNotIn("version history", dict(check.find(text, lang, kind=kind)))

    def test_current_behavior_and_migration_steps_stay_quiet(self):
        for lang, text in (
            ("en", "This function reads all items in one pass."),
            ("en", "This function replaces the previous value with the new one."),
            ("en", "To migrate, replace the old method with readAll()."),
            ("en", "Migration guide: This option was added to replace the old method."),
            ("en", "This option was added to replace the previous file on disk."),
            ("tr", "Bu işlev tüm kayıtları tek seferde okur."),
            ("tr", "Önceki sürümde kaydettiğiniz dosyaları da açabilirsiniz."),
            ("tr", "Yeni sürüme geçerken eski yöntemin yerine oku() çağrısını kullanın."),
            ("tr", "Geçiş kılavuzu: Bu işlev, eski yöntemin yerini almak için eklendi."),
            ("tr", "Eski yöntemin yerine yenisini seçin. Listeye bir satır eklendi."),
            ("tr", "Bu seçenek, eski dosyanın üzerine yazmak için eklendi."),
        ):
            with self.subTest(text=text):
                self.assertEqual(list(check.scan_groups(check._paragraphs(text), lang, "docs", check.SHAPES)), [])
                self.assertNotIn("version history", dict(check.find(text, lang, kind="docs")))

    def test_link_labels_in_markdown_and_strings(self):
        for lang, labels in [
            ("en", ["Click here", "here", "Read more", "Learn more"]),
            ("tr", ["Buraya tıklayın", "TIKLAYIN", "Devamını okuyun", "Daha fazla bilgi"]),
        ]:
            for label in labels:
                for kind in ("ui", "docs", "readme"):
                    with self.subTest(label=label, kind=kind):
                        for text in (label, f"See [{label}](guide.md)."):
                            self.assertIn(("meaningless link text", "ban"), check.find(text, lang, kind=kind))
                for kind in ("store", "changelog", "commit", None):
                    self.assertNotIn(("meaningless link text", "ban"), check.find(label, lang, kind=kind))

    def test_exact_errors_and_meaningful_labels(self):
        for lang, errors, clean in [
            ("en", ["Error", "An error occurred."],
             ["Error: disk full.", "Click here to print.", "[Learn more about billing](url)", "`[here](url)`"]),
            ("tr", ["Hata!", "Bir hata oluştu."],
             ["Bir hata oluştu. Disk dolu.", "Rapor için buraya tıklayın.", "[Raporun devamını okuyun](url)"]),
        ]:
            with self.subTest(lang=lang), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "Localizable.xcstrings"
                path.write_text(json.dumps(errors + clean, indent=2, ensure_ascii=False), encoding="utf-8")
                findings = scan(path, lang=lang)
                self.assertEqual([(f["line"], f["label"], f["severity"]) for f in findings],
                                 [(2, "error without cause", "warning"), (3, "error without cause", "warning")])
                self.assertEqual(scan(path, lang=lang, kind="docs"), [])

    def test_all_caps_is_a_ui_cap(self):
        cap = ("all caps", "cap")
        self.assertIn(cap, check.find("TÜM DOSYALARI ŞİMDİ AÇ", "tr", kind="ui"))
        self.assertNotIn(cap, check.find("OPEN THE FILE", "en", kind="ui"))
        self.assertNotIn(cap, check.find("OPEN THE FILE now", "en", kind="ui"))
        self.assertNotIn(cap, check.find("OPEN THE FILE NOW", "en", kind="docs"))
        groups = dict(check.scan_groups([check.Paragraph("JUST OPEN THE FILE", 1)], "en", "ui", check.SHAPES))
        self.assertEqual(groups["JUST OPEN THE FILE"]["all caps"], "cap")

    def test_readme_matches_the_original_generic_scan(self):
        path = ROOT / "README.md"
        with patch.object(check, "file_kind", return_value=None):
            baseline = scan(path)
        self.assertEqual(scan(path), baseline)
        self.assertEqual(check.KIND_PROFILES["readme"],
                         dict(max_words=20, rhythm=True, density=True, long_sentence=True))

    def test_profile_controls_threshold_and_document_checks(self):
        self.assertEqual(check.file_kind(".git/COMMIT_EDITMSG"), "commit")
        paragraph = check.Paragraph("Maps, notes, pens, paper and ink.", 1)
        with patch.dict(check.KIND_PROFILES["commit"], max_words=3, rhythm=False, density=False):
            groups = list(check.scan_groups([paragraph], "en", "commit", check.SHAPES))
            self.assertEqual(groups, [(paragraph, {check.LONG_SENTENCE: "ban"})])
            # Over the limit but under one and a half times it: a weak sign, so alone it is not shown.
            short = check.Paragraph("Maps, notes, pens, paper.", 1)
            self.assertEqual(check.find("Maps, notes, pens, paper.", "en", check.SHAPES, "commit"), [(check.LONG_SENTENCE, "cap")])
            self.assertEqual(list(check.scan_groups([short], "en", "commit", check.SHAPES)), [])
            self.assertEqual(check.doc_marks(["İşlem sürmektedir."] * 6, "tr", "commit"), [])


if __name__ == "__main__":
    unittest.main()
