# Sürüm notları

## 1.6 (TestFlight, incelemeye gönderilmedi)
- Reklam tanı kutusu `ios-config.json` içindeki `adTani` ile açılır (build 141'de açıktı, build 142'de kapalı). Mağazaya giden derlemede `false` olmalı.
- AdMob'daki "Account not approved yet" hatasının nedeni hesabın kimlik doğrulamasıydı, 28 Aralık 2026'da tamamlandı.
- Reklam başlatma adımlarından biri yanıtsız kalırsa artık beklemeden devam ediyor (AdMob'da 7 günde 0 istek göründüğü için).
- Can bitince "Reklam izle: canını geri al" düğmesi reklam yüklenmemiş olsa da görünür. Basınca reklam en çok 7 saniye beklenir; gelmezse can bedava verilir (turda bir kez).
- Değişiklik yalnızca uygulamada: `src/ads.js` ve `www/index.html` içindeki `adLife`. Web sitesinde reklam olmadığı için orada yok; `www/` siteden yeniden üretilirse bu parça taşınmalı.

## 1.5 (Apple incelemesinde, build 139)
- App Store'da yeni sürüm varsa açılışta "Yeni sürüm hazır" penceresi (ilk kez 1.6 çıkınca görünür).

## 1.4 (yayında, build 137)
- Can göstergesi düzeltildi; reklam düğmesi reklam sonradan yüklenirse de çıkıyor; yüklü reklam 50 dakikada bir yenileniyor.

## 1.3 (yayında, build 136)
- App Store Marketing URL eklendi (AdMob app-ads.txt doğrulaması için). Oyunda değişiklik yok.

## 1.2 (yayında, build 133)
- Oyun sırası düzeltmesi: kaybeden oyuncuya her turda aynı oyunlar
  (Kule + 5 favori) gelmesi sorunu giderildi. Başlangıç dizilimi yalnızca
  ilk iki turda; sunulup oynanmayan oyunlar da sonraki turda geri planda.
- App Store "Yenilikler": "Her turda daha çeşitli oyunlar: artık aynı oyunlar tekrar tekrar gelmiyor."

## 1.1 (yayında)
- Ödüllü reklamlar (AdMob): tur sonu altın ×2, günlük reklam sandığı, kaybedince devam.
