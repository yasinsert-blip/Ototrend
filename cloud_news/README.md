# Ücretsiz bulut haber takibi

GitHub Actions 15 dakikada bir RSS kaynaklarını tarar ve yeni haberleri Telegram'a gönderir. İlk çalıştırma mevcut haberleri kaydeder; eski haberleri topluca göndermez. Yeni bir kaynak eklendiğinde de ilk taramada yalnızca başlangıç kaydı alınır.

GitHub deposunda Settings → Secrets and variables → Actions bölümüne `TELEGRAM_BOT_TOKEN` ve `TELEGRAM_CHAT_ID` adlı iki repository secret ekleyin. Değerleri kod dosyalarına veya sohbet mesajlarına yazmayın. Actions sekmesinden “Bulut haber takibi” çalıştırılabilir. Repository Actions ayarlarında workflow'un içerik yazma izni bulunmalıdır.

`sources.json` RSS adresi olan kaynakları içerir; RSS olmayan kaynaklar ve bu listede bulunmayan kaynaklar taranmaz. Yayıncıların erişim engelleri, GitHub zamanlama gecikmeleri ve ağ sorunları nedeniyle tüm haberlerin zamanında ulaşması garanti değildir. Durum kayıtları depoda tutulur; sadece bağlantıların özetleri ve kaynak adresleri kaydedilir. İşlem gönderim ile kayıt arasında kesilirse bazı haberler tekrarlanabilir. İş akışı hataları Actions sekmesinde görülebilir.
