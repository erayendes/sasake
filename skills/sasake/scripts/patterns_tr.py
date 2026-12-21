"""Turkish sentence shapes and stock phrases for check.py --scan (references/sentences.md)."""

_START = r"(?:^|(?<=[.!?:]\s))"
_END = r"(?=[.!?…]|\s*$)"
_BUZZ = r"(?:hızlı|güçlü|kolay|güvenli|sezgisel|yenilikçi|akıllı|esnek|modern|şık|pratik)"

# (regex, label, kind): kind "ban" warns even once, "cap" only when a second mark is in the same paragraph.
SHAPES = [
    (r"\bdeğil(dir)?,\s*\w|\b(sadece|yalnızca)\b[^.?!]*\bdeğil\b", "contrast", "ban"),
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
