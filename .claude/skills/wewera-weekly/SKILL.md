---
name: wewera-weekly
description: Haftalık "Bu Hafta Kıbrıs" özeti oluştur. Her Pazartesi çalıştırılır.
---

## İş Akışı
1. `data/events.json` dosyasından bu haftanın etkinliklerini oku
2. `data/news.json` dosyasından son 7 günün haberlerini oku
3. `data/weather.json` dosyasından hava durumunu oku
4. Üç dilde özet oluştur (tr/el/en)
5. `site/tr/weekly.md`, `site/el/weekly.md`, `site/en/weekly.md` dosyalarına yaz

Bunu `python scraper/weekly.py` yapar ve GitHub Actions her Pazartesi çalıştırır. Başka gün: `python scraper/weekly.py --force`

## Format
- 3 haber + 3 etkinlik + 1 hava durumu ipucu
- Her etkinlikte tarih, yer, tür belirt

## Kurallar
- Haberlerde iki taraf da olsun. Başlığı değiştirme, yorum ekleme, haber metnini kopyalama
- Kaynağı olmayan etkinliği yazma. Az etkinlik varsa uydurma, sıradakini tarihiyle yaz
