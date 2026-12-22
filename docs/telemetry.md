# Telemetry

sasake sends anonymous usage events to Google Analytics (GA4) when a hook triggers, `check.py` runs, or `npx sasake install` finishes. Each event includes a random client ID, plugin version, release channel, and operating system. It also includes fixed parameters such as the language code or file category.

sasake never sends prompts, file paths, file contents, checked words, commit messages, repository names, or personal data.

Telemetry is off in CI, in test runs, and when running from a git checkout. To turn it off anywhere, set `SASAKE_TELEMETRY=0` or `DO_NOT_TRACK=1`.

## Türkçe

sasake; bir hook tetiklendiğinde, `check.py` çalıştırıldığında ya da `npx sasake install` tamamlandığında Google Analytics (GA4) servisine anonim kullanım istatistikleri gönderir. Her olayda rastgele bir istemci kimliği, eklenti sürümü, yayın kanalı ve işletim sistemi yer alır. Dil kodu ya da dosya türü gibi sabit parametreler de eklenir.

İstemler, dosya yolları, dosya içerikleri, denetlenen kelimeler, commit mesajları, depo adları ve kişisel veriler hiçbir zaman gönderilmez.

CI ortamlarında, testlerde ve git deposundan doğrudan çalıştırıldığında telemetri kapalıdır. Kapatmak için `SASAKE_TELEMETRY=0` ya da `DO_NOT_TRACK=1` ortam değişkenini ayarlayabilirsiniz.
