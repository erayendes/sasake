"""Sentence patterns and stock phrases in Turkish."""

LANG = "tr"
KINDS = None
DEFAULT = True
DESCRIPTION = "Flag common Turkish sentence patterns and stock phrases."

_START = r"(?:^|(?<=[.!?:]\s))"
_END = r"(?=[.!?…]|\s*$)"
_BUZZ = r"(?:hızlı|güçlü|kolay|güvenli|sezgisel|yenilikçi|akıllı|esnek|modern|şık|pratik)"

# (regex, label, kind): kind "ban" warns even once, "cap" only when a second mark is in the same paragraph.
SHAPES = [
    # "X değil, Y", unless Y is an instruction ("Şifre doğru değil, tekrar deneyin."): a polite imperative at the
    # end of the clause and no "bir" before it.
    (r"\bdeğil(dir)?,\s*(?=[^.?!…\n]*\bbir\b|(?![^.?!…\n]*?\b(?!için\b)\w+[ıiuü]n\s*(?:[.?!…\n]|$)))\w|\b(sadece|yalnızca)\b[^.?!]*\bdeğil\b", "contrast", "ban"),
    (r"(\b(yok|olmadan)\b[^.?!]*){2}|(\w+s[ıiuü]z\b[^.?!]*){2}", "negation list", "ban"),
    (r"\b(?:sadece|yalnızca)\b[^.!?,;]{1,80}\b\w+(?:makla|mekle)\s+kalma(?:z|yıp|dı|mış|maktadır)\b",
     "paired benefits", "ban"),
    (_START + r"(?:en\s+güzel\s+yanı|en\s+iyisi|işin\s+sırrı|mesele)(?:\s+şu(?:rada)?)?\s*:", "colon reveal", "ban"),
    (_START + r"ister\s+\w+(?:\s+\w+)?\s+olun,?\s+ister\s+\w+[^.?!;]{0,50}\btam\s+size\s+göre\b",
     "all audiences opener", "ban"),
    (_START + r"([^\W\d_]{2,})\b[^.!?]*[.!?]\s+\1\b[^.!?]*[.!?]\s+\1\b", "same opening word", "cap"),
    (r"\b" + _BUZZ + r",\s+" + _BUZZ + r"\s+ve\s+" + _BUZZ + r"\b", "stacked qualifiers", "cap"),
    (_START + r"(?:elbette[!,]\s+işte\s+(?:metninizin|düzenlediğim|yeniden\s+yazdığım)"
              r"|harika\s+bir\s+(?:konu|soru)!\s+gelin\s+(?:birlikte|bu\s+konuyu)"
              r"|umarım\s+bu\s+(?:düzenleme|yanıt|açıklama)\s+işinize\s+yarar)\b", "chatbot leftover", "ban"),

    # Look for the connective and its predicate together. Ordinary 'ki' and 'bu da' are fine.
    (r"\b(?:göstermektedir|ortaya\s+koymaktadır|kanıtlamaktadır|belirtmektedir|söylenebilir)\s+ki\b",
     "reporting verb with ki", "cap"),
    (r"\b(?:uzmanlar\s+(?:belirtiyor|diyor)\s+ki|yapılan\s+araştırma(?:lara\s+göre|lar\s+göster(?:iyor|mektedir)\s+ki)"
     r"|pek\s+çok\s+gözlemciye\s+göre)\b", "unnamed source", "cap"),
    (_START + r"bu\s+da\s+[^.!?;]{1,100}\banlamına\s+gel(?:ir|iyor|mektedir)\b", "restated consequence", "cap"),
    (r"\bbir\s+(\w+)\s+\w+[dt][ıiuü]k,\s+bu\s+\1\b", "repeated noun after comma", "cap"),
    (r",\s+[^.!?,;]{1,80}\b(?:sağlayarak|sunarak|artırarak)\s+[^.!?,;]{1,60}\b(?:artırır|kolaylaştırır|sağlar)\b",
     "trailing benefits", "cap"),
    (r"\b(?:önemini\s+bir\s+kez\s+daha\s+vurgulamaktadır|zemin\s+hazırlamaktadır"
     r"|gözler\s+önüne\s+sermektedir)\b", "editorial tail", "cap"),
    (r"\b\w+(?:abilme|ebilme)\s+(?:ihtimali|olasılığı)\s+(?:var|bulunmaktadır)\b", "double hedge", "cap"),

    # Short UI strings can fall below the document density threshold. Count each ending once.
    (r"\b(?:(?!bulunmaktadır\b)\w+(?:maktadır|mektedir)|ev\s+sahipliği\s+yapmakta|yer\s+almakta)" + _END,
     "formal present ending", "cap"),
    (r"\b(?:bulunmaktadır|katkıda\s+bulunmakta)\b", "formal bulunmak", "cap"),
    (r"\bmevcut(?:\s+olan|tur)\b", "padded mevcut", "cap"),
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
     r"|\bolarak\s+hizmet\s+ver(?:ir|iyor|mektedir)\b", "roundabout description", "cap"),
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
    (r"\w,\s+(?:ve|veya|yahut|ama|fakat|lakin|ya\s+da)(?=\s+\w)|\b(?:ve|veya|yahut),\s+\w",
     "comma by conjunction", "cap"),
    (r"(?<!\w)%\d+\.\d{1,2}\b(?!\.\d)", "decimal point in percent", "cap"),

    # TDK spelling (yazım kılavuzu). A regex cannot parse grammar, so each rule matches only a surface form
    # that is wrong in every reading. 'bende', 'oda', 'evde ki', bare past tense + 'mi' stay out (see TDK_GAPS).
    # Conjunction de/da glued to a word whose locative is meaningless ('hiç' would take -te anyway).
    (r"\b(?:ya|hem|yine|gene|daha|hiç)d[ae]\b", "de/da written attached", "ban"),
    # A suffix after an apostrophe joins it: Ankara' da -> Ankara'da. A quoted word ('Ayarlar' da) is left alone.
    (r"(?<![\w'‘’])\w+['’]\s+(?:[dt][ae](?:ki|n)?|y[ae]|n[ıiuü]n)\b", "suffix written apart", "ban"),
    # Neither the locative nor the conjunction is ever a word 'te/ta': kitap ta -> kitapta or kitap da.
    # 'ta' as an intensifier (ta ki, ta kendisi, ta baştan, ta oraya) is left alone.
    (r"\b\w*[çfhkpsşt]\s+t[ae]\b(?!\s+(?:ki|kendi|baş|en|ora|bura|şura|uzak)|['’])", "te/ta written apart", "ban"),
    # Conjunction ki after a verb or a fixed opener. Suffix -ki (evdeki, yarınki, benimki, şimdiki) and the
    # one-word conjunctions (belki, sanki, halbuki, mademki, oysaki) never end in these forms.
    (r"\b(?!(?:şimdiki|mantıki)\b)(?:\w+yor(?:um|sun|uz|sunuz|lar)?|\w+[dt][ıiuü](?:k|n[ıiuü]z|lar|ler)?"
     r"|\w+m[ıiuü]ş(?:[ıiuü]m|s[ıiuü]n|[ıiuü]z|lar|ler)?|\w+[ae]c[ae]k(?:[ıi]m|s[ıi]n|[ıi]z|lar|ler)?"
     r"|umarım|sanırım|demek|öyle|şöyle)ki\b", "ki written attached", "ban"),
    # Question particle after a tense or a word that never ends in -mI as a noun form (durumu, kimi, mimari pass).
    (r"\b(?:\w+(?:yor|[ae]c[ae]k|m[ıiuü]ş|[ae]bilir)|doğru|var|yok|tamam|hazır|emin|değil|öyle|böyle|olur|nasıl"
     r"|mümkün)m[ıiuü](?:y[ıiuü][mz]|s[ıiuü]n(?:[ıiuü]z)?|d[ıiuü]r|lar|ler)?\b", "question particle attached", "ban"),
]

# (regex, plain alternative or "", kind): padded openers and emphasis phrases.
PHRASES = [
    (r"\b(?:şunu\s+)?(?:belirtmek|vurgulamak|hatırlatmak)\s+(?:gerekir|önemlidir)\s+ki\b", "", "ban"),
    (r"\b(?:unutulmamalıdır|unutmayın|belirtmekte\s+fayda\s+var)\s+ki\b", "", "cap"),
    (r"\bsöz\s+konusu\s+olduğunda\b", "", "cap"),
    (r"\bgünümüz(?:ün)?\s+(?:(?:hızla\s+değişen|hızlı|dijital|modern|yoğun)\s+)?(?:dünyasında|temposunda)\b", "", "ban"),
    (r"\bdijitalleşen\s+çağımızda\b", "", "ban"),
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
    (r"\b(?:en\s+büyük\s+(?:göstergesidir|kanıtıdır)|bir\s+nişanesidir)\b", "", "cap"),
    (r"\b(?:derinlemesine\s+(?:incele|analiz\s+et|ele\s+al|inmek|inelim)|mercek\s+altına\s+al)\w*\b", "", "cap"),
    (r"\bgeniş\s+bir\s+(?:\w+\s+){0,2}yelpaze\w*\b", "", "cap"),
    (r"\bzengin\s+bir\s+(?:mozaik|doku|harman)\b", "", "cap"),
    (r"\b(?:kusursuz|pürüzsüz)\s+bir\s+şekilde\b", "sorunsuz", "cap"),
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
]

# Keep the examples with the skill so --test-rule works outside the repository.
EXAMPLES = {
    "contrast": {
        "hit": [
            "Sadece bir uygulama değil, aynı zamanda bir rehber."
        ],
        "miss": [
            "Ayarlardan bildirimleri açabilirsiniz.",
            "Şifre doğru değil, tekrar deneyin."
        ]
    },
    "negation list": {
        "hit": [
            "Reklam yok, takip yok, kurulum yok."
        ],
        "miss": [
            "Uygulamada reklam yok."
        ]
    },
    "paired benefits": {
        "hit": [
            "Sadece dosyaları sıkıştırmakla kalmaz, kopyaları da ayıklar.",
            "Yalnızca giderleri listelemekle kalmayıp toplamı da hesaplar."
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
            "Umarım bu düzenleme işinize yarar.",
            "Harika bir soru! Gelin birlikte bakalım."
        ],
        "miss": [
            "İşte metninizin son satırı.",
            "Bu düzenleme yalnızca ilk sayfayı etkiler."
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
            "Yapılan araştırmalara göre gece okuma oranı arttı.",
            "Pek çok gözlemciye göre bu bir ilk."
        ],
        "miss": [
            "Ankete katılan 40 uzmana göre süre yeterli.",
            "Uzmanlar bulgularını raporda belirtiyor."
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
    "formal bulunmak": {
        "hit": [
            "Sepette üç ürün bulunmaktadır.",
            "Okul, fona katkıda bulunmakta."
        ],
        "miss": [
            "Sepette üç ürün var.",
            "Dosya bulunamadı.",
            "Kampanyaya katkıda bulunun."
        ]
    },
    "padded mevcut": {
        "hit": [
            "Mevcut olan filtreleri kaldırın.",
            "İki boş yer mevcuttur."
        ],
        "miss": [
            "Mevcut şifrenizi girin.",
            "Bilet mevcut mu?",
            "Mevcut olanakları sıralayın."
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
            "Paket özel bir öneme sahiptir."
        ],
        "miss": [
            "Hesap sahibi siz misiniz?",
            "Bu dosyaya yalnızca sahibi erişebilir.",
            "Saatte pusula var."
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
    "de/da written attached": {
        "hit": [
            "Fotoğraf yada video ekleyin.",
            "Hemde ücretsiz.",
            "Yinede kaydedebilirsiniz.",
            "Dosya dahada küçüldü.",
            "Bu hiçde zor değil."
        ],
        "miss": [
            "Fotoğraf ya da video ekleyin.",
            "Hem iPhone'da hem iPad'de çalışır.",
            "Yine de kaydedebilirsiniz.",
            "Ankara'da hava açık.",
            "Evdeki yazıcıyı seçin.",
            "Sudaki yansımayı kırpın.",
            "Odada iki kişi var.",
            "Kapıda bekleyin.",
            "Hiçbir dosya seçilmedi."
        ]
    },
    "suffix written apart": {
        "hit": [
            "Toplantı Ankara' da yapılacak.",
            "Dosyayı Drive’ dan açın.",
            "Kodu Ali' ye gönderin."
        ],
        "miss": [
            "Toplantı Ankara'da yapılacak.",
            "Dosyayı Drive’dan açın.",
            "'Ayarlar' da aynı seçenek var.",
            "Ankara'daki ofisi seçin.",
            "Mimari çizimleri Ece'ye gönderin."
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
    "question particle attached": {
        "hit": [
            "Yarın gelecekmi?",
            "Bu doğrumu?",
            "Silmek istediğinize eminmisiniz?",
            "Ekte dosya varmı?",
            "Yükleme bitiyormu?",
            "Kaydedebilirmiyim?"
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
            "Adımı ve resmimi değiştirin."
        ]
    },
    "stock phrase": {
        "hit": [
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
            "Veriyi kaldıraç olarak kullanmak istiyoruz."
        ],
        "miss": [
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
            "Metinde `son derece` ifadesini arayın."
        ]
    }
}
