# Turkish examples: machine-written or translated vs. native

Example bank for Turkish end-user text: each row pairs a sentence that reads as AI-written or translated with what a native speaker would write in an app. The shapes behind them are in [sentences.md](sentences.md); this file only shows them in Turkish.
These are examples, not a ban list: the left side can be right in another context (section 9). The real check is the cold read: a fresh reader who never saw the source reads the text once and marks every line that sounds translated.

`[...]` marks a fact the writer must supply. Never fill it with a guess.

## 1. Words AI overuses

`×N`: how many times more often GPT-4.1-mini used the lemma than human Turkish news text (ai-34-languages). News genre, so topic words are left out; the style words carry over to app text.

| Yapay | Doğal | Neden |
|---|---|---|
| Ayrıca, notlarınızı PDF olarak da kaydedebilirsiniz. | Notlarınızı PDF olarak da kaydedebilirsiniz. | ayrıca ×27.1; "da" already links the fact. |
| Bu özellik özellikle sık seyahat edenler için idealdir. | Sık seyahat ediyorsanız işinize yarar. | özellikle ×16.2; "ideal" adds nothing. |
| Uzmanlar tarafından hazırlanan programlar | Programları [kim] hazırladı. | uzman ×13.6; name them or drop the claim. |
| Yenilikçi özelliklerle dolu | [Özellik] ile [ne] yapabilirsiniz. | yenilikçi ×12.7; name the feature. |
| Verimliliğinizi artırın. | [Hangi iş] artık [ne kadar] daha kısa sürüyor. | artır- ×11.8, verimlilik ×8.7; say what gets faster. |
| Titizlikle hazırlanmış içerikler | İçerikleri [kim] tek tek kontrol ediyor. | titizlik ×11.7; show the care instead of claiming it. |
| Uygulama önemli ölçüde hızlandı. | Uygulama artık [kaç] saniyede açılıyor. | hızlan- ×11.0; a number beats an adverb. |
| Hesap güvenliğiniz güçlendirildi. | Giriş yaparken artık [yeni adım] gerekiyor. | güçlen- ×10.2; say what changed. |
| Günlük zorlukların üstesinden gelin. | [Hangi işi] tek ekrandan halledin. | zorluk ×9.3; vague promise. |
| Modern ve şık bir arayüz | Ana ekranı yeniledik. [Ne] artık [nerede]. | moder(n) ×9.2. |
| İlerlemenizi gözlemleyin. | İlerlemenizi takip edin. | gözlemle- ×9.0; a lab word in an app. |
| Detaylı raporlar sunar. | Her ay [neyi] gün gün gösterir. | detaylı ×8.8; sunmak as a filler verb. |
| Sürdürülebilir bir alışkanlık edinin. | Her gün [kaç] dakika ayırarak başlayın. | sürdürülebilir ×8.4; policy word. |
| Yeni arama sayesinde notlarınıza daha hızlı ulaşabilirsiniz. | Yeni arama özelliğiyle notlarınızı daha çabuk bulabilirsiniz. | sayesinde ×8.3; -la/-le does the job. |
| Yüksek kaliteli ses | [Kaç] kbps ses | kalite ×8.0; give the spec. |
| Kararlılık iyileştirmeleri | [Hangi ekranda] uygulamanın kapanmasına neden olan hatayı düzelttik. | kararlılık ×5.7, istikrar ×7.5; changelog stock phrase. |
| Güçlü altyapımız sayesinde verileriniz güvende. | Verileriniz [nerede], [nasıl] saklanır. | altyapı ×7.4; "güvende" is unprovable. |
| Bu güncelleme kullanıcı memnuniyetini artırmayı hedefliyor. | Bu sürümde [ne değişti]. | hedefle- ×7.1; say the change, not the aim. |
| Kritik bildirimleri kaçırmayın. | Önemli bildirimleri kaçırmayın. | kritik ×7.1; keep it for security and medical text. |
| Bu güncelleme gizliliğe verdiğimiz önemi vurguluyor. | Bu sürümde [hangi veri] artık yalnızca cihazınızda tutuluyor. | vurgula- ×7.0, önem ×3.4. |
| Tasarruf stratejinizi oluşturun. | Aylık bütçenizi belirleyin. | strateji ×7.0; consultant word. |
| Performans iyileştirmeleri yapıldı. | [Hangi ekran] daha hızlı açılıyor. | performans ×6.5. |
| Kullanıcı deneyimini iyileştirdik. | [Hangi ekranı] sadeleştirdik. | deneyim ×5.8; name the screen. |
| İçerikler düzenli olarak güncellenir. | Her [hafta] yeni [ne] eklenir. | düzenli ×5.6; give the interval. |
| Karanlık mod desteklenmektedir. | Karanlık modu da kullanabilirsiniz. | desteklen- ×5.3, plus -mektedir. |
| Çeşitli iyileştirmeler yapıldı. | [Ne] düzeltildi, [ne] hızlandı. | çeşitli ×5.2; list them. |
| Geniş bir içerik yelpazesi | [Kaç] tarif, [kaç] kategori | geniş ×4.0; "yelpaze" translates "range". |
| Zamanınızı etkin bir şekilde yönetin. | Gününüzü planlayın. | etkin ×4.1; "bir şekilde" pads the adverb. |
| Dijital dünyada anılarınızı güvenle saklayın. | Fotoğraflarınız [nerede] yedeklenir. | dijital ×4.4; everything in an app is digital. |
| Platformumuza hoş geldiniz. | Hoş geldiniz. | platform ×4.0; name the app or drop it. |
| Dosyalarınıza her yerden erişim sağlayın. | Dosyalarınızı her cihazdan açın. | erişim ×3.5, sağla- ×2.5. |
| Sadece birkaç dokunuşla | [Kaç] dokunuşla | sadece ×3.7; count them. |
| Gizliliğiniz bizim için büyük önem taşır. | [Hangi veri] cihazınızdan çıkmaz. | önem ×3.4; a claim with no fact. |
| Kayıt sürecini tamamlayın. | Kaydı tamamlayın. | süreç ×3.3. |
| Bu güncelleme kapsamında yeni özellikler eklendi. | Bu sürümde [özellik] geldi. | kapsam ×3.1. |
| Kullanıcı şifresini istediği zaman değiştirebilir. | Şifrenizi istediğiniz zaman değiştirebilirsiniz. | kullanıcı ×3.3; talk to the reader. |

## 2. Calques: English idioms word for word

| Yapay | Doğal | Neden |
|---|---|---|
| Gününüzde beş vakit namaza yer açın. | Gün boyunca hiçbir vakti kaçırmayın. | "make room for". Real case. |
| Şükre yer açın. | Şükretmeye vakit ayırın. | "make room for"; Turkish says "vakit ayırmak". Real case. |
| Kendinize bir an tanıyın. | Bir an durup nefes alın. | "give yourself a moment"; "tanımak" grants a right or a period, not a pause. Real case. |
| Gününüze doğal biçimde eşlik eder. | Gününüzün akışını bozmadan [ne yapar]. | "fits naturally into your day". Real case. |
| … düşünmeye vesile olsun. | … üzerine biraz düşünün. | "may it be an occasion to"; say the action. Real case. |
| Kesintisiz bir deneyim | [Ne yaparken] araya [ne] girmez. | "seamless experience". Real case. |
| Tüm tarifler parmaklarınızın ucunda. | Tüm tarifler telefonunuzda. | "at your fingertips". |
| Küçük adımlar büyük fark yaratır. | Küçük adımlar da işe yarar. | "make a difference". |
| Masraflarınızı mercek altına alın. | [Hangi dönemde] neye ne kadar harcadığınızı görün. | Name what the reader can check. |
| Tüm faturalarınız için tek durak noktası. | Tüm faturalarınız [nerede]. | Give the location. |
| Şehrin kalbinde yer alan oteller | [Semt] otelleri | Use the actual district when known. |
| Premium, bulut yedeklemesiyle birlikte gelir. | Premium'da bulut yedeklemesi de var. | "comes with". |
| Uyku, sağlığınızda önemli bir rol oynar. | Uyku sağlığınızı doğrudan etkiler. | "play a role". |
| Okuma deneyiminizi iyileştirdik. | Okuma ekranında [ne değişti]. | "experience" stands in for a screen. |
| Sağlıklı yaşam yolculuğunuza başlayın. | İlk hedefinizi belirleyin. | "journey"; give the first step. |
| Tüm özelliklerin kilidini açın. | Tüm özellikleri kullanın. | "unlock". |
| Notlarınızı bir üst seviyeye taşıyın. | Notlarınıza [yeni özellik] ekleyin. | "take to the next level". |
| Potansiyelinizi ortaya çıkarın. | [Hangi beceriyi] her gün biraz geliştirin. | "unlock your potential". |
| Başlamaya hazır mısınız? | Hemen başlayın. | "Ready to get started?" |
| Zamandan tasarruf edin. | Zaman kazanın. | "save time". |
| İhtiyaçlarınıza göre özel olarak tasarlandı. | İhtiyacınıza göre ayarlayabilirsiniz. | "tailored to your needs". |
| Oyunun kurallarını değiştiren bir özellik | [Özellik] ile [ne] artık [nasıl]. | "game-changer". |
| Takviminizle kusursuz bir şekilde entegre olur. | Etkinlikler takviminizde de görünür. | "integrates seamlessly". |
| Hayatınıza değer katar. | [Ne yaptığı]. | "adds value"; the claim has no content. |
| Sevdiklerinizle bağlantıda kalın. | Sevdiklerinizden haber alın. | "stay connected". |
| Kontrolü elinize alın. | [Neyi] kendiniz ayarlayın. | "take control". |
| Önemli olana odaklanın. | [Neyi] uygulama hatırlasın. | "focus on what matters". |
| Günün sonunda önemli olan sonuçtur. | Sonuçta önemli olan [ne]. | "at the end of the day" means "in the end". |
| Bu özellik tam bir hayat kurtarıcı. | Bu özellik çok işe yarar. | "lifesaver"; fine in chat, odd in store text. |
| Kutudan çıktığı gibi çalışır. | Kurduğunuz anda çalışır. | "out of the box". |
| Geri bildiriminizi bırakın. | Görüşünüzü yazın. | "leave feedback". |
| Bir yorum bırakın. | Yorum yazın. | "leave a comment". |
| Bir şans verin. | Deneyin. | "give it a try". |
| Herkese mutlu pazartesiler! | İyi haftalar! | "Happy Monday". |
| Yedekleme konusunda sizi kapsadık. | Notlarınız her [ne zaman] yedeklenir. | "we've got you covered". |

## 3. Wrong verb-noun fit

| Yapay | Doğal | Neden |
|---|---|---|
| Fotoğraf alın. | Fotoğraf çekin. | "take a photo". |
| Bir mola alın. | Mola verin. | "take a break". |
| Ayrıntılara dikkat ödeyin. | Ayrıntılara dikkat edin. | "pay attention". |
| Her gün yeni alışkanlıklar inşa edin. | Her gün yeni bir alışkanlık edinin. | "build habits"; inşa is for buildings. |
| Müşterilerinizle güven inşa edin. | Müşterilerinizin güvenini kazanın. | "build trust". |
| Bilinçli kararlar alın. | Neye ne harcadığınızı görüp karar verin. | A person "karar verir"; boards and institutions "karar alır". |
| Bu anlam yapıyor. | Bu mantıklı. | "makes sense". |
| Şarkıyı oynat | Çal | Music "çalar"; "oynat" is for video. |
| Ödeme işlemi gerçekleştirilemedi. | Ödeme yapılamadı. | Light verb plus "işlem". |
| Silme işlemini gerçekleştirebilirsiniz. | Silebilirsiniz. | Light verb; the real verb exists. |
| Hatırlatıcı oluşturma işlemi tamamlandı. | Hatırlatıcı kuruldu. | Two nouns and a helper for one action. |
| Kimlik doğrulaması gerçekleştirin. | Kimliğinizi doğrulayın. | Same. |
| Bildirimleri aktif hale getirin. | Bildirimleri açın. | "hale getirmek" for a switch. |
| Sorunu çözüme kavuşturduk. | Sorunu çözdük. | Report language. |
| Uygulama karanlık mod sunar. | Uygulamada karanlık mod var. | "sunmak" as the verb for every feature. |
| Bu özellik size kolaylık sağlar. | Bu özellik işinizi kolaylaştırır. | "sağlamak" plus a noun hides the verb. |
| Uygulama zaman tasarrufu sağlar. | Uygulama size zaman kazandırır. | Same. |
| Uygulama Türkçe dil desteği sağlamaktadır. | Uygulamayı Türkçe de kullanabilirsiniz. | Same, plus -mAktAdIr. |
| Her gün ilerleme kaydedin. | Her gün biraz ilerleyin. | "make progress". |
| Aynı kişi için tekrar kayıt oluşturulmaz. | Aynı kişi ikinci kez eklenmez. | Database verb in user text. |
| Bağlantıyı WhatsApp'ta gönderin. | Bağlantıyı WhatsApp'tan gönderin. | Case copied from "on WhatsApp"; sending takes -dan. |
| Bize e-posta üzerinden ulaşın. | Bize e-postayla ulaşın. | "via"; -la/-le is the Turkish form. |
| Ödemeyi uygulama üzerinden yapın. | Ödemeyi uygulamadan yapın. | Same. |
| Ekran üzerinde görünen kodu girin. | Ekranda gördüğünüz kodu girin. | "on the screen". |
| Filtre kurun. | Filtre seçin. | Filters are picked, not built. |
| Soru yöneltin. | Soru sorun. | Formal verb for a plain act. |

## 4. Sentence shapes

| Yapay | Doğal | Neden |
|---|---|---|
| Sadece bir uygulama değil, aynı zamanda … | [Ne yaptığı]. [İkinci işi] de yapar. | Contrast reveal. Real case. |
| Bu bir güncelleme değil, yepyeni bir başlangıç. | Bu sürümde [ne değişti]. | Contrast reveal; nobody called it "just an update". |
| Yalnızca hatırlatmakla kalmaz, aynı zamanda takip eder. | Hem hatırlatır hem takip eder. | "not only… but also"; Turkish has hem… hem. |
| Hesapsız, reklamsız, takipsiz. | Hesap açmadan kullanabilirsiniz. [Hangi veri] cihazınızda kalır. | -sız list; say what happens. |
| Stres yok, karmaşa yok, sadece huzur. | [Ne] tek ekranda. | Negation list ending in a slogan. |
| Sonuç mu? Daha düzenli bir gün. | [Ne] artık tek listede. | Question, then answer. |
| Neden mi? Çünkü verileriniz sizindir. | Verileriniz [nerede] kalır. | Same. |
| En güzel yanı: tamamen ücretsiz. | Uygulama ücretsiz. | Colon reveal. |
| İşin sırrı şu: düzenli tekrar. | Her gün [kaç] dakika tekrar edin. | Colon reveal. |
| Hızlı, kolay ve güvenli. | [Kaç] saniyede [ne yapılır]. | Reflexive three. |
| Daha hızlı. Daha akıllı. Daha güçlü. | [Ne] artık [ne kadar] daha hızlı. | Slogan chain with no fact. |
| Notlarınızı düzenler, zamandan tasarruf etmenizi sağlayarak verimliliğinizi artırır. | Notlarınızı [nasıl] düzenler. | Trailing -arak pile-on; end at the claim. |
| Hatırlatıcı kurun, böylece hem zaman kazanır hem de içiniz rahat eder. | Hatırlatıcı kurun. Vakti gelince uygulama haber verir. | "böylece" tail of benefits; a new fact gets its own sentence. |
| Uygulama, harcamalarınızı takip etmenize olanak tanır. | Harcamalarınızı takip edebilirsiniz. | Abstract subject + "olanak tanır". |
| Bu özellik sayesinde fotoğraflarınızı düzenleme imkânı sunulmaktadır. | Fotoğraflarınızı düzenleyebilirsiniz. | "imkân sunmak", passive and -mAktAdIr at once. |
| Verileriniz uçtan uca şifrelenmektedir. | Verileriniz uçtan uca şifrelenir. | -mAktAdIr belongs to official letters. |
| Premium üyeler sınırsız depolama alanına sahip olur. | Premium'da depolama sınırı yok. | "sahip olmak" for "have". |
| Bu cihaz Face ID özelliğine sahip değil. | Bu cihazda Face ID yok. | Same. |
| Eşitleme artık daha hızlı. Bu da notlarınızın anında güncelleneceği anlamına geliyor. | Eşitleme hızlandı. Bir cihazda yazdığınız not diğerinde hemen görünür. | "this means that". |
| Yeni bir özellik ekledik, bu özellik notlarınızı otomatik olarak etiketliyor. | Notlar artık otomatik etiketleniyor. | English tail clause; Turkish puts the clause before the noun or drops it. |
| Unutmayın ki verileriniz yalnızca sizin cihazınızda saklanır. | Verileriniz yalnızca cihazınızda saklanır. | "ki" frame and a pronoun the suffix already carries. |
| Günümüzün hızlı dünyasında düzenli kalmak zor olabilir. | [Ad], [ne yapar]. | Empty opener; start with the subject. |
| Bütçe yönetimi söz konusu olduğunda [Ad] yanınızda. | [Ad] bütçenizi [nasıl] takip eder. | "when it comes to". |
| İster öğrenci olun ister profesyonel, [Ad] tam size göre. | [Ad] [kimin] [hangi işine] yardımcı olur. | "whether you're X or Y"; ister… ister is Turkish, the opener is not. |
| Çünkü siz en iyisini hak ediyorsunuz. | (silin; metin bir önceki olguyla biter) | Tidy closer. |
| Hayatınızı kolaylaştırmak için buradayız. | Sorunuz olursa [nereden] yazın. | Tidy closer; give the contact. |
| Kodu bir kez girmeniz yeterli. Asıl fark işte burada. | Kodu bir kez girmeniz yeterli. | End on the change. |
| Kılavuz önemsiz demiyoruz. Kurulum için ilk sayfa yeterli. | Kurulum için kılavuzun ilk sayfası yeterli. | Say which part to read. |
| Sunucuyu yeniden başlatmak cazip gelebilir. Bu işlem açık bağlantıları keser. | Sunucuyu yeniden başlatırsanız açık bağlantılar kesilir. | Give the consequence. |
| Kullanıcı listeyi açar. Kullanıcı ürünü seçer. Kullanıcı sepete ekler. | Listeyi açın, ürünü seçip sepete ekleyin. | Repeated subject; help text talks to the reader. |
| Devam edebilmeniz için şifrenizi girmeniz gerekmektedir. | Devam etmek için şifrenizi girin. | Nominal chain plus -mektedir. |
| Verilerinizin düzenli olarak yedeklenmesinin sağlanması önerilir. | Verilerinizi düzenli yedekleyin. | Three nominals for one verb. |
| Kısa bir süre içinde bir bildirim alacaksınız. | Birazdan bildirim gelecek. | "bir" for every "a". |
| Biz, sizin verilerinizi asla satmayız. | Verilerinizi satmıyoruz. | Pronouns the suffixes already carry. |
| Kendi profilinizi kendi isteğinize göre düzenleyin. | Profilinizi istediğiniz gibi düzenleyin. | "your own". |
| Hesabınızda kayıtlı olan e-posta adresi | Hesabınızdaki e-posta adresi | Needless "olan". |
| Kim açtı, kim düzenledi görün. | Kimin açtığını, kimin düzenlediğini görün. | English clause skeleton; Turkish uses -DIğI. |
| Yedekleme hızlıdır ve otomatiktir. | Yedekleme otomatik yapılır ve kısa sürer. | "is… and is"; Turkish puts the suffix on the last one only. |
| Şunu belirtmek gerekir ki davet 24 saat geçerli. | Davet 24 saat geçerli. | Give the limit first. |
| Bu bağlamda mevcut olan kuralları değiştirebilirsiniz. | Kuralları değiştirebilirsiniz. | The reader already sees the rules. |
| Bakiye göz önünde bulundurulduğunda tutar oldukça yüksek. | Tutar [kaç] TL, bakiyeniz [kaç] TL. | Show both amounts and let the reader compare. |
| Sonuç olarak iki seçenek mevcuttur. | İki seçeneğiniz var. | Drop the summary cue and use “var”. |
| Teslimatın gecikebilme ihtimali bulunmaktadır. | Teslimat gecikebilir. | One suffix conveys uncertainty. |
| Kayıtlar göstermektedir ki son giriş dün yapıldı. | Hesabınıza en son dün giriş yapıldı. | Lead with the event. |
| Uzmanlar belirtiyor ki ara vermek son derece önemli. | [Kaynak] mola vermeyi öneriyor. | Cite the source if it makes that recommendation. |
| Araştırmalar bekleme süresinin kısaldığını gösteriyor. | [Araştırmanın adı] sonuçlarına göre bekleme süresi kısaldı. | Name the study. |
| Başvuru sayısındaki artış ilginin arttığını gözler önüne sermektedir. | [Dönem] içinde başvuru sayısı [kaçtan] [kaça] çıktı. | Report the count without guessing the reason. |
| Yazı boyutu okunabilirlik açısından büyük bir önem taşır. | Yazı boyutu metnin ne kadar kolay okunduğunu etkiler. | Name the effect. |
| Siparişiniz ekibimiz tarafından kontrol edildi. | Siparişinizi kontrol ettik. | The team can speak for itself. |
| Elbette! İşte düzenlediğim duyuru metni. | (silin) | Start with the announcement itself. |

## 5. UI strings

| Yapay | Doğal | Neden |
|---|---|---|
| Kaydetme işlemini gerçekleştir | Kaydet | Button: the verb alone. |
| Telefon doğrulama | Telefon numarasını doğrula | Button that starts an action takes a verb; a noun is a section name. |
| Emin misiniz? [Evet] [Hayır] | Not silinsin mi? [Sil] [Vazgeç] | Confirm: name the action in the question and on the button. |
| Daha fazla öğren | Ayrıntılar / Daha fazla bilgi | Button: "Learn more". |
| Hadi başlayalım! | Başla | Onboarding button. |
| Buraya tıklayın | [Neyi] açın | Link text names the target. |
| Gönder butonuna tıklayın. | Gönder'e dokunun. | Mobile: "dokunmak" for tap. |
| Bir hata meydana geldi. Lütfen daha sonra tekrar deneyiniz. | Bir sorun oluştu. Biraz sonra yeniden deneyin. | Error: report verb and form language. |
| Oops! Bir şeyler ters gitti. | [Ne] yapılamadı. Yeniden deneyin. | Error: "Oops, something went wrong"; say what failed. |
| Yükleme işlemi başarısız oldu. | Dosya yüklenemedi. Bağlantınızı kontrol edip yeniden deneyin. | Error: what failed, then what to do. |
| Yaşanan aksaklıktan dolayı özür dileriz. Dosya yüklenemedi. Yeniden deneyin. | Dosya yüklenemedi. Yeniden deneyin. | A short apology is fine if the action is clear. |
| Ağ bağlantısı hatası tespit edildi. | İnternet bağlantısı yok. | Error: the state, in the words users use. |
| Kullanıcı bulunamadı. | Bu e-postayla açılmış bir hesap yok. | Error: database view vs. the user's view. |
| Geçersiz kimlik bilgileri. | E-posta ya da şifre yanlış. | Error: "invalid credentials". |
| İstek zaman aşımına uğradı. | Sunucu yanıt vermedi. Yeniden deneyin. | Error: technical term. |
| Yetkisiz erişim. | Bu sayfayı görmek için giriş yapın. | Error: say the way out. |
| Dosya boyutu maksimum limiti aşıyor. | Dosya çok büyük. En fazla [kaç] MB yükleyebilirsiniz. | Error: give the limit. |
| Lütfen geçerli bir e-posta adresi giriniz. | E-posta adresi eksik ya da hatalı. | Error: say what is wrong. |
| Hata kodu 403: Erişim reddedildi. | Bu dosyayı açma izniniz yok. Dosyanın sahibinden izin isteyin. | Error: code instead of cause. |
| Burada henüz hiçbir şey yok gibi görünüyor! | Henüz not yok. | Empty state: "Looks like there's nothing here yet". |
| Hiç favoriniz bulunmamaktadır. | Henüz favori eklemediniz. | Empty state: -mAktAdIr. |
| Sonuç bulunamadı. Lütfen farklı anahtar kelimelerle tekrar deneyin. | Sonuç yok. Başka bir kelimeyle arayın. | Empty state: "anahtar kelime" is SEO talk. |
| Sorunuzu sade bir dille yazın. | Sorunuzu birine sorar gibi yazın. | Hint: "in plain language" is a style term. Real case. |
| Uygulama, size daha iyi bir deneyim sunabilmek için konumunuza erişmek istiyor. | [Ne yapmak] için konumunuz kullanılır. | Permission: give the reason. |
| Kamera erişimi gereklidir. | [Ne yapmak] için kamera erişimine izin verin. | Permission: same. |
| Bildirimlere izin vererek hiçbir gelişmeyi kaçırmayın! | [Ne olunca] bildirim gönderelim mi? | Permission: say when you will notify. |
| Size kişiselleştirilmiş bir deneyim sunabilmemiz için verilerinizi kullanmamıza izin verin. | İzin verirseniz reklamlar ilgi alanlarınıza göre seçilir. | Tracking prompt: say what the data is for. |
| Hey! Seni özledik 👋 | Kaldığınız yerden devam edin: [ne]. | Notification: "sen" and guilt. |
| Günlük hedefinize ulaşmak için harika bir zaman! | Bugünkü hedefe [kaç] adım kaldı. | Notification: give the number. |
| Hatırlatma: Görevinizi tamamlamayı unutmayın! | [Görev adı] için son gün bugün. | Notification: name the task. |
| Güncelleme mevcut! Yeni özellikleri keşfedin. | [Özellik] geldi. Güncellemek için dokunun. | Notification: name what is new. |
| Bildirim tercih yönetimi | Bildirimler | Settings label: noun stack. |
| Karanlık modu etkinleştir | Karanlık mod | Toggle label: the switch already says on or off. |
| Değişiklikler başarıyla kaydedilmiştir. | Kaydedildi. | Status: "başarıyla" and -mIştIr. |
| İşlem başarıyla gerçekleştirilmiştir. | Not silindi. | Status: name what happened. |
| Kayıt silindi. | Hesabınız silindi. | Status: the user's object, not the table row. |
| Yükleme gerçekleştiriliyor... | Yükleniyor… | Status: light verb. |
| Oturumunuz sonlandırılmıştır. | Oturumunuzun süresi doldu. Yeniden giriş yapın. | Status: give the cause and the way out. |

## 6. Store and changelog copy

| Yapay | Doğal | Neden |
|---|---|---|
| [Ad] - Hayatınızı Kolaylaştıran Asistan | [Ad]: [en çok aranan kelime] | Title: name plus the word people search; the slogan is unprovable. |
| Verimliliğin yeni adresi | [İş 1] ve [iş 2] | Subtitle: what it does, in searched words. |
| Yenilikçi, sezgisel ve güçlü | [Ne yapar], [ne yapar] | Subtitle: three adjectives, no fact. |
| [Ad] ile tanışın: … | [Ad], [ne yapar]. | Description: "Meet X". |
| Günümüzün yoğun temposunda düzenli kalmak hiç bu kadar kolay olmamıştı. | [Ad] ile [hangi iş] [kaç] dakikada biter. | Description: empty opener and cliché. |
| Binlerce kullanıcı tarafından tercih ediliyor. | [Sayı] kişi kullanıyor. | Description: only with a real number. |
| • Sezgisel arayüz | • [Ne] tek dokunuşla [olur]. | Feature bullet: what the reader does. |
| • Kişiselleştirilebilir deneyim | • [Neleri] kendinize göre ayarlayabilirsiniz. | Feature bullet: list what can be set. |
| Şimdi indirin ve farkı kendiniz görün! | [Son özellik cümlesi.] | Closing CTA: the store already has the button. |
| Sorularınız mı var? Bize ulaşın! | Sorularınız için: [e-posta] | Question, then answer; give the address. |
| Memnuniyetiniz bizim önceliğimizdir. İadenizi onayladık. | İadenizi onayladık. | Lead with the decision. |
| Önerileriniz bizim için çok değerli. Destek formunu kullanın. | Önerilerinizi destek formundan iletebilirsiniz. | Say how to send feedback. |
| Kesintisiz bir deneyim için Premium'a geçin. | Premium'da reklam çıkmaz. | Paywall: say what Premium removes. Real case. |
| Reklamsız, kesintisiz kullanım | Reklam görmeden kullanın. | Paywall: -sız pair. Real case. |
| Sınırsız erişimin keyfini çıkarın. | Tüm [içerik] açılır. | Paywall: "enjoy unlimited access". |
| 7 günlük ücretsiz deneme sürenizi başlatın. | 7 gün ücretsiz deneyin. | Paywall: noun stack. |
| Yıllık planla %50 tasarruf edin! | Yıllık plan, aylık ödemeye göre %50 daha ucuz. | Paywall: "save 50%". |
| Hata düzeltmeleri ve performans iyileştirmeleri. | [Hangi hata] düzeltildi. [Hangi ekran] daha hızlı açılıyor. | What's New: stock line; list the changes. |
| Bu güncellemede sizler için heyecan verici yenilikler hazırladık! | [Özellik] eklendi. [Ne işe yaradığı]. | What's New: hype with no item. |
| Karanlık modu duyurmaktan heyecan duyuyoruz. | Karanlık mod eklendi. | Name the new feature. |
| Paylaşılan listeleri sizlerle buluşturmaktan mutluluk duyuyoruz. | Listelerinizi artık paylaşabilirsiniz. | Say what readers can do. |
| Yeni bir güncellemeyle karşınızdayız. Takvim artık çevrimdışı çalışıyor. | Takvim artık çevrimdışı çalışıyor. | Start with the change. |
| Uygulamayı sizin için daha iyi hale getirmek için sürekli çalışıyoruz. | Bu sürümde: [değişiklikler] | What's New: English boilerplate. |
| Geri bildirimleriniz doğrultusunda yeni özellikler ekledik. | Siz istediniz, biz de [özellik] ekledik. | What's New: name the feature. |
| Sürüm 2.0 ile birlikte gelen yenilikler | 2.0 sürümündeki yenilikler | Number goes before the noun. |
| Yeni ve geliştirilmiş arama | Arama artık [neyi] de buluyor. | "new and improved". |
| Artık widget'lar destekleniyor! | Ana ekrana widget ekleyebilirsiniz. | Reader as subject; keep the term "widget". |
| Bu güncellemeyi seveceğinizi umuyoruz! 🎉 | [Son değişiklik.] | Tidy closer with emoji. |

## 7. Register

| Yapay | Doğal | Neden |
|---|---|---|
| Hesabınızı oluşturun ve hemen keşfetmeye başla! | Hesabınızı oluşturun, hemen başlayın. | siz and sen in one sentence. |
| Seni özledik! Geri dönmeni bekliyoruz. | Kaldığınız yerden devam edebilirsiniz. | sen, and guilt. |
| Ayarlarını kontrol et ve tekrar dene. | Ayarlarınızı kontrol edip yeniden deneyin. | sen in a sentence in a siz app. |
| İptal Ediniz / Kaydediniz | İptal Et / Kaydet | Buttons are short commands; siz is for sentences. |
| Lütfen şifrenizi giriniz. | Şifrenizi girin. | -iniz is form and petition language. |
| Lütfen e-postanızı girin. Lütfen şifrenizi girin. | E-postanızı ve şifrenizi girin. | "Lütfen" on every line. |
| Sayın kullanıcımız, | Merhaba, | Bureaucratic greeting. |
| Kıymetli üyemiz, size özel bir teklifimiz bulunmaktadır. | Size özel teklif: [ne]. | Same, plus -mAktAdIr. |
| Tarafınıza bir doğrulama kodu iletilmiştir. | Size bir doğrulama kodu gönderdik. | "tarafınıza", passive. |
| Talebiniz alınmış olup en kısa sürede değerlendirilecektir. | Mesajınızı aldık. [Kaç] gün içinde yanıt vereceğiz. | Official letter; give the time. |
| İlgili alanın doldurulması zorunludur. | Bu alanı doldurun. | Form language. |
| Hizmetlerimizden faydalanabilmeniz için üyelik gerekmektedir. | Devam etmek için hesap açın. | Same. |
| Hesabınız tarafımızca askıya alınmıştır. | Hesabınızı [neden] askıya aldık. | "tarafımızca"; say why. |
| Gizlilik hususunda gerekli tedbirler alınmaktadır. | Verileriniz [nasıl] korunur. | "hususunda", passive, no fact. |
| Bilgilerinize sunarız. | (silin) | Letter formula. |
| Uygulamamızı kullandığınız için çok teşekkür ederiz, sizi aramızda görmekten mutluluk duyuyoruz! | Hoş geldiniz. | Onboarding boilerplate. |
| Harika! Tebrikler! 🎉🎉 Hedefinize ulaştınız!!! | Bugünkü hedefe ulaştınız. | Stacked praise, emoji and exclamations. |
| Süper! Profiliniz hazır! 🚀 | Profiliniz hazır. | Same. |
| Hoppala! Ödemeniz geçmedi 😬 | Ödeme alınamadı. Kart bilgilerinizi kontrol edin. | Joking tone on a money error. |
| Selam dostum! 👋 | Merhaba, | Buddy tone. |

## 8. Punctuation and typography

| Yapay | Doğal | Neden |
|---|---|---|
| Notlarınız — her yerde, her zaman. | Notlarınız tüm cihazlarınızda. | TDK uses the long dash only for dialogue lines. |
| Karanlık mod — çok istediniz — sonunda geldi. | Karanlık modu isteyen çoktu. Artık kullanabilirsiniz. | Same; an aside goes in commas or is dropped. |
| 09:00–17:00 arası | 09.00-17.00 arası | In prose, TDK separates hours with a dot and ranges with a hyphen; clocks in the UI follow the system format. |
| Toplantı 13.00'da başlar. | Toplantı 13.00'te başlar. | The suffix follows the reading ("on üçte"). |
| Hızlı Kurulum ve Kolay Yönetim | Hızlı kurulum, kolay yönetim | English Title Case on a Turkish heading. |
| Bağlantı Ve Paylaşım | Bağlantı ve paylaşım | "ve" stays lowercase even in a title-cased heading. |
| Başlıca Özellikler: | Özellikler | Heading with a colon and Title Case. |
| Yükleniyor... | Yükleniyor… | Use the platform's single ellipsis character. |
| Ve sonra… her şey değişti. | [Ne değişti]. | Ellipsis as drama. |
| "Kaydet" düğmesine tıklayın. | Kaydet'e dokunun. | The button's name takes the suffix after an apostrophe. |
| iPhone'nuzda | iPhone'unuzda | The suffix follows the reading ("ayfon"). |
| Google'de arayın. | Google'da arayın. | Same ("gugıl"). |
| 4.8 puan | 4,8 puan | Decimal comma. |
| 10,000 kullanıcı | 10.000 kullanıcı | Thousands take a dot. |
| 25% indirim | %25 indirim | The percent sign goes first, no space. |
| 3 kullanıcılar | 3 kullanıcı | No plural after a number. |
| Notlar, hatırlatıcılar, ve listeler | Notlar, hatırlatıcılar ve listeler | No comma before "ve". |
| Fotoğrafı seçip, gönderin. | Fotoğrafı seçip gönderin. | No comma after -Ip, -ArAk, -IncA. |
| Ücretsiz, ama reklam içerir. | Ücretsiz ama reklam içerir. | Comma before "ama" is an English habit. |
| Not kaydedildi; istediğiniz zaman düzenleyebilirsiniz. | Not kaydedildi. İstediğiniz zaman düzenleyebilirsiniz. | Semicolon bridging two short sentences. |
| herşey, birşey, hiç bir, yada, farketmek | her şey, bir şey, hiçbir, ya da, fark etmek | TDK spelling. |
| 09/12/2026 | 9 Aralık 2026 | US date order misreads as 12 September. |

## 9. Keep as is

These look like a pattern above but are right. Leave them.

| Doğal (keep) | Looks like | Neden |
|---|---|---|
| Kesintisiz güç kaynağı | Hype word "kesintisiz" | Fixed technical term (UPS). |
| İnternet bağlantısı yok. | Negation | The absence is the fact the user needs. |
| Bu dosya geçerli değil. Başka bir dosya seçin. | "değil" contrast | A plain statement and the fix; nothing is revealed. |
| Bildirim gelmiyorsa sorun uygulamada değil, telefonun Odak ayarında olabilir. | X değil, Y | Corrects a likely, real misunderstanding. |
| Ücretsiz | -sız/-siz | One fact, not a list. |
| Reklamsız | -sız list | One line in a plan comparison table. |
| İnternetsiz de çalışır. | -sız | One plain fact. |
| Kablosuz şarj | -sız | Term. |
| Bu not silinsin mi? | Question | A confirmation the buttons answer. |
| Uygulama ücretli mi? Hayır, [ne] ücretsiz. | Question, then answer | FAQ format. |
| Şifreler eşleşmiyor. | Negation | Plain fact. |
| Kaydedilmemiş değişiklikler var. | Passive | The actor does not matter. |
| Uygulama güncellendi. | Passive | Same. |
| Hem iPhone'da hem iPad'de çalışır. | "not only… but also" | Native hem… hem. |
| Şimdi Değil | Negation | Standard iOS button text. |
| İptal Et / Tamam / Aç / Kaydet | sen imperative | Buttons are short commands. |
| Bizimle iletişime geçin. | Stiff phrase | Established; fine in a footer or on a support page. |
| Sorun yaşıyorsanız bize yazın. | "yaşamak" calque | "sorun yaşamak" is established Turkish. |
| Web sitemizi ziyaret edin. | "visit" calque | Established Turkish. |
| Kıble, Kâbe'nin bulunduğu yöndür. | -DIr | A definition; -DIr belongs there. |
| Mevcut parolanızı girin. | “mevcut olan” | Distinguishes the current password from the new one. |
| Çizim Derya tarafından yapıldı. | “tarafından” | The artist is the new information. |
| Son güncelleme 14.05.2026'da yayımlandı. | Version after noun | The number is a date. |
| Ayrıca bildirim sesini Ayarlar'dan değiştirebilirsiniz. | ayrıca ×27.1 | The ratio is about habit; once, linking a second fact, it is fine. |
| Oynat | "play" calque | Right for video; music takes "Çal". |
| Keşfet | Hype word | Established tab name. |
| Bulamazsa uydurmaz. | Too short, colloquial | Plain native Turkish. |
| Oturum açın / Giriş yapın | Two names for one action | Both natural; pick one per app and keep it. |
| Anlayışınız için teşekkür ederiz. | Formal formula | Natural in an outage or apology notice. |
| Gizlilik Politikası | Title Case | The name of a document. |

## 10. Omit needless words

From Strunk's *Elements of Style*: a sentence should have no word it does not need. In Turkish the extra words are often nouns built from verbs, "olan" and "-mektedir".

| Yapay | Doğal | Neden |
|---|---|---|
| Dosyanın dışa aktarılamamasının nedeni, dosyanın açık olmasıdır. | Dosya açık olduğu için dışa aktarılamadı. | "nedeni … -dır" is "için". |
| Şu an itibarıyla bu özellik yalnızca Pro plandaki kullanıcılar tarafından kullanılabilmektedir. | Bu özellik şimdilik yalnızca Pro planda var. | "Şu an itibarıyla" is "şimdilik"; "kullanıcılar tarafından" adds nothing. |
| Her bir yedek tek tek hatalara karşı kontrol edilir. | Her yedek hata denetiminden geçer. | "Her bir" and "tek tek" say the same thing. |
| Uygulama, PDF formatında olan dosyaları açabilme özelliğine sahiptir. | Uygulama PDF dosyalarını açar. | "özelliğine sahiptir" hides the verb; "formatında olan" is the noun. |
| Değişikliklerinizi kaydetmek için Kaydet düğmesine dokunmanız yeterlidir. | Kaydet'e dokunun. | The button name already says what it does. |

## 11. Put statements in positive form

Also from Strunk: say what is, not what is not. Turkish piles up negatives easily ("değil", "-mAz", "olmadan"); the reader then has to undo each one. Warnings the reader needs stay negative ("Bu işlem geri alınamaz").

| Yapay | Doğal | Neden |
|---|---|---|
| Uygulamayı kapatmadan önce kaydetmeyi unutmayın. | Uygulamayı kapatmadan önce kaydedin. | The instruction, without "unutmayın". |
| Fotoğraf pek net değil. | Fotoğraf bulanık. | One word for what it is. |
| Eşitlemenin birkaç dakika sürmesi alışılmadık bir durum değildir. | Eşitleme çoğu zaman birkaç dakika sürer. | "alışılmadık değil" is "çoğu zaman". |
| Deneme süresi bitmeden ücret alınmaz. | Ücret, deneme süresi bittiğinde [tarih] tarihinde alınır. | Say when the charge happens. |
| Bu alan boş bırakılamaz. | Adınızı girin. | Say what to enter. |

## 12. Yazım

TDK spelling of the small words that join or split. `check.py --scan` marks the unambiguous cases automatically (including `bende geldim`, `evde ki`, `geldimi?` and wrong suffixes on numbers or tech terms); true homographs such as `oda` vs `o da` still need a person to read the sentence.

| Yapay | Doğal | Neden |
|---|---|---|
| Fotoğraf yada video ekleyin. Hemde ücretsiz. | Fotoğraf ya da video ekleyin. Üstelik ücretsiz. | The conjunction "de/da" is a separate word; "hem de" can usually go. |
| Bende geldim. Sizde deneyin. | Ben de geldim. Siz de deneyin. | Pronoun + conjunction `de` is separate when the verb agrees with the pronoun. |
| Biliyorumki süre doldu. | Süre doldu. | Conjunction "ki" is separate ("biliyorum ki"); here the opener can go too. |
| Oysa ki dosyayı kaydetmiştik. | Oysaki dosyayı kaydetmiştik. | Fixed conjunctions (`oysaki`, `mademki`, `hâlbuki`, `meğerki`) stay joined. |
| Evde ki yazıcıyı seçin. Dünki sürüm çıktı. | Evdeki yazıcıyı seçin. Dünkü sürüm çıktı. | Suffix "-ki" stays attached; `dünkü`, `bugünkü`, `öbürkü` take a rounded vowel. |
| Silmek istediğinize eminmisiniz? İşlem oldumu? | Silinsin mi? İşlem bitti mi? | The question particle "mi" is a separate word and matches the previous vowel. |
| Toplantı Ankara' da. Kitap ta var. | Toplantı Ankara'da. Kitap da var. | A suffix after an apostrophe joins it; "ta/te" is never a word of its own: write "-ta" attached or the conjunction "da". |
| Toplantı 13.00'da. Yeni cache'ı temizleyin. | Toplantı 13.00'te. Yeni cache'i temizleyin. | Suffixes follow Turkish pronunciation (`on üçte`, `keş-i`). |

## Sources

Rewritten in our own words from:
- [turkish-native](https://github.com/oguzhankayan/turkish-native) (MIT): sentence architecture, verb and lexical fit, product UI localization, marketing copy, register.
- [turkish-anti-ai-skill](https://github.com/yucezerey/turkish-anti-ai-skill) (MIT): AI Türkçesi sözlüğü, sentaks ve morfoloji, register examples, TDK punctuation.
- [turkish-humanizer](https://github.com/deligoez/skills) (MIT): collocation, copula avoidance and `-mış olan` tells.
- [yontu](https://github.com/senrecep/yontu) (MIT): TDK `de/da`, `ki`, `mi` spelling rules and discourse tells.
- [ai-34-languages](https://github.com/fsu-langcomp/ai-34-languages) (MIT-0/CC0): the measured `×N` ratios in section 1.
- Sections 10 and 11: William Strunk Jr., *The Elements of Style* (1918, public domain), rules 13 and 11, and the idea of the `writing-clearly-and-concisely` skill; the examples are our own.

Rows marked "Real case" were found and fixed in a shipped app.
