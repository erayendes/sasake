# UI copy: buttons, errors, confirmations, success, empty states, forms, notifications, onboarding

UI text is read in a second, often in the middle of a task. Each type below has one job. The pattern says what the text must hold, the template gives its shape, and the table shows a machine-like line next to a natural one in English and in Turkish.

Turkish sentences use "siz" or no person, never "sen". Buttons and short commands stay short commands: "Kaydet", "İptal Et", "Sil". `[...]` marks a fact you must supply; never fill it with a guess.

**Before you write,** find out four things:

1. Where the string appears.
2. What the reader is doing at that moment.
3. The tone the project uses.
4. The character limit, from the design, the platform or the project.

When the project does not say, ask the user. If you guess a limit or a tone, you fix the text twice.

Check UI files with `check.py --lang <code> --kind ui --scan <file>`. The `ui` profile skips the length and rhythm checks, because UI strings are short by design. On top of the sentence patterns, the `ui` pack marks five things from this page:

- `error without cause`: a whole string that only says it failed ("Something went wrong. Please try again.", "Bir hata oluştu.")
- `error code only`: a whole string that is only a code ("Error 403", "Hata kodu: 500", "ERR_CONNECTION_TIMEOUT"). A code after a sentence that says what happened passes
- `invalid without the rule`: "Invalid date." or "Tarih geçersiz." with no rule after it
- `color or position only`: an instruction that names a control by its color or place ("Fix the fields in red", "Aşağıdaki düğmeye dokunun")
- `all caps`: a string of four or more words in capital letters, when another mark is in the same string

Turn the pack off with `"packs": ["-ui"]` in `.sasake.json` ([packs.md](packs.md)).

## Buttons

**Pattern:** a verb that names what happens when the reader taps it, with its object when the verb alone is unclear. Use the same verb as the title or question above it. Not "OK", "Submit" or "Yes": they do not say what happens. Usually two or three words; no period.
**Template:** `[Verb]` or `[Verb] [object]`.

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | Confirm (under "Remove this device?") | Remove | The button repeats the action from the question |
| en | Proceed to payment | Pay [amount] | Name the action and what it costs |
| tr | Onayla ("Cihaz kaldırılsın mı?" altında) | Kaldır | The button repeats the action from the question |
| tr | Ödeme işlemine devam et | [Tutar] öde | Name the action and the amount |

## Errors

Every error answers two questions: what happened, and what the reader can do now. Add why it happened when you know it and it helps the reader choose the next step. Write from the reader's side: name what they tried to do and could not. Do not blame the reader, and do not joke about lost work or money. A code on its own ("Error 403") tells the reader nothing; when support needs it, put it after the words.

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

**Pattern:** something on your side or the network failed. Say what did not happen, the cause if you know it, whether the reader's work is safe, and the next step.
**Template:** `Couldn't [action]. [Cause, if known]. [State of their work]. [Next step].`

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

**Pattern:** ask when the reader first uses the feature that needs the permission, not at launch. Lead with what they get, then the permission. After a refusal, say where to turn it on, with the exact path the platform shows.
**Template:** `[App] uses [what] to [reason].` / `Turn on [what] in [Settings path].`

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | Microphone permission is required for this feature. | [App] uses the microphone to record voice notes. | Give the reason, not the rule |
| en | Permission denied. | Photo access is off. Turn it on in Settings > [App] > Photos. | Give the path |
| tr | Bu özellik için mikrofon izni gereklidir. | Sesli not kaydetmek için mikrofon kullanılır. | Give the reason, not the rule |
| tr | İzin reddedildi. | Fotoğraf erişimi kapalı. Ayarlar > [Uygulama] > Fotoğraflar'dan açabilirsiniz. | Give the path |

## Confirmation dialogs

**Pattern:** ask before something the reader cannot undo. The title is the question with the action in it; the body says what will be lost; the buttons repeat the action and offer a way back. The way back may name what the reader keeps ("Keep Editing") when "Cancel" would be unclear. Do not ask before actions that can be undone; offer Undo after them instead.
**Template:** title `[Action] [object]?` + body `[What is lost or what stays]` + buttons `[Action]` / `Cancel`.

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | Are you sure? [Yes] [No] | Delete "Trip to Rome"? Its 42 photos are removed from all your devices. [Delete] [Cancel] | Name the item and the loss; the button names the action |
| en | Do you really want to proceed with signing out? | Sign out of [App] on this Mac? Your notes stay in iCloud. [Sign Out] [Cancel] | Say what stays, so the reader can decide |
| tr | Emin misiniz? [Evet] [Hayır] | "Roma Gezisi" silinsin mi? İçindeki 42 fotoğraf tüm cihazlarınızdan kaldırılır. [Sil] [İptal Et] | Name the item and the loss; the button names the action |
| tr | Çıkış yapma işlemine devam etmek istiyor musunuz? | Bu Mac'te [Uygulama] oturumu kapatılsın mı? Notlarınız iCloud'da kalır. [Oturumu Kapat] [İptal Et] | Say what stays, so the reader can decide |

## Success and progress

**Pattern:** confirm only what the reader cannot see for themselves, in a few words, and name what happened. Keep the praise as small as the task: saving a file earns "Saved", not a celebration. A long wait says what is happening and, when you know it, how long it takes.
**Template:** `[Item] [done verb]` / `[What is happening]… [time or count left]`.

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | Your request has been successfully submitted! | Request sent. We reply within 2 days. | Drop "successfully"; add what happens next |
| en | Loading, please wait... | Importing 120 of 450 photos… | Say what is happening and how far along |
| tr | Talebiniz başarıyla iletilmiştir! | Talebiniz gönderildi. 2 gün içinde yanıtlıyoruz. | "başarıyla" adds nothing; say what comes next |
| tr | Yükleniyor, lütfen bekleyiniz... | 450 fotoğrafın 120'si içe aktarıldı… | Say what is happening and how far along |

## Empty states

**Pattern:** a screen can be empty for three reasons, and each needs its own line. **First use:** say what will appear here and how to add the first one, with one action, as a button when it can be. **Cleared by the reader** (every task done, the inbox read): say that nothing is left and when more comes, with no action. **No results:** say what was searched and what to try.
**Template:** `No [items] yet.` + `[How to add one]` / `[Nothing left]. [When more comes].` / `Nothing matches "[query]". [What to try].`

| Lang | Machine-like | Natural | Why |
|---|---|---|---|
| en | There's nothing here yet. Start your journey! | No invoices yet. Create one and it shows up here. [New invoice] | Say what goes here and how |
| en | Congratulations! You have completed all of your items! | All caught up. New messages show up here. | Cleared by the reader: no action needed |
| en | 0 results found. | Nothing matches "[query]". Check the spelling or try a shorter word. | Repeat the query, give a next try |
| tr | Burası şimdilik boş. Yolculuğunuza başlayın! | Henüz fatura yok. Oluşturduğunuz faturalar burada görünür. [Yeni Fatura] | Say what goes here and how |
| tr | Tebrikler! Tüm öğelerinizi başarıyla tamamladınız! | Okunmamış mesaj yok. Yeni mesajlar burada görünür. | Cleared by the reader: no action needed |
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

**Pattern:** a line under the field that answers the question the reader would ask before typing: the format, the rule, or why you ask. Show it before they type, as well as after a mistake. A tooltip follows the same rule: it says what the label cannot, and never repeats the label.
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

## Tone and length

The project's voice stays the same; the tone follows the reader's moment and what is at stake.

Never use [wordplay](wordplay.md) in errors, payments, permissions and legal text.

- **Routine task, reader in a hurry:** the fewest words. "Saved", "Kaydedildi".
- **First use, reader unsure:** explain one step at a time, in full sentences.
- **Error, reader stuck:** calm and plain. Say the problem first, then the way out. No jokes, no exclamation marks.
- **High stakes (deleting, paying, leaving):** serious and exact. Say what is lost and whether it can be undone.
- **Success:** brief, and as large as the task.

Length targets, as starting points (the scan does not enforce them):

| Type | Target |
|---|---|
| Button | 2-3 words, rarely more than 4 |
| Error, with its fix | up to about 18 words |
| Instruction or hint | about 14 words, 20 at most |
| Notification, title and body | about 10-15 words; the news in the first line |

Short sentences are easier to take in: ux-writing-skill reports that nearly every reader follows a sentence of 8 words and about 9 in 10 follow one of 14.

**Leave room for other languages.** A translation is often longer than the English: ux-writing-skill gives 30-40% more for German. Buttons and titles need that room. Check each string against its limit in the longest language you ship, not in the one you wrote first.

## Accessibility

Screen readers read UI text out of context: a list of links, one button, the error it announced a moment ago. Write each piece so it makes sense alone.

- **Link text says where it goes.** A list of "click here" links is a list of the same words. Put the target in the link itself.
- **Icon-only buttons need a label.** The label is read aloud in place of the icon: `accessibilityLabel` on iOS, `contentDescription` on Android, `aria-label` on the web. Use the same verb a text button would use. Do not add the control type ("button"), because the screen reader says it already.
- **Errors make sense alone.** A screen reader reads the field's label and then its error, or only the error line. Name the field and say what to do: "Email address, must include @" works; "Email address, invalid" does not. "Required" or a red border tells a blind reader nothing.
- **Icons and images say what they mean.** Alt text names the purpose ("Payment failed"), not the picture ("red icon", "image.png"). A status shown only as an icon also gets words.
- **Do not rely on color or position.** "Fix the fields in red" and "tap the button below" fail for some readers. Name the field or the button. The `ui` scan marks these as `color or position only`.
- **Say status changes out loud.** A spinner, a toast or a check mark that only appears on screen is silent for a screen reader. Give it text ("Saved", "Kaydedildi") and announce it: `UIAccessibility.post(notification: .announcement, …)` on iOS, a live region on Android and the web.
- **Spell out what is read aloud.** Screen readers read emoji by their names and may spell short capital words letter by letter. Keep emoji and all-caps words out of labels, buttons and errors.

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

- ux-writing-skill (MIT): `SKILL.md` (the error kinds and their patterns, tone by the reader's moment, length targets), `references/accessibility-guidelines.md` (screen readers, color, labels, room for translation), `references/patterns-detailed.md` (the three kinds of empty state), `templates/error-message-template.md` (the cause in an error, codes)
- Anthropic knowledge-work-plugins, `design/skills/ux-copy/SKILL.md` (Apache-2.0): ask for context, tone and limits first; button labels that name the action; confirmation dialogs; tooltips
- The platform calls for screen readers (`accessibilityLabel`, `contentDescription`, `aria-label`, announcements) are the platforms' own API names
