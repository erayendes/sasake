import re

from .tr import _tr_lower

LANG = "any"
KINDS = ("docs", "readme")
DEFAULT = True
DESCRIPTION = "Flag docs that explain what a feature replaced instead of what it does."

_EN = re.compile(
    r"\b(?:was|were|has\s+been|have\s+been)\s+(?:added|introduced|created)\s+to\s+replace\s+"
    r"(?:the|an?|our)\s+(?:previous|old|earlier|legacy)\s+(?:approach|implementation|method|way)\b", re.I,
)
# Turkish often names the old method first. Require a past-tense change in the same sentence.
_TR = re.compile(
    r"\b(?:eski|önceki)\s+(?:yöntemin|yaklaşımın|işlevin|fonksiyonun|sürüm(?:ler)?de(?:ki)?\b[^.!?;\n]{0,60})"
    r"\s+(?:yerini\s+al(?:dı|mıştır)|(?:yerine|yerini\s+al(?:mak|ması))\b[^.!?;\n]{0,50}\b(?:eklen|getiril)(?:di|miştir))\b"
)


def _version_history(text: str) -> bool:
    if re.search(r"\b(?:migration\s+guide|geçiş\s+(?:kılavuzu|rehberi))\b", text, re.I):
        return False
    return bool(_EN.search(text) or _TR.search(_tr_lower(text)))


SHAPES = [
    (_version_history, "version history", "ban"),
]
PHRASES = []
EXAMPLES = {
    "version history": {
        "hit": [
            "This function was added to replace the previous approach of looping over all items.",
            "This option was introduced to replace the old implementation.",
            "Bu işlev, eski yöntemin yerini almak için eklendi.",
            "Toplu okuma, önceki sürümlerdeki satır satır okuma yönteminin yerini aldı.",
            "Önceki sürümde kullanılan döngünün yerine bu fonksiyon eklendi.",
            "Eski yaklaşımın yerine yeni bir önbellek getirildi.",
            "Bu seçenek, eski yöntemin yerine kullanılmak üzere eklenmiştir.",
            "BU İŞLEV ESKİ YÖNTEMİN YERİNİ ALMASI İÇİN EKLENDİ.",
        ],
        "miss": [
            "This function reads all items in one pass.",
            "This function replaces the previous value with the new one.",
            "To migrate, replace the old method with readAll().",
            "Migration guide: This option was added to replace the old method.",
            "This option was added to replace the previous file on disk.",
            "Bu işlev tüm kayıtları tek seferde okur.",
            "Önceki sürümde kaydettiğiniz dosyaları da açabilirsiniz.",
            "Yeni sürüme geçerken eski yöntemin yerine oku() çağrısını kullanın.",
            "Geçiş kılavuzu: Bu işlev, eski yöntemin yerini almak için eklendi.",
            "Eski yöntemin yerine yenisini seçin. Listeye bir satır eklendi.",
            "Bu seçenek, eski dosyanın üzerine yazmak için eklendi.",
        ],
    },
}
