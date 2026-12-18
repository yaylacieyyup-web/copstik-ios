# Çöpstik · iOS uygulaması

Oyunun web sürümü Capacitor ile iPhone/iPad uygulamasına paketlenir. Mac gerekmez; derlemeyi GitHub Actions'ın macOS makineleri yapar.

- `www/` · oyunun kendisi (kaynak oyundan üretilir, elle düzenlenmez)
- `ios/` · Xcode projesi
- `ios-config.json` · paket kimliği (`bundleId`), sürüm ve Google iOS istemci kimliği (`iosClientId`)
- `scripts/configure.py` · Info.plist, Apple ile Giriş izni, ikon ve açılış ekranını ayarlar

## Derleme
- `main`e her gönderimde imzasız simülatör derlemesi yapılır (derleniyor mu kontrolü).
- **Actions → iOS → Run workflow** imzalı derler ve TestFlight'a yükler. Gereken secrets:
  `APPLE_TEAM_ID`, `ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_KEY_P8` (App Store Connect API anahtarı, Admin rolü).
