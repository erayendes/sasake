# UI copy: buttons, errors, empty states, forms, notifications, onboarding

UI text is read in a second, often in the middle of a task. Each type below has one job. The pattern says what the text must hold, the template gives its shape, and the table shows a machine-like line next to a natural one in English and in Turkish.

Turkish sentences use "siz" or no person, never "sen". Buttons and short commands stay short commands: "Kaydet", "İptal Et", "Sil". `[...]` marks a fact you must supply; never fill it with a guess.

Check UI files with `check.py --lang <code> --kind ui --scan <file>`. The `ui` profile skips the length and rhythm checks, because UI strings are short by design.

## Buttons

**Pattern:** a verb that names what happens when the reader taps it. Use the same verb as the title or question above it. One or two words; no period.
**Template:** `[Verb]` or `[Verb] [object]`.

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | Confirm (under "Remove this device?") | Remove | The button repeats the action from the question |
| en | Proceed to payment | Pay [amount] | Name the action and what it costs |
| tr | Onayla ("Cihaz kaldırılsın mı?" altında) | Kaldır | The button repeats the action from the question |
| tr | Ödeme işlemine devam et | [Tutar] öde | Name the action and the amount |

## Errors

Every error answers two questions: what happened, and what the reader can do now. Write from the reader's side: name what they tried to do and could not. Do not blame the reader, and do not joke about lost work or money.

### Validation

**Pattern:** next to the field, say what to change. Show the rule or the right format.
**Template:** `[What to enter or fix]` or `[Field] [rule]`.

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | Invalid date. | Enter a date after today. | Give the rule the date broke |
| en | Phone number format error. | Enter the number with its area code, like 212 555 0100. | Show the format |
| tr | Geçersiz tarih. | Bugünden sonraki bir tarih seçin. | Give the rule the date broke |
| tr | Telefon numarası formatı hatalı. | Numarayı alan koduyla girin, örneğin 0212 555 01 00. | Show the format |

### System

**Pattern:** something on your side or the network failed. Say what did not happen, whether the reader's work is safe, and the next step.
**Template:** `Couldn't [action]. [State of their work]. [Next step].`

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | Sync error (code -1009). | Couldn't sync. Your edits are saved on this phone. Try again when you're online. | Say that the work is safe, then the step |
| en | Server unavailable. | Couldn't load your orders. Try again in a few minutes. | Name what didn't load |
| tr | Senkronizasyon hatası (kod -1009). | Eşitlenemedi. Değişiklikleriniz bu telefonda duruyor. İnternete bağlanınca yeniden deneyin. | Say that the work is safe, then the step |
| tr | Sunucuya ulaşılamıyor. | Siparişleriniz yüklenemedi. Birkaç dakika sonra yeniden deneyin. | Name what didn't load |

### Blocking

**Pattern:** the reader cannot go on until something changes (plan limit, old app version, account on hold). Say why, and give the one way out as a button.
**Template:** `[What is blocked] because [reason]. [Way out].` + button `[Way out verb]`.

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | Access denied. Upgrade required. | You've used all [N] projects on the free plan. Upgrade to add more. [Upgrade] | Give the limit and the way out |
| en | This version is no longer supported. | Update [App] to keep using it. This version stops working on [date]. [Update] | Lead with the action, then the date |
| tr | Erişim reddedildi. Yükseltme gerekli. | Ücretsiz plandaki [kaç] projenin hepsini kullandınız. Yeni proje için planınızı yükseltin. [Yükselt] | Give the limit and the way out |
| tr | Bu sürüm artık desteklenmemektedir. | Kullanmaya devam etmek için uygulamayı güncelleyin. Bu sürüm [tarih] tarihinde çalışmayı bırakacak. [Güncelle] | Lead with the action; no -mektedir |

### Permission

**Pattern:** before or after a permission was refused, say what the app uses it for and where to turn it on. Give the exact path the platform shows.
**Template:** `[App] uses [what] to [reason].` / `Turn on [what] in [Settings path].`

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | Microphone permission is required for this feature. | [App] uses the microphone to record voice notes. | Give the reason, not the rule |
| en | Permission denied. | Photo access is off. Turn it on in Settings > [App] > Photos. | Give the path |
| tr | Bu özellik için mikrofon izni gereklidir. | Sesli not kaydetmek için mikrofon kullanılır. | Give the reason, not the rule |
| tr | İzin reddedildi. | Fotoğraf erişimi kapalı. Ayarlar > [Uygulama] > Fotoğraflar'dan açabilirsiniz. | Give the path |

## Empty states

**Pattern:** say what will appear here and how to add the first one. One action, as a button when it can be. On a search with no results, say what was searched and what to try.
**Template:** `No [items] yet.` + `[How to add one]`.

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | There's nothing here yet. Start your journey! | No invoices yet. Create one and it shows up here. [New invoice] | Say what goes here and how |
| en | 0 results found. | Nothing matches "[query]". Check the spelling or try a shorter word. | Repeat the query, give a next try |
| tr | Burası şimdilik boş. Yolculuğunuza başlayın! | Henüz fatura yok. Oluşturduğunuz faturalar burada görünür. [Yeni Fatura] | Say what goes here and how |
| tr | 0 sonuç bulundu. | "[arama]" için sonuç yok. Yazımı kontrol edin ya da daha kısa bir kelime deneyin. | Repeat the query, give a next try |

## Forms

### Labels

**Pattern:** a short noun for what goes in the field. Keep it above or beside the field. Placeholder text disappears when the reader types, so it cannot be the only label. When most fields are required, mark only the optional ones.
**Template:** `[Noun]` or `[Noun] (optional)`.

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | Please enter your full legal name here | Full name | The label is a noun; the field shows where to type |
| en | Company name * (mandatory field) | Company name | Mark the few optional fields instead |
| tr | Lütfen buraya tam adınızı giriniz | Ad soyad | The label is a noun |
| tr | Şirket adı * (zorunlu alan) | Şirket adı | Mark the few optional fields instead: "(isteğe bağlı)" |

### Hints

**Pattern:** a line under the field that answers the question the reader would ask before typing: the format, the rule, or why you ask.
**Template:** `[Rule or format].` / `We use this to [reason].`

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | Password must satisfy all security requirements. | At least 10 characters. | State the rule before they fail it |
| en | Your date of birth is collected for compliance purposes. | We ask for this to check that you're over 18. | Say the real reason |
| tr | Şifreniz tüm güvenlik gereksinimlerini karşılamalıdır. | En az 10 karakter. | State the rule before they fail it |
| tr | Doğum tarihiniz mevzuat gereği toplanmaktadır. | 18 yaşından büyük olduğunuzu doğrulamak için soruyoruz. | Say the real reason |

## Notifications

**Pattern:** the news goes in the first words. Name the person, item or time it is about. The lock screen may cut it after one line. Send it only when something happened that the reader asked to hear about.
**Template:** `[Who or what] [did what]` or `[Item] [changes] [when]`.

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | You have a new update regarding your delivery! | Your package arrives today between 2 and 4 PM. | The news itself, first |
| en | Don't forget to complete your daily goal! | 2 lessons left for today's goal. | Give the count, drop the nudge |
| tr | Teslimatınızla ilgili yeni bir güncelleme var! | Paketiniz bugün 14.00-16.00 arasında geliyor. | The news itself, first |
| tr | Günlük hedefini tamamlamayı unutma! | Bugünkü hedefe 2 ders kaldı. | "sen" and the nudge go; the count stays |

## Onboarding

**Pattern:** one screen, one thing the reader learns or sets. Lead to the first real action as soon as you can. Let them skip.
**Template:** `[What they can do here]` + button `[First action]` + `Skip`.

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | Welcome to a smarter way to manage your finances! | Connect a bank account to see your spending by category. [Connect account] [Skip] | Name the first step |
| en | Let's personalize your experience! | Pick 3 topics to fill your feed. | Say what they pick and why |
| tr | Finanslarınızı yönetmenin daha akıllı yoluna hoş geldiniz! | Harcamalarınızı kategoriye göre görmek için banka hesabınızı bağlayın. [Hesap Bağla] [Atla] | Name the first step |
| tr | Deneyiminizi kişiselleştirelim! | Akışınız için 3 konu seçin. | Say what they pick and why |

## Accessibility

Screen readers read UI text out of context: a list of links, one button, the error it announced a moment ago. Write each piece so it makes sense alone.

- **Link text says where it goes.** A list of "click here" links is a list of the same words. Put the target in the link itself.
- **Icon-only buttons need a label.** The label is read aloud in place of the icon: `accessibilityLabel` on iOS, `contentDescription` on Android, `aria-label` on the web. Use the same verb a text button would use. Do not add the control type ("button"), because the screen reader says it already.
- **Errors make sense alone.** A screen reader may announce only the error line. Name the field and say what to do. "Required" or a red border tells a blind reader nothing.
- **Do not rely on color or position.** "Fix the fields in red" and "tap the button below" fail for some readers. Name the field or the button.

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | To read our refund policy, click here. | Read the [refund policy]. | Link text names the target |
| en | Icon button with no label (read as "button") | Label: "Share list" | The label replaces the icon |
| en | Invalid. | Email address is missing the @ sign. | Field name plus the fix, readable alone |
| tr | İade politikamızı okumak için buraya tıklayın. | [İade politikasını] okuyun. | Link text names the target |
| tr | Etiketsiz simge düğmesi ("düğme" diye okunur) | Etiket: "Listeyi paylaş" | The label replaces the icon |
| tr | Geçersiz. | E-posta adresinde @ işareti eksik. | Field name plus the fix, readable alone |

## Sources

Rewritten in our own words; no passage or example is copied.

- ux-writing-skill (MIT): the split of errors into kinds and the "what happened, what to do" rule
- Anthropic's UX copy guidance (ideas only): button verbs, empty states and readable error text
- Apple Human Interface Guidelines, Writing; Material Design, Writing; W3C WCAG 2.2 (2.4.4 Link Purpose, 3.3.1 Error Identification, 4.1.2 Name, Role, Value)
