# Günlük Okyanus gündemi — çalışma talimatı

Bu depo, https://gomd.pirireis.edu.tr/gundem.php sayfasının kaynağıdır. GOMD sunucusu her yarım saatte bir
`latest.json` dosyasını ve onun kapak görselini çeker, `arac/gundem_lib.php` içindeki `gundemDogrula()` ile
denetler ve geçerliyse yayımlar. Geçersiz bir dosya yayımlanmaz.

## Her sabah yapılacak iş (İstanbul saatiyle 09:00'dan önce bitmeli)

1. **Haberi seç.** Son 48 saatte yayımlanmış, denizler ve okyanuslarla ilgili en önemli 1 gelişmeyi bul
   (bilimsel çalışma, ölçüm rekoru, politika kararı, denizcilik ve ticaret, kıyı afeti).
   `arsiv/` klasöründeki son 14 günün konularını tekrar etme. Haberin kaynağını açıp oku; yalnız oradaki
   bilgiyi kullan.
2. **Veriyle analiz et.** Konuyu GOMD verisiyle (https://gomd.pirireis.edu.tr/source_api.php?action=indicators,
   seriler için action=csv&indicator=...&entity=...) ya da resmî açık kaynaklarla (NOAA, Copernicus, Eurostat,
   OECD, UNCTAD, IMF PortWatch…) sına. Bütün sayıları kodla hesapla; tahmin ya da uydurma sayı yok.
   Haberdeki iddiayı veri desteklemiyorsa bunu yaz.
3. **Yaz.** Türkçe (`tr`) ve İngilizce (`en`) iki dil; her birinde `kicker`, `title`, `dek`, `body`.
   Metin 450–800 kelime, `## ` ara başlıklar, önemli sayılar `**kalın**`. Grafikler metne `{{chart:<id>}}` ile girer.
   Sonda "Neyi söyleyemiyoruz" bölümü: yöntem sınırları.
4. **Grafikler.** 1–3 grafik; `type` line ya da bar, her seri `x` ile aynı uzunlukta, sayı ya da null.
   `link` yalnız site içi (`dataset.php?...`), `source_tr`/`source_en` kaynak ve hesap notu.
5. **Kapak.** `img/<id>/kapak.jpg` (JPEG, kalite 85), 1600×900, en çok 1,5 MB, yazısız sade grafik
   (örnek: `arac/kapak_cizgi.py`). `image` alanı: `gundem_veri/img/<id>/kapak.jpg`.
   JPEG olmalı: LinkedIn, WhatsApp ve Facebook paylaşım önizlemesi bu görseli kullanır.
5b. **Paylaşım metni (isteğe bağlı).** `share_tr` ve `share_en` alanları: `{"short": "...", "hashtags": "#Okyanus #GOMD"}`.
   `short`, X ve Bluesky için başlığın yerine geçen en çok 200 karakterlik vurucu cümle; en çarpıcı sayıyı içersin.
   Yoksa başlık kullanılır. İmza otomatik eklenir (Elyase İskender & Claude Opus 5.5); `author` alanı yazma.
6. **Haber listesi (`news`).** Çıkış noktası olan haber ve çalışmalar, en çok 12; her biri https adresli,
   `title_tr/en`, `sum_tr/en`, `source`, `date`.
7. **Denetle.** `php arac/dogrula.php arac/gundem_lib.php latest.json` → `GECERLI` yazmalı.
   Sayıları kaynağa karşı bir kez daha kontrol et.
8. **Gönder.** Aynı dosyayı `arsiv/<id>.json` olarak da kaydet; `latest.json`, `arsiv/<id>.json` ve
   `img/<id>/kapak.jpg` dosyalarını tek commit'te `main` dalına it.

## Kurallar

- `id` biçimi: `YYYY-AA-GG-kisa-ad` (küçük harf, rakam, tire); `date` aynı gün; `sira`: 1.
- Biçim örnekleri: `arsiv/` klasöründeki yazılar. Hesap örneği: `arac/ornek_hesap/`.
- Haber sitelerinden 15 kelimeden uzun alıntı yok; fotoğraf yok (yalnız kendi grafiklerimiz).
- Hakem sürecindeki makalelerden, dergi adlarından, yazar adlarından söz etme.
- Bir gün uygun konu ya da güvenilir veri bulunamazsa o gün yazı gönderme; yanlış yazı göndermekten iyidir.
