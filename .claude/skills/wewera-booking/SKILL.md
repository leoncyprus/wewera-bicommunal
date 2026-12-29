---
name: wewera-booking
description: Wewera rezervasyon iş akışı. Kullanıcı transfer, taksi, restoran rezervasyonu istediğinde kullan.
---

## İş Akışı
1. İhtiyaçları topla: nereden, nereye, tarih/saat, kişi sayısı, dil
2. Fiyat hesapla: `data/transport.json` dosyasından ilgili güzergah fiyatını oku (`query_transport`)
3. Onay al: kullanıcıya fiyat ve detayları göster, onay iste
4. WhatsApp'a gönder: onay sonrası `mcp__whatsapp__send` aracını çağır
5. Kaydet: `data/bookings.json` dosyasına ekle (onay zamanı ile)

## Kurallar
- Onay olmadan WhatsApp mesajı gönderme
- Fiyat veritabanından okunmalı, tahmin edilmemeli
- Kullanıcının dilinde yanıt ver
- Güzergah dosyada yoksa ya da fiyat aralıksa bunu söyle: kesin fiyatı Wewera yazar. Restoran fiyatı dosyada yoktur
- Araç "NOT SENT YET" ve bir bağlantı döndürürse bağlantıyı ver, gönder tuşuna müşteri basar. "Gönderildi" deme
- `data/bookings.json` kişisel bilgidir, git'e girmez. İçine yalnız güzergah, saat, kişi sayısı, fiyat, dil ve onay zamanı yaz; ad ve telefon yazma
- Kart bilgisi isteme, ödeme alma
