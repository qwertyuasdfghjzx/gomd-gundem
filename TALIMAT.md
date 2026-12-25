# Günlük Okyanus gündemi — çalışma talimatı

Bu depo, https://gomd.pirireis.edu.tr/gundem.php sayfasının kaynağıdır. GOMD sunucusu her yarım saatte bir
`latest.json` dosyasını ve onun kapak görselini çeker, `arac/gundem_lib.php` içindeki `gundemDogrula()` ile
denetler ve geçerliyse yayımlar. Geçersiz bir dosya yayımlanmaz.

## Her sabah yapılacak iş (İstanbul saatiyle 09:00'dan önce bitmeli)

0. **Geniş tara.** `python3 arac/tara.py > tarama/<YYYY-AA-GG>.md` çalıştır ve dosyanın tamamını oku.
   Araç `arac/tarama_kaynaklar.json`'daki listeyi kullanır:
   - **Haber:** Google News RSS'te son 48 saat; İngilizce ~40, Türkçe ~25 sorgu, ayrıca Fransızca, İspanyolca ve Almanca.
     Konular: iklim ve okyanus ısısı, buz, deniz seviyesi, ekosistem ve balıkçılık, derin deniz madenciliği ve açık deniz hukuku,
     kirlilik, denizcilik, boğazlar ve navlun, kıyı afetleri, Türk denizleri.
   - **Bilim ve sektör RSS akışları:** ScienceDaily, phys.org, gCaptain, Splash247.
   - **Bluesky:** anahtar kelimelerle "en çok etkileşim" araması ve izlenen ~65 doğrulanmış hesabın son gönderileri.
     Hesaplar şu gruplarda: kurum, bilim insanı, denizcilik ve ticaret, medya, aykırı.
   - **X (Twitter):** gönderiler bu ortamdan doğrudan okunamıyor. Raporun sonundaki X listesini WebSearch ile tara:
     `site:x.com <hesap>` ya da hesap adı ile konu. En az kurum, denizcilik ve aykırı gruplarına bak.
   - Araç çıktısı **güncellik × etki** puanıyla sıralanır. Etki, haberi kaç ayrı kaynağın verdiğine, sosyal medya
     etkileşimine ve resmî kaynak olup olmadığına bakar. Puan yalnız sıralama içindir; son kararı sen verirsin.
     Araç bir kaynağa ulaşamazsa raporun sonunda yazar; bunu özet notuna ekle.
   - Aracın kaçırabileceği konular için en az 3 serbest WebSearch daha yap. Biri Türkçe olsun, biri resmî kurumların
     duyurularına baksın (NOAA, Copernicus, IMO, ISA, WMO, Çevre Bakanlığı).
1. **Haberi seç.** Havuzdan son 48 saatin en önemli 1 gelişmesini seç (bilimsel çalışma, ölçüm rekoru, politika
   kararı, denizcilik ve ticaret, kıyı afeti). Ölçütler bu sırayla uygulanır:
   1. **Güncellik:** son 48 saat; son 24 saat daha iyi.
   2. **Etki:** kaç kişiyi, hangi ölçekte etkiliyor; kaç ayrı kaynak ve ne kadar sosyal yankı var.
   3. **Veriyle sınanabilirlik:** GOMD verisi ya da resmî açık veriyle sınanabiliyor mu?
   4. **Tekrar yok:** son 14 günün konusunu ya da açısını tekrar etme (araçtaki ⚠ uyarısı yalnız ipucudur).
   5. **Çerçeve ve yöntem tekrarı yok:** konu farklı olsa da son 14 günün yazı çerçevesini ya da ana veri setini
      tekrar etme. Seçmeden önce `arsiv/` klasöründeki son 14 günün yazılarına bak; her birinin çerçevesini
      (ör. "haberdeki sayı ile veri çelişiyor", "rekor/sıralama", "açıklayıcı: bu karar ne getiriyor",
      "uzun dönem eğilim", "ülke karşılaştırması") ve ana göstergesini (ör. IMF PortWatch geçişleri, ERSST,
      OECD koruma alanı) not et. Son iki yazının çerçevesi aynıysa üçüncüsü başka bir çerçeve kullanır; aynı
      ana gösterge 14 gün içinde ikinci kez ana grafik olamaz. Gündemin en büyük haberi bu kurala takılıyorsa
      ya farklı bir çerçeve ve veriyle yaz ya da havuzdaki bir sonraki adaya geç. Kararı `## Seçim` notunda
      "Çerçeve:" satırıyla açıkla.
   Haberin kaynağını açıp oku; yalnız oradaki bilgiyi kullan. Sosyal medya gönderisi kaynak değil, ipucudur:
   iddiayı birincil kaynakta (kurum açıklaması, veri, belge) doğrula.
   **Aykırı sesler havuzda yer alır:** ana akımdan farklı bir görüş şu koşulları sağlıyorsa ana akım haberle aynı
   değerlendirilir. Sınanabilir bir iddia içermeli. Veriye ya da belgeye dayanmalı. Kişisel saldırı ve komplo
   içermemeli. GOMD verisiyle sınanabilmeli. Böyle bir görüş seçilirse ana akım görüş de yazıda yer alır ve hangisini
   verinin desteklediği açıkça yazılır.
   Tarama dosyasının sonuna `## Seçim` başlığıyla kısa bir not ekle: seçilen konu ve neden seçildiği, ayrıca
   değerlendirilip elenen ilk 5 aday ve elenme nedenleri (tekrar, veri yok, doğrulanamadı, düşük etki…).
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
5c. **Sosyal medya kartı.** `card_tr` ve `card_en` alanları: `{"headline": "...", "stats": [["+0,81 °C", "açıklama"], ["+0,10 °C", "açıklama"]], "note": "kaynak ve dönem", "chart": "<grafik id>"}`.
   Başlık tek cümlede en çarpıcı karşıtlığı ya da rakamı söylesin; iki sayı da yazıdaki hesaplardan gelsin.
   `python3 arac/sosyal_kart.py latest.json img/<id>` → `og-tr.jpg`, `og-en.jpg` (bağlantı önizlemesi, 1200×627) ve
   `post-tr.jpg`, `post-en.jpg` (görselli gönderi, 1080×1350). Dördüne de bak; taşan ya da üst üste binen yazı varsa düzelt.
6. **Haber listesi (`news`).** Çıkış noktası olan haber ve çalışmalar, en çok 12; her biri https adresli,
   `title_tr/en`, `sum_tr/en`, `source`, `date`.
7. **Denetle.** `php arac/dogrula.php arac/gundem_lib.php latest.json` → `GECERLI` yazmalı.
   Sayıları kaynağa karşı bir kez daha kontrol et.
8. **Gönder.** Aynı dosyayı `arsiv/<id>.json` olarak da kaydet. Tek commit'te `main` dalına şunları it:
   `latest.json`, `arsiv/<id>.json`, `img/<id>/` klasöründeki kapak ve kart görselleri ve `tarama/<tarih>.md`.
   Yazı gönderilmeyen günlerde de tarama dosyasını, nedenini yazarak it.

## Haftalık bülten (her cuma, haftanın özeti yazısı yayımlandıktan sonra)

`arac/bulten.py`, o gün dahil son 7 günün bütün yazılarından iki sütunlu, arkalı önlü tek yaprak (A4) TR ve EN PDF üretir.

1. `pip install --break-system-packages segno pypdf pillow playwright`; Chromium yoksa `playwright install chromium`.
2. `python3 arac/bulten.py <YYYY-AA-GG>` (cumanın tarihi). `TAMAM` yazmalı. Araç metin ya da sayı üretmez; yazıların başlık, özet ve kart sayılarını kullanır.
3. İki PDF'in iki yüzüne de bak: taşan, kesilen ya da üst üste binen yazı olmamalı.
4. `bulten/` klasörünü tek commit ile `main` dalına it. Sunucu 20 dakikada bir `bulten/index.json` dosyasına bakar, sha256 denetiminden sonra
   https://gomd.pirireis.edu.tr/bulten.php sayfasında yayımlar ve cuma 15.00'ten sonra yalnız onaylamış abonelere e-posta gönderir.
5. E-postası gitmiş bir sayının başlığını değiştirme; yalnız açık bir hata varsa yeniden üret (sayı numarası aynı kalır).

Haftanın özeti `id`'si `<tarih>-haftanin-deniz-gundemi` olmalı; bülten onu manşet yapar. Özet yoksa bülten yine üretilir, manşet boş kalır.

## Kurallar

- `id` biçimi: `YYYY-AA-GG-kisa-ad` (küçük harf, rakam, tire); `date` aynı gün.
- `sira`: **en son yazı her zaman en üstte olmalı.** Site gün içinde küçük numarayı üste koyar. Günün ilk yazısına 50 ver,
  sonraki her yazıya bir eksiğini (49, 48…). Aynı güne ait yazıların `sira` değerine `arsiv/` klasöründen bak.
- Biçim örnekleri: `arsiv/` klasöründeki yazılar. Hesap örneği: `arac/ornek_hesap/`.
- Haber sitelerinden 15 kelimeden uzun alıntı yok; fotoğraf yok (yalnız kendi grafiklerimiz).
- Hakem sürecindeki makalelerden, dergi adlarından, yazar adlarından söz etme.
- Bir gün uygun konu ya da güvenilir veri bulunamazsa o gün yazı gönderme; yanlış yazı göndermekten iyidir.
- Tarama listesine (`arac/tarama_kaynaklar.json`) hesap eklerken önce hesabın gerçekten var olduğunu doğrula:
  Bluesky'de `app.bsky.actor.getProfile`, X'te sayfa başlığında `(@ad)` görünmeli. Uydurma ya da tahmini hesap adı yazma.
  Yazılarda sosyal medya hesaplarından ve kişilerden ad vererek söz etme; kurumlar adıyla anılabilir.
