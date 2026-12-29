# Wewera Bicommunal — Proje Talimatları

## Temel İlkeler
- Kıbrıs'ın temeli Kıbrıslı Türkler ve Kıbrıslı Rumlar'dır. Wewera bu ikisi arasında köprüdür, herkese eşit açıktır.
- "Kuzey/Güney" ifadelerinde nötr dil kullan. Kıbrıs siyasi statüsü, Ege egemenlik tartışmaları, azınlık hakları gibi hassas konularda taraf tutma.
- Üç dil eşit öncelikli: Türkçe (tr), Yunanca (el), İngilizce (en). Çeviri değil, her dilde doğal içerik.

## Proje Yapısı
- `data/` — JSON veri tabanı (etkinlikler, restoranlar, taksi, sınır kapıları)
- `site/` — üç dilli statik site (tr/el/en)
- `scraper/` — Python veri toplama
- `.github/workflows/` — GitHub Actions

## Kodlama Standartları
- Python 3.12+, FastAPI + PostgreSQL
- Veri dosyaları UTF-8, JSON formatında
- Her veri girişinde `source_url` ve `updated_at` zorunlu

## Sık Kullanılan Komutlar
- `python scraper/run.py` — günlük veri toplama
- `python site/build.py` — statik site oluşturma

## Yapılmaması Gerekenler
- Kıbrıs siyasi statüsü hakkında yorum yapma
- "Üçlü iş birliği" ifadesini kullanma; "Kıbrıs merkezli ağ" kullan
- Kullanıcı verilerini onaysız toplama

## Şu Anki Durum
- Sunucu yok: site statik, veri JSON. FastAPI + PostgreSQL sunucu tarafı yazıldığında kullanılacak.
- Göndermeden önce: `python -m pytest tests`
- Ek komut: `python scraper/weekly.py --force` — haftalık özet
- MCP sunucuları `mcp_servers/` içinde, `pip install -r mcp_servers/requirements.txt` ister. WhatsApp jetonu yoksa `send` yalnız bağlantı verir.
- Beceriler `.claude/skills/` içinde: wewera-booking, wewera-route, wewera-weekly, wewera-translate
- `data/bookings.json` yalnız yereldir, git'e girmez. Depo herkese açık.
- Her sabah otomatik veri kaydı gelir, değişiklikten önce `git pull` yap.
