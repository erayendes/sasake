# English examples: machine-like and natural

Words and sentences that read as AI-written or translated, each next to what a native English speaker would write. They are examples, not a ban list: a row can be right in its context, the rules live in [sentences.md](sentences.md), and the real check is the cold read by a reader who never saw the draft ([cold-read.md](cold-read.md)).

Brackets mark a fact you must supply: `[N]`, `[App]`, `[feature]`, `[date]`. Never fill them with a guess; other concrete details in the Natural column only show the shape, so use your product's real facts. Examples are US English; follow the project's locale for spelling, dates and money. An italic cell in the Natural column is what to do (usually: delete it), not text to ship.

## 1. Words AI overuses

`×N` is from ai-34-languages: how many times more often GPT-4.1-mini used the word than human news writers. It is news text, so read the ratio as a habit, not a product-copy rate. Topic words (health, policy, economy) are left out. Rows without a ratio come from the other sources.

| Machine-like | Natural | Why |
|---|---|---|
| Additionally, you can export to PDF. | You can also export to PDF. | additionally ×843; human news writers almost never used it. "Also" is enough |
| This update emphasizes your privacy. | This update keeps [what data] on your device. | emphasize ×314. Names a mood, not a change |
| We understand the importance of your data. | Your data is stored [where], and only [who] can see it. | importance ×39. Show the fact that proves you care |
| The dashboard highlights your progress. | The dashboard shows your progress by week. | highlight ×24. "Shows" is the plain verb |
| This update aims to improve stability. | This update fixes a crash when [action]. | aim ×24. "Aims to" hedges; say what it does |
| Showcase your portfolio with stunning templates. | Put your portfolio online with one of [N] templates. | showcase ×24, plus "stunning" |
| Join our vibrant community of creators. | Ask questions and share your work in the [App] forum. | vibrant ×26. Say where the people are and what they do there |
| Foster collaboration across your team. | Everyone on your team can comment on the same file. | foster ×36 |
| Our dedication to quality sets us apart. | We test every release on [devices] before it ships. | dedication ×44, commitment ×9. Say what you do |
| Built for resilience. | Keeps working when [what fails, e.g. the network drops]. | resilience ×45 |
| We believe in transparency. | You see the full price before you pay. | transparency ×34. A belief is not a fact |
| Enhanced performance. | [Screen] opens [N] times faster. | enhance ×21. "Enhanced" names nothing |
| An innovative way to plan your week. | Plan your week by dragging tasks onto the calendar. | innovative ×18, innovation ×12. Show the new part instead |
| Spark your creativity. | Get a new drawing prompt every morning. | spark ×16 |
| It's crucial to back up your data before updating. | Back up your data before you update. | crucial ×13. The instruction alone carries the weight |
| The key benefit of sync is access anywhere. | With sync, your notes are on every device you sign in to. | key (adj.) ×5 |
| Due to ongoing maintenance, some features may be unavailable. | Search is down for maintenance until [time]. | ongoing ×14. Name what is down and until when |
| Check out our upcoming features! | Up next in [month]: [feature]. | upcoming ×13.5. Fine as a calendar heading (see section 9) |
| We urge all users to update immediately. | Please update to [version]. It fixes a security bug. | urge ×14. Give the reason instead of pressure |
| We're aware of widespread sync issues. | Sync is failing for some people. We're working on a fix. | widespread ×11 |
| As part of our ongoing privacy initiative, … | Starting [date], … | initiative ×11. Readers need the date, not the program name |
| Significantly improved battery life. | Uses about [N]% less battery while [activity]. | significant ×10, significantly ×9 |
| We are closely monitoring the situation. | We're looking into it. Updates at [status page]. | closely ×10, situation ×3 |
| To ensure the best experience, please update the app. | Update the app to keep [feature] working. | ensure ×7.5 |
| Addressed an issue where notifications were not delivered. | Fixed: some notifications didn't arrive. | address ×8. "Fixed" is the word changelogs use |
| We maintain the highest security standards. | Your files are encrypted [where and how]. | maintain ×9 |
| We're focused on delivering value to our users. | Next up: [feature]. | focus ×7. Cut it, or name the next thing |
| Express yourself with custom stickers. | Make stickers from your own photos. | express ×12 |
| We've implemented a new sync engine. | Sync is faster with large libraries. | implement ×9. Readers care about the result, not the build |
| Explore a world of possibilities. | Browse [N] recipes by ingredient. | explore ×8 |
| This release marks a major milestone. | This is version 2.0. | mark ×8 |
| Changes are reflected in real time. | Everyone sees changes right away. | reflect ×6 |
| A fundamental shift in how you manage email. | Email is sorted into two lists, one for messages from people and one for everything else. | shift ×9.5. Say what moved |
| A fresh approach to journaling. | Write one line a day. [App] shows what you wrote on the same date in past years. | approach ×7 |
| Managing passwords can be challenging. | Passwords are hard to remember. | challenge ×15 |
| If you have any concerns, please reach out. | Something wrong? Email [address]. | concern ×8 |
| Experts recommend changing your password regularly. | *[Named source] recommends [what]. Or cut it.* | expert ×9. An unnamed expert is borrowed authority |
| However, this feature requires iOS 17. | This feature needs iOS 17 or later. | however ×26, often with nothing to contrast |
| Your data remains secure. | Your data stays encrypted. | remain ×4 |
| Reach your full potential. | Run 5 km in [N] weeks. | potential ×5. Name the result |
| Individuals who sign up receive 30 days free. | Sign up and get [N] days free. | individual ×5. People, or just "you" |
| Enjoy a smoother experience. | Scrolling is smoother in long lists. | experience ×4. Says nothing on its own |
| This may impact performance. | This may slow down [what]. | impact ×3 |
| We've expanded support for file formats. | Now opens [format] and [format] files. | expand ×6 |
| Work in cooperation with your team. | Work on it with your team. | cooperation ×11 |
| Delve into your stats. | See your stats. | The best-known chatbot word |
| Leverage your existing data. | Use the data you already have. | "Leverage" as a verb is jargon |
| Utilize templates to save time. | Start from a template. | utilize → use |
| Seamless sync across all your devices. | Syncs between [devices] through [service]. | Replace the adjective with the fact behind it |
| A robust backup system. | Backs up every night and keeps backups from the last [N] days. | "Robust" outside its technical sense is filler |
| Streamline your workflow. | Log your time and send the invoice from one screen. | Name the steps that got shorter |
| Empowering creators to share their stories. | Post videos up to [N] minutes long. | "Empower" says nobody does anything |
| Elevate your photos. | Fix the lighting with one slider. | Name the edit |
| Unlock premium features. | Pro adds [feature] and [feature]. | Fine on a purchase button; in body text name what they get |
| Harness the power of AI. | [App] suggests a title for each note. | Say what the AI does |
| A testament to our craft. | *Cut it.* | testament, tapestry, realm: pure decoration |
| Embark on your fitness journey. | Start your first workout. | "Journey" only for real trips |
| In the ever-evolving landscape of productivity apps, … | *Cut it. Start with what the app does.* | "Landscape" opener |
| Navigate your finances with ease. | See where your money went this month. | navigate → the real action |
| Part of our growing ecosystem. | Works with [App A] and [App B]. | Name the other products |
| A plethora of options. | [N] options. | plethora, myriad |
| Meticulously crafted. | *Cut it, or say who made what by hand.* | meticulous/meticulously |
| A pivotal update. | This update changes how [feature] works. | pivotal |
| Comprehensive reporting tools. | Reports by day, week and month. Export them to CSV. | List what is in it |
| Cutting-edge technology. | Name the technology or explain what it does for the reader. | cutting-edge, state-of-the-art |
| A holistic view of your health. | Sleep, steps and heart rate on one screen. | holistic |
| Facilitates communication between team members. | Your team can message each other in the app. | facilitate |
| This underscores our commitment to privacy. | *Cut it.* | underscore (verb), commitment |
| We're excited to unveil Smart Lists. | New: Smart Lists. | unveil |
| The app has garnered over a million downloads. | Downloaded [N] times. | garner |
| Plans that align with your goals. | Plans based on the goals you set. | align with |
| Gain valuable insights into your spending. | See which days you spend the most. | valuable, insights |
| Furthermore, the app supports dark mode. | It also has dark mode. | furthermore, moreover |
| Notably, all files are encrypted. | All files are encrypted. | notably |
| It's worth noting that changes can't be undone. | You can't undo changes. | "It's worth noting" adds nothing |
| In order to continue, please sign in. | Sign in to continue. | "In order to" is "to" |
| Prior to deleting your account, export your data. | Before you delete your account, export your data. | prior to → before |
| This functionality is not available. | This feature isn't available on [plan]. | functionality → feature |
| We will respond in a timely manner. | We reply within [N] business days. | Give the time |
| For further assistance, contact support. | Still stuck? Contact support. | assistance → help |
| Additional settings | More settings | additional → more |
| A Wi-Fi connection is required. | Connect to Wi-Fi to download. | required → the action |
| Your download will commence shortly. | Your download will start in a moment. | commence → start |
| Terminate subscription | Cancel subscription | terminate → cancel |
| Obtain a license key | Get a license key | obtain → get |
| Approximately 5 minutes remaining | About 5 minutes left | approximately → about |
| Regarding your recent inquiry, … | You asked about [topic]. … | regarding, inquiry |
| A wide range of integrations. | Works with [N] apps, including [A] and [B]. | Give the number and names |

## 2. Marketing phrases and empty intensifiers

| Machine-like | Natural | Why |
|---|---|---|
| Unlock the power of your photos. | Search your photos by what's in them. | Name the outcome |
| Say goodbye to messy spreadsheets. Say hello to [App]. | Your budget updates automatically using data from your bank. | Show the new way of working |
| Take your writing to the next level. | Catches [N] kinds of grammar mistakes. | Name the level |
| Transform the way you work. | Before: [old step]. Now: [new step]. | Show a before and after |
| Note-taking, reimagined. | Search the handwritten text in your notes. | Say what is different |
| The future of budgeting is here. | [What ships today]. | Readers want what exists now |
| Everything you need to run your business. | Invoices, time tracking and expenses. | List the parts people check for |
| Your all-in-one productivity solution. | A to-do list, calendar and notes in one app. | Say what kind of app it is |
| Effortless setup in just a few clicks. | Setup has [N] steps and takes about [N] minutes. | Give the real count |
| Join thousands of happy users. | *[N] people use [App] every week. Or cut it.* | Real number or nothing |
| A game-changer for freelancers. | Freelancers get paid [N] days sooner on average. | What changes, for whom, by how much |
| Seamlessly integrates with your favorite tools. | Works with [Slack] and [Google Drive]. | Name the tools |
| Powered by cutting-edge AI. | Writes a first draft from your notes. | Say what the AI does |
| Elevate your workflow. | Turn emails into tasks with one tap. | Name the action |
| Empower your team to do their best work. | Anyone on your team can assign a task and see when it's done. | Make the reader the actor |
| Designed with you in mind. | *Cut it.* | Every app could say it |
| World-class customer support. | We answer within [N] hours, seven days a week. | Give the time |
| Beautiful, intuitive design. | Large text and dark mode. | Name what they will see |
| Hassle-free cancellation. | Cancel anytime in Settings. | Say how |
| Curated just for you. | Picked from the articles you've saved. | Say what the picks are based on |
| Tailored to your needs. | Choose which [items] show on the home screen. | Say what they can change |
| Incredibly fast sync. | Syncs in about [N] seconds. | Intensifier without a number |
| Simply tap the button to get started. | Tap Start. | "Simply" adds nothing |
| Easily share your lists with family. | Share your lists with family. | "Easily" adds nothing |
| Truly private messaging. | Messages are end-to-end encrypted. | truly, genuinely, really |
| Powerful yet simple. | *Cut it, then show one example of each.* | Two empty adjectives |
| Enjoy peace of mind. | Your photos are backed up every night. | Name what is safe and when |
| Experience the difference today. | Try it free for [N] days. | End on the offer |
| Don't miss out! | Offer ends [date]. | Give the deadline |
| Your journey starts here. | Create your account. | Say the next step |
| Imagine never forgetting a birthday again. | [App] reminds you a week before each birthday. | Show what happens |
| Built for teams that move fast. | For teams of [N] to [N] people who [do what]. | Name the real customer |
| Trusted by industry leaders. | *Used by [named customers]. Or cut it.* | Name them or drop the claim |
| Next-gen password manager. | Autofills your passwords in apps and on websites. | Say what it does |

## 3. Calques and non-native phrasing in product English

| Machine-like | Natural | Why |
|---|---|---|
| Please be informed that the app will be updated tonight. | We're updating the app tonight. | Letter formula from many languages; English UI just says it |
| Kindly update the app to continue. | Please update the app to continue. | "Kindly" reads as old-fashioned or as a scam email |
| Please note that changes may take a few minutes. | Changes may take a few minutes. | German "Bitte beachten"; cut the frame |
| Make a control of your settings. | Check your settings. | Turkish "kontrol etmek", German "kontrollieren" |
| Control your email for the code. | Check your email for the code. | "Control" means to direct, not to check |
| Take a decision before you continue. | Choose an option to continue. | "Take a decision" is British at best; UI says "choose" |
| Open the notifications. / Close the Wi-Fi. | Turn on notifications. / Turn off Wi-Fi. | Turkish "açmak/kapatmak"; switches turn on and off |
| Do a reservation | Book a table | "Make a reservation", or the shorter verb |
| Make a search / Do a login / Make sharing | Search / Log in / Share | Use the verb itself |
| Your informations were saved. | Your details are saved. | information, software, feedback, advice have no plural |
| We value your feedbacks and advices. | Tell us what to fix. | Uncountable nouns, and an empty frame |
| Contact with us | Contact us | "Contact" takes a direct object |
| Discuss about the plan / Explain me how it works | Discuss the plan / Explain how it works | No "about" after "discuss"; "explain" takes "to me", or drop "me" |
| Enter to the app | Open the app / Sign in | Turkish "uygulamaya girmek" |
| Login to your account | Log in to your account | "Login" is the noun; "log in" is the verb |
| Setup the app / Backup your files / Checkout now | Set up the app / Back up your files / Check out now | Verb is two words; the noun is one |
| Are you sure to delete this file? | Delete this file? | "Sure to" means "certain to happen" |
| Welcome to our application! | Welcome to [App] | "Application" is formal; say "app" or the name |
| Mobile application | App | Nobody says it out loud |
| Since 3 days you haven't opened the app. | You haven't opened the app in 3 days. | German "seit", Turkish "-dir"; English uses "for/in" |
| Updated before 2 days | Updated 2 days ago | Turkish "2 gün önce" |
| Actual version: 2.4 | Current version: 2.4 | False friend: German "aktuell", Turkish "aktüel", Spanish "actual" |
| Eventually you need to restart the app. | You may need to restart the app. | False friend: German "eventuell" means "possibly" |
| You will become a notification. | You'll get a notification. | False friend: German "bekommen" means "get" |
| Send us a mail | Email us | "Mail" alone means post |
| Your handy number | Your phone number | German "Handy" |
| Sensible data is stored locally. | Sensitive data is stored on your device. | False friend: "sensible" in French/Spanish/German means sensitive |
| Your payment has been realized. | Payment received. | "Realize" (realizar, realisieren, gerçekleştirmek) means understand in English |
| The process is completed successfully. | Done. / Saved. | Turkish "İşlem başarıyla tamamlandı"; name the result |
| An error occurred during the process. | Couldn't save your changes. Try again. | Turkish "işlem" becomes "process"; name the action |
| Successful! / Unsuccessful! | Saved. / Couldn't save. | Turkish "Başarılı/Başarısız"; English names what happened |
| Your request has been taken. | We got your request. | Turkish "talebiniz alınmıştır" |
| Your order has been taken into process. | We're preparing your order. | German "in Bearbeitung" |
| With the new version, you can add tags. | You can now add tags. | Turkish "yeni sürümle birlikte" |
| It is possible to export your notes. | You can export your notes. | Turkish "mümkündür", German "es ist möglich" |
| This gives you the opportunity to share. | You can share it. | Turkish "imkân/fırsat" |
| Forgot my password | Forgot password? | Turkish "Şifremi unuttum" |
| Become a member / Member login | Sign up / Sign in | Turkish "Üye ol / Üye girişi" |
| Enter with Google | Sign in with Google | Turkish "Google ile giriş" |
| I read and accept the user contract. | I agree to the [Terms of Use]. | Turkish "okudum, kabul ediyorum", "sözleşme" |
| Clarification text | Privacy notice | Turkish "aydınlatma metni" (KVKK) |
| Mandatory field | Required | Turkish "zorunlu alan", German "Pflichtfeld" |
| Free cargo / Your cargo is on the way | Free shipping / Your order has shipped | Turkish "kargo" |
| Big campaign: 30% off! | Sale: 30% off | Turkish "kampanya", German "Kampagne" mean a promotion; English "campaign" is the marketing effort |
| Advantageous package | Save [N]% | Turkish "avantajlı paket" |
| For detailed information, click here. | Learn more | Turkish "detaylı bilgi için" |
| Version notes / Last update date | Release notes / Last updated | Turkish "sürüm notları", "son güncelleme tarihi" |
| Thank you for your purchase, we wish you good use! | Thanks for your purchase. | Turkish "iyi kullanımlar" has no English match |
| Good works! (email sign-off) | Thanks, | Turkish "iyi çalışmalar" |
| Don't forget to save your work. | Save your work before you close the app. | Turkish "unutmayın" turns every tip into a reminder |
| Let's start! | Get started | Turkish "Haydi başlayalım" |
| Pass to the next step | Next | Turkish "geç" |
| Please enter password. / Click on button. | Enter your password. / Click the button. | Missing article (Turkish and Slavic languages have none) |
| Please write your name. / Push the button. | Enter your name. / Tap the button. | UI verbs are enter, tap, click |
| Press OK for continue. | Tap OK to continue. | "To", not "for", before a verb |
| You can see it in the screen / in the website. | You can see it on the screen / on the website. | "On" a screen, page or site |
| You can change it on the app. | You can change it in the app. | "In" an app |
| Search a file / Wait the download / Listen the episode | Search for a file / Wait for the download / Listen to the episode | Missing preposition |
| Responsible from / Interested for / Depends from | Responsible for / Interested in / Depends on | Turkish "-den sorumlu", German "abhängig von" |
| Kindly revert with the details. / Do the needful. | Please reply with the details. / [Name the action]. | Indian English email phrases; "revert" means go back |
| Please give your feedback at the earliest. | Please send your feedback by [date]. | Give a date |
| 1.000 users / 9,99$ / until 31.12.2026 / at 14.30 | 1,000 users / $9.99 / until Dec 31, 2026 / at 2:30 PM | Number, money and date formats follow the locale, not the source language |
| Dear user, | *Hi [name], or nothing* | Turkish "Sayın kullanıcı"; English UI rarely greets |

## 4. Sentence shapes

| Machine-like | Natural | Why |
|---|---|---|
| It's not just a to-do list. It's your second brain. | A to-do list that also keeps notes and links for each task. | Contrast reveal; say what it is |
| Not because it's hard. Because nobody has time. | Most people skip backups because they take too long. | Split contrast reveal |
| This doesn't mean you lose your data. It means it moves to the cloud. | Your data moves to [service]. | Split denial of something nobody said |
| Less clutter, more focus. | One list for today; everything else is hidden until you need it. | "Less X, more Y" is a contrast reveal |
| No ads. No tracking. No subscriptions. | Pay [price] once. [Where the data stays]. | Negation list; say what does happen |
| No setup, no hassle, just results. | Sign in with Google to see your calendar right away. | Negation list with a fragment |
| Sync your notes across devices, ensuring you never lose a thought. | Your notes sync across your devices. | Trailing -ing pile-on; end at the claim |
| Reports update automatically, making it easier than ever to stay on top of your numbers. | Reports update every hour. | -ing clause adds no fact |
| Set it once, allowing you to focus on what matters most. | Set it once and [App] [does what] every month. | Pile-on ending in a stock phrase |
| Reports come from your data, no exports, no spreadsheets, no copies to update. | Reports use your data directly. You don’t have to export anything. | Negation list as a tail |
| The result? Faster checkout. | Checkout takes [N] steps instead of [N]. | Question, then answer |
| Tired of losing receipts? Meet [App]. | [App] keeps a photo of every receipt you scan. | Staged question |
| Why does this matter? Because every minute counts. | *Cut the question; keep the fact.* | Self-labeling question |
| The best part: it's free. | It's free. | Colon reveal |
| Here's the secret: small daily goals. | Set one small goal for each day. | Colon reveal |
| One word: speed. | Opens in under [N] seconds. | Colon reveal |
| Fast, simple, and secure. | Opens in [N] seconds and locks with Face ID. | Reflexive three; give as many facts as you have |
| Plan, track, and achieve your goals. | Track your goals week by week. | Triad of verbs |
| It's fast. It's simple. It just works. | The app opens in [N] seconds. You don’t need an account. | Staccato burst |
| [App] serves as your central hub for projects. | Keep your projects in [App]. | Dodging "is" |
| The app boasts over 200 templates. | The app has over 200 templates. | Dodging "has" |
| The new design features a cleaner layout. | The new design has bigger text and fewer buttons. | "Features" as "has" |
| The app allows you to share files. | You can share files. | Abstract subject; make the reader act |
| Our solution enables teams to track time. | Your team can track time. | Abstract subject |
| This feature lets users create folders. | You can create folders. | Talk to the reader, not about "users" |
| From beginners to pros. | For [who it is really for]. | False range |
| From planning to execution, we've got you covered. | Plan the project, assign tasks and track hours. | False range plus stock phrase |
| Because your time matters. | Try it free for [N] days. | Tidy closer; end on the action |
| Productivity, redefined. | *Cut it.* | Tidy closer that fits any app |
| Great habits start small. | Start with one habit. [App] adds the next when you're ready. | Wisdom line |
| Simplicity is the ultimate feature. | *Cut it.* | Wisdom line nobody would argue with |
| In today's fast-paced world, staying organized is more important than ever. | [App] keeps your tasks, notes and files in one place. | Empty era opener |
| Whether you're a student or a professional, [App] has you covered. | For students who [need what]. | False-choice opener |
| When it comes to privacy, we take it seriously. | Your messages are end-to-end encrypted. | "When it comes to" opener |
| By using smart lists, you can save time. | Smart lists collect [what] for you. | "By + -ing" opener |
| Here's why this matters. | *Cut it.* | Self-narration |
| This may potentially help reduce errors. | *This reduces errors. Or: this can catch [what].* | Stacked hedges |
| It is worth noting that sync runs only on Wi-Fi. | Sync runs only on Wi-Fi. | Roundabout opener; start with the fact |
| In this guide, we will walk you through setting up sync. | *Cut it. Start with the first step.* | The text describes itself |
| A highly robust and scalable sync engine. | Sync keeps [N] devices up to date. | Stacked qualifiers; one fact beats three adjectives |
| Sync stopped due to the fact that the disk is full. | Sync stopped because the disk is full. | Padded phrase; "because" is enough |
| You can add tags. You can pin notes. You can share lists. | Add tags, pin notes and share lists. | Same opening word three times |
| Your workspace… your hub… your dashboard… (same screen) | *Your dashboard (every time)* | Synonym cycling; one thing, one name |

## 5. UI strings

| Machine-like | Natural | Why |
|---|---|---|
| Click here | Download the guide | Link text says where it goes |
| Submit | Send / Create account / Save | Button says what happens |
| OK (on a delete dialog) | Delete | The confirm button repeats the action |
| Yes / No | Delete / Cancel | Verbs, not yes and no |
| Proceed | Continue | Plain word |
| Initiate backup | Back up now | Plain verb |
| Terminate session | Sign out | Plain verb |
| Get started now! | Get started | No hype on buttons |
| Let's go! | Start workout | Name the action |
| An error has occurred. | Couldn't load your messages. Check your connection and try again. | Say what failed and what to do |
| Oops! Something went wrong :( | Couldn't save your photo. Try again. | Name it; no cute filler |
| Invalid input. | Enter an email address like name@example.com. | Show the right format |
| Error 500: Internal Server Error | Something went wrong on our end. Try again in a few minutes. | Users don't read status codes |
| Authentication failed. | Wrong password. Try again or reset it. | Say which part is wrong |
| The operation could not be completed. | Couldn't move the file. [Folder] is full. | Name the operation and the reason |
| Your session has expired. Please re-authenticate. | You've been signed out. Sign in again to continue. | Plain verb |
| Insufficient storage. | Not enough storage. Free up [N] MB and try again. | Plain words plus the next step |
| This field is required. | Enter your name. | Say what to put there |
| Password does not meet complexity requirements. | Use at least 8 characters, including a number. | State the rule |
| Request timed out. | This is taking too long. Check your connection and try again. | Say it from the reader's side |
| No data available. | No notes yet. Tap + to write one. | Empty state says how to fill it |
| Nothing to see here! | No messages yet. | No jokes in empty states unless the brand is playful |
| Your list is empty. Start your productivity journey now! | Add your first task. | One action |
| This app requires access to your camera to function properly. | [App] uses the camera to scan receipts. | Permission text gives the reason |
| We need your location to provide a better experience. | [App] uses your location to show stores near you. | "Better experience" is not a reason |
| Allow notifications to stay updated! | Get a notification when [event]. | Say which notifications |
| Please grant the necessary permissions. | Allow photo access in Settings > [App] > Photos. | Give the path |
| Don't forget to check out our new features! 🎉 | You can now [do what]. | Notification says something new |
| We miss you! Come back and continue your journey. | *You have [N] unread messages. Or don't send it.* | Guilt notification |
| Your daily reminder to stay productive! | Time for [habit]. | Name the task |
| Reminder: You have an upcoming event. | [Event] starts in 15 minutes. | Put the fact in the notification |
| Action required regarding your subscription | Your subscription ends on [date]. | Say the fact; no alarm |
| Enable dark mode functionality | Dark mode | Toggle labels are nouns |
| Toggle notifications on/off | Notifications | The switch shows on and off |
| Data synchronization | Sync | Plain word |
| When enabled, this setting allows the app to send you reminders. | Get a reminder before each event. | Footer says what happens |
| Manage your preferences | Settings | Plain label |
| Welcome aboard! Let's embark on this exciting journey together. | Welcome to [App]. Let's set up your first [list]. | Onboarding gives the first step |
| Personalize your experience | Pick the topics you follow | Say what they pick |
| Get the most out of [App] | Tip: [one tip]. | Give the tip itself |
| Successfully saved! | Saved | Short success message |
| Your changes have been saved successfully. | Changes saved. | "Successfully" is implied |
| Processing your request… | Uploading 3 photos… | Name what is happening |
| Are you sure you want to proceed with the deletion of this item? | Delete this note? | Name the thing and the verb |
| This action is irreversible. | You can't undo this. | Plain words |
| Please enter your e-mail address in the field below. | Email | The label is enough |

## 6. Store and changelog copy

| Machine-like | Natural | Why |
|---|---|---|
| TaskMaster Pro – The Ultimate AI-Powered Productivity Solution | [Name]: To-Do List & Planner | Title holds the words people search for |
| Unlock your full potential | Tasks, reminders and shared lists | Subtitle says what is inside |
| Welcome to [App], the revolutionary app that will transform the way you take notes! | [App] is a notes app for [who]. [Main thing it does]. | First line says what it is |
| Whether you're a busy parent, a student or a professional, [App] has something for everyone. | Made for [who]. | Name the reader |
| 🚀 Lightning-fast performance ✨ Beautiful design 🔒 Rock-solid security | - Opens in about [N] seconds<br>- Dark mode and large text<br>- Locks with Face ID | Plain bullets with facts |
| And much more! | *Cut it, or list the rest.* | Vague tail |
| Download now and start your journey! | Free for [N] days, then [price] a year. | End on the offer |
| Our passionate team works around the clock to bring you the best experience. | *Cut it.* | About you, not the reader |
| The #1 app for budgeting | *Cut it, or cite the ranking with its source and date.* | Stores reject unproven claims |
| Bug fixes and performance improvements. | Fixed a crash when [action]. [Screen] loads faster. | Common, but tells the reader nothing; name what they will notice |
| We're thrilled to announce dark mode! | New: dark mode. | Feelings are not news |
| In this release, our team has been hard at work to bring you exciting improvements. | *Cut it. Start with the first change.* | Throat-clearing |
| We've made various improvements under the hood to enhance your experience. | Sync uses less battery. | Name one real change |
| Introducing Smart Lists – a game-changing way to organize! | New: Smart Lists, which collect [what] automatically. | Say what it does |
| Addressed an issue where users were unable to log in. | Fixed: some people couldn't log in. | "Fixed" plus the plain problem |
| Enhanced stability. | Fixed [N] crashes. | Number instead of adjective |
| Improved UI/UX. | Bigger buttons on the [screen] screen. | Users don't say UI/UX |
| Thanks for using [App]! If you enjoy it, please leave a 5-star review ⭐️⭐️⭐️⭐️⭐️ | If [App] helps you, a rating helps us too. | Once, plainly; no stars |
| This release introduces a plethora of exciting new features. | This release adds [A] and [B]. | Release notes list facts |
| Leveraged a new caching mechanism to optimize load times. | Pages load faster because results are cached. | Result first, plain verb |
| Limited time offer!!! Don't miss out! | [Plan] is [price] until [date]. | Promotional text with the fact |
| Unleash Your Creativity (screenshot caption) | Draw with [N] brushes | Caption says what the screenshot shows |
| The best app ever! Download now! (Play short description) | [What it does] for [who]. | Short description is a summary, not a cheer |
| [Lib] is a powerful, flexible, and lightweight library that empowers developers to build amazing apps. | [Lib] [does what] in [language]. Install: `[command]` | README opens with what it is and how to install |
| ## 🚀 Features | ## Features | No emoji in headings |
| [Lib] seamlessly handles all your data needs. | [Lib] reads CSV and JSON and writes Parquet. | Name the formats |

## 7. Register and tone

| Machine-like | Natural | Why |
|---|---|---|
| Hey there, superstar! 👋 | Hi [name], | Over-friendly greeting |
| Woohoo! You did it! 🎉 | Done. [What's next]. | Celebration for a routine step |
| Uh-oh! Looks like something went wrong. | Couldn't send the message. Try again. | Cute filler before the fact |
| Let's be honest, nobody likes filling in forms. | We only ask for your email. | Chummy opener |
| Great question! | *Cut it.* | Chatbot leftover |
| We get it. Life is busy. | *Cut it.* | Fake empathy |
| You've got this! 💪 | *Cut it, or give the next step.* | Empty cheer |
| Ready to level up?! | Start the [next lesson]. | Hype punctuation |
| Amazing!!! Your profile is complete!!! | Your profile is complete. | Stacked exclamation marks |
| We have noticed that you haven't completed your profile. | Add a photo so friends can find you. | Surveillance tone; give the reason |
| We're sorry, but we are unable to process your request at this time. | Couldn't send the payment. Check your card details and try again. | "We" talk hides what failed |
| We value your feedback. | Tell us what to fix: [link]. | Say what to do |
| Our team is working hard to resolve this issue. | We're fixing it. Updates at [status page]. | Effort is not news |
| Your privacy is our top priority. | We don't sell your data. Messages are end-to-end encrypted. | Facts instead of a priority claim |
| We sincerely apologize for any inconvenience this may have caused. | Sorry about that. [What we fixed]. | Over-apology |
| Unfortunately, we were unable to locate your account. | No account found with that email. | "Unfortunately" plus "we" detour |
| Dear valued customer, | Hi [name], | Form letter |
| Please be advised that your plan will renew. | Your plan renews on [date]. | Legal-letter frame |
| Should you have any questions, do not hesitate to contact us. | Questions? Email [address]. | Stiff closing formula |
| Thank you for your patience and understanding. | Thanks for waiting. | Formula; shorter is warmer |
| No thanks, I don't like saving money. | No thanks | Guilt on the decline button |
| As previously mentioned, … | *Cut it.* | Passive-aggressive in UI |
| I hope this helps! Feel free to reach out if you have any questions. | Email [address] if you're stuck. | Chatbot residue in docs |
| We'll be honest: we were skeptical too. | *Cut it, unless there's a real story.* | Fake vulnerability |

## 8. Punctuation and typography

| Machine-like | Natural | Why |
|---|---|---|
| Sync — now faster than ever. | Sync is faster. | Dash as a pause in short text |
| Your data — safe and sound. | Your data is encrypted on your device. | Dash plus an empty phrase |
| It's not a tool — it's a teammate. | *Cut it, or say what it does.* | Dash carrying a contrast reveal |
| Fast -- and free. | It's free and opens in [N] seconds. | Double hyphen as a dash |
| Your Files Are Being Uploaded To The Cloud | Uploading your files | Title Case on a sentence; also passive |
| Manage Your Account Settings (web heading) | Manage your account settings | Sentence case on the web and Android; Apple uses title case only for buttons, menus and short titles |
| ✅ Unlimited lists ✅ Dark mode ✅ Widgets | - Unlimited lists<br>- Dark mode<br>- Widgets | Emoji as bullets |
| 🔥 What's New | What's new | Emoji in headings |
| Loading..... | Loading… | One ellipsis character |
| Stay tuned... | Coming in [month]. | Trailing teaser |
| **Speed:** Faster sync. **Design:** New icons. | Sync is faster, and the icons are new. | Bold label on every item |
| Sync is **really** fast and **always** on. | Sync runs every [N] minutes. | Bold as decoration; bold only what the reader must not miss |
| Don’t close the app while it's syncing. | Don't close the app while it's syncing. | Curly and straight apostrophes mixed; follow the file's style |
| FREE TRIAL / IMPORTANT: | Free trial / Important: | All caps shouts |
| Go to Settings → Privacy | Go to Settings > Privacy & Security | Use the path style and exact names of the platform |
| 𝗡𝗘𝗪 𝗙𝗘𝗔𝗧𝗨𝗥𝗘𝗦 (store description) | New features (on its own line) | Fake-bold letters are read out one by one by screen readers and don't match searches |
| Save. / Cancel. | Save / Cancel | No period on buttons and labels |
| Ready to start?! | Ready to start? | Interrobang |
| Sync & share your notes & photos. | Sync and share your notes and photos. | "&" in body text; keep it in short titles |
| The report is high-quality and well-documented. | The report is high quality and well documented. | Hyphen only before the noun |

## 9. Keep as is

These look like a pattern above but are what a native writer would put there.

| Looks like | Keep | Why it's fine |
|---|---|---|
| Negation | No internet connection | A plain status; it says exactly what's wrong |
| Negation list | Free to start. No card required. | One absence, next to the button |
| Negation | No ads | One fact people search for in the store |
| Question, then answer | Can I use it offline? (FAQ) | A real question in the reader's words |
| Question, then answer | Need help? Contact support. | The reader's question, then what to do |
| Question, then answer | Don't have an account? Sign up | Standard sign-in link |
| Contrast | Not now | Standard dismiss button |
| Negation | You can't undo this. | The warning the reader needs |
| Apology | Sorry, this video isn't available in your country. | One short apology for something the user can't fix |
| Bare fragment | Skip for now | Standard onboarding button |
| Formal word | Restore Purchases | Apple's required wording; don't change it |
| Ellipsis | Save As… | Apple and Windows convention: the item opens a dialog |
| Ellipsis | Loading… | One ellipsis on a progress label is the convention |
| Title Case | Add to Home Screen | Apple's own label; match system wording exactly |
| Unicode path | Settings > Privacy & Security | Copy system names and paths exactly, "&" included |
| Fixed brand text | Sign in with Apple / Continue with Google | Provider buttons use the provider's exact text |
| "&" | [Name]: Notes & Lists (store subtitle) | Saves characters where space is short |
| Overused word | Upcoming (calendar heading) | The normal label for future events |
| Overused word | robust to outliers / leverage (finance) | Technical meanings stay |
| False range | From $4.99 a month | A real price range |
| Reflexive three | Works on iPhone, iPad and Mac. | There really are three |
| "However" | Sync is on by default. However, videos sync only on Wi-Fi. | A real contrast |
| Em dash | The importer reads three formats — CSV, JSON and Parquet — without extra packages. (long README) | A dash pair around an aside that has its own commas; 1-2 per page in long docs is normal |
| Changelog formula | Small fixes. (a release with only small fixes) | True and short; there is nothing more to name |
| Vague link text | Learn more | Standard link after a short explanation |

## 10. Omit needless words

From Strunk's *Elements of Style*: a sentence should have no word it does not need. Cut a word when the sentence says the same thing without it.

| Machine-like | Natural | Why |
|---|---|---|
| The reason why the export failed is that the file is open. | The export failed because the file is open. | "The reason why … is that" is "because" |
| At this point in time, this feature is only available to users on the Pro plan. | For now, this feature is on the Pro plan only. | "At this point in time" is "now"; "users on" adds nothing |
| Each and every backup is checked for errors. | Every backup is checked for errors. | "Each and every" says "every" twice |
| The app has the ability to open files that are in the PDF format. | The app opens PDF files. | "Has the ability to" is the verb; "that are in the … format" is the noun |
| Revert back to the previous config if sync fails. | Return to the previous config if sync fails. | "Revert back" repeats "back"; "revert" or "return" suffices |
| Both exported lists contain the exact same items. | Both exported lists contain the same items. | "Exact same" says "same" twice |
| Tap the button that says Save in order to save your changes. | Tap Save. | The button name and the result are already clear |

## 11. Put statements in positive form

Also from Strunk: say what is, not what is not. A negative sentence makes the reader work out the positive one. Warnings the reader needs stay negative ("You can't undo this", section 9).

| Machine-like | Natural | Why |
|---|---|---|
| Don't forget to save before you close the app. | Save before you close the app. | The instruction, without the double step |
| The photo is not very sharp. | The photo is blurry. | One word for what it is |
| It is not uncommon for sync to take a few minutes. | Sync often takes a few minutes. | "Not uncommon" is "often" |
| You won't be charged until the trial is over. | Your card is charged on [date], when the trial ends. | Say when the charge happens |
| This field cannot be left empty. | Enter your name. | Say what to enter |

## Sources

Rewritten in our own words; no passage is copied. Ratios are measured data from ai-34-languages.

- [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) (MIT): `copywriting/references/ai-tells.md` and `natural-transitions.md`, `seo-audit/references/ai-writing-detection.md`, `copy-editing/references/plain-english-alternatives.md`
- [blader/humanizer](https://github.com/blader/humanizer) (MIT)
- [fsu-langcomp/ai-34-languages](https://github.com/fsu-langcomp/ai-34-languages) (MIT-0/CC0): English lemmas GPT-4.1-mini overuses compared with human news text
- Wikipedia, [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)
- [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) (MIT): split contrast shapes, openers and emphasis clichés
- [amperser/proselint](https://github.com/amperser/proselint) (BSD-3-Clause): redundant phrases, commercialese and uncomparables
- Calques and non-native phrasing: common errors in product English by Turkish, German, Spanish and Indian English speakers, written for this file
- Sections 10 and 11: William Strunk Jr., *The Elements of Style* (1918, public domain), rules 13 and 11, and the idea of the `writing-clearly-and-concisely` skill; the examples are our own
