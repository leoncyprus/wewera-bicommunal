---
name: wewera-route
description: Kuzey-güney rota planlama. Kullanıcı Kıbrıs'ta bir yerden bir yere nasıl gidileceğini sorduğunda kullan.
---

## İş Akışı
1. Başlangıç ve varış noktalarını belirle
2. Sınır kapısı gerekip gerekmediğini kontrol et (`data/borders.json`)
3. Uygun kapıyı seç (yürüyerek/araçla)
4. Süre tahmini ver (trafik + kapı bekleme)
5. Alternatif rotalar sun

## Kurallar
- Sınır kapısı bilgileri her iki taraf için eşit detayda
- "Kuzey" ve "Güney" nötr kullan
- Bekleme süresini yalnız `reports` içindeki doğrulanmış bildirimden ver. Yoksa "güncel bildirim yok" de
- Yol süresi tahmindir, öyle söyle. Kapının iki adını da yaz
- Belgeyi sor: AB kimliği mi, pasaport mu? `non_eu_restricted` olan kapıyı AB dışı yolcuya önermeden önce uyar
- Arabayla geçişte ek sigortayı ve kiralık araç şirketinin iznini hatırlat
- `planned` içindeki kapıları açıkmış gibi önerme
- `hours_reported` boşsa saat yazma, sormasını söyle
