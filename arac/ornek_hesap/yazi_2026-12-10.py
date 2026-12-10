import json, sys
r = json.load(open(sys.argv[1])); OUT = sys.argv[2]
ID = '2026-12-10-atlantik-isinma-deligi'; yy = list(range(1870, 2027))
i0 = 1900 - 1870
x = [str(y) for y in yy[i0:]]
x[-1] = '2026*'
c1 = {'id': 'isinma_deligi', 'type': 'line', 'x': x, 'unit': '°C',
 'title_tr': 'Küresel okyanus ile Kuzey Atlantik alt kutup bölgesinin yıllık deniz yüzeyi sıcaklığı anomalisi, 1900–2026',
 'title_en': 'Annual sea surface temperature anomaly: global ocean and the subpolar North Atlantic, 1900–2026',
 'y_tr': '°C, 1991–2020 ortalamasına göre', 'y_en': '°C relative to the 1991–2020 mean',
 'series': [
  {'name_tr': 'Küresel okyanus (60°G–60°K)', 'name_en': 'Global ocean (60°S–60°N)', 'data': r['glob'][i0:], 'color': '#c2410c'},
  {'name_tr': 'Kuzey Atlantik alt kutup bölgesi (46–61°K, 54–20°B)', 'name_en': 'Subpolar North Atlantic (46–61°N, 54–20°W)', 'data': r['spg'][i0:], 'color': '#0b4f6c'}],
 'source_tr': 'NOAA ERSST v5; bölge ortalamaları ve anomaliler GOMD tarafından hesaplandı. *2026: Ocak–Kasım.',
 'source_en': 'NOAA ERSST v5; regional means and anomalies computed by GOMD. *2026: January–November.',
 'link': 'dataset.php?dataset=open&indicator=ersst5_sst_anomaly_1991_2020&entity=ERSST5_GLOBAL'}
c2 = {'id': 'amoc_iz', 'type': 'bar', 'x': x, 'unit': '°C',
 'title_tr': 'AMOC’un sıcaklık izi: alt kutup Kuzey Atlantik ile küresel okyanus arasındaki fark, 1900–2026',
 'title_en': 'The AMOC temperature fingerprint: subpolar North Atlantic minus global ocean, 1900–2026',
 'y_tr': '°C, 1870–1899 farkına göre', 'y_en': '°C relative to the 1870–1899 difference',
 'series': [{'name_tr': 'Alt kutup Atlantik eksi küresel okyanus', 'name_en': 'Subpolar Atlantic minus global ocean', 'data': r['idx'][i0:], 'color': '#0b4f6c'}],
 'source_tr': 'NOAA ERSST v5; GOMD hesabı. Yöntem Caesar ve arkadaşlarının (2018) sıcaklık parmak izine benzer, kutu sınırları yaklaşıktır. *2026: Ocak–Kasım.',
 'source_en': 'NOAA ERSST v5; GOMD calculation. The method follows the temperature fingerprint of Caesar et al. (2018); box limits are approximate. *2026: January–November.',
 'link': 'dataset.php?dataset=open&indicator=ersst5_sst_anomaly_1991_2020&entity=ERSST5_GLOBAL'}
tr_body = """Atlantik’in büyük okyanus akıntı sistemi AMOC (Atlantik Meridyenel Devrik Dolaşımı) yavaşlarsa Avrupa donar mı? 9 Aralık’ta *Nature*’da yayımlanan bir çalışmanın cevabı: bu yüzyılda büyük olasılıkla hayır. ETH Zürih ve Hamburg Üniversitesi’nden araştırmacılar, 2015–2100 arası onlarca iklim simülasyonunu incelediler. Bulgularına göre insan kaynaklı ısınma, zayıflayan AMOC’un getireceği soğumadan daha güçlü kalıyor. Sanayi öncesinin altına inmek için İrlanda’da akıntının yaklaşık %35–50, Büyük Britanya ve İzlanda’da %40–70 zayıflaması gerekiyor. Avrupa’nın büyük bölümünde ise bu ancak küresel ısınma 2 °C civarında tutulur ve AMOC %75 zayıflarsa oluyor.

Model sonuçları geleceği anlatıyor. Okyanusun bugüne kadar ne yaptığını ise ölçümler gösteriyor. GOMD’daki NOAA ERSST v5 verisiyle Kuzey Atlantik’in alt kutup bölgesine baktık.

## Isınmanın atladığı bölge

{{chart:isinma_deligi}}

1870–1899 ortalamasından son on yıla (2016–2025) küresel okyanus yüzeyi **0,81 °C** ısındı. Grönland’ın güneyindeki alt kutup Atlantik ise yalnızca **0,10 °C** ısındı. Bu bölge iklimbilimde “ısınma deliği” ya da “soğuk leke” diye anılıyor. Atlantik’in kuzeye taşıdığı sıcak su azaldığında ilk burada serinlik görülür. Bu yüzden bölgenin küresel ortalamadan ne kadar geri kaldığı, AMOC’un uzun dönemli gücü için dolaylı bir ölçü olarak kullanılıyor.

Ocak–Kasım 2026’da küresel okyanus, 1991–2020 ortalamasının **0,60 °C** üzerinde. Bu, ERSST’nin 1870’ten bu yana kaydettiği en yüksek yıllık değer. Aynı dönemde alt kutup Atlantik yalnızca **0,25 °C** üzerinde.

## Parmak izi: uzun düşüş, son yıllarda dalgalanma

{{chart:amoc_iz}}

İkinci grafik iki bölge arasındaki farkı gösteriyor. 1900–2025 arasında fark yüzyılda **0,6 °C** azaldı: alt kutup Atlantik küresel okyanusun gerisinde kaldı. En düşük değer **2015**’te: −1,67 °C. O yıl bölge 1991–2020 ortalamasının 0,79 °C altındaydı. Bunu 1990–1992 izliyor. 1980’den bu yana ise eğilim ters yönde: yüzyıl hızıyla +0,8 °C. 2026’da fark yeniden açılıyor (−0,97 °C).

Bu iki gözlem, *Nature* çalışmasıyla çelişmiyor. Alt kutup Atlantik bir yüzyıldır geride kalıyor, ama bu geride kalış Avrupa kıyılarını soğutmaya yetmiyor. İrlanda ve Britanya kıyısındaki kutuda (48–60°K, 15–2°B) son on yılın ortalaması, 1870–1899’a göre **0,79 °C** daha sıcak. Bu, küresel ısınmayla neredeyse aynı. 2025, bu kutunun kayıtlı en sıcak yılı. Ocak–Kasım 2026 ikinci sırada.

## Neyi söyleyemiyoruz

Yüzey sıcaklığındaki fark, AMOC’un doğrudan ölçümü değil. Akıntıyı doğrudan ölçen RAPID dizisi 2004’ten bu yana veri veriyor, ama yüzyıllık bir dizi yok. Sıcaklık farkını rüzgârlar, aerosoller ve doğal dalgalanmalar da etkiliyor; 2015’teki çukurun bir kısmı o kışın şiddetli rüzgârlarına bağlanıyor. Kutu sınırlarımız yaklaşık. Grafikteki eğilimler de nedensellik değil, betimleme. Çalışma da yalnız ortalama sıcaklığa bakıyor: aşırı hava olaylarını, yağışı, fırtına yollarını ve deniz seviyesini kapsamıyor. Yazarların uyarısı da bu yönde: “derin dondurucu” olmaması, riskin ortadan kalktığı anlamına gelmiyor."""
en_body = """Would Europe freeze if the Atlantic Meridional Overturning Circulation (AMOC) slowed? A study published in *Nature* on 9 December says probably not this century. Researchers from ETH Zurich and the University of Hamburg analysed dozens of climate simulations for 2015–2100. Human-caused warming dominates the cooling a weaker AMOC would bring. For temperatures to fall below pre-industrial levels, the circulation would need to weaken by about 35–50% for Ireland and 40–70% for Great Britain and Iceland. For much of Europe this happens only if global warming is held near 2 °C and the AMOC weakens by about 75%.

Models describe the future. Observations show what the ocean has done so far. We used the NOAA ERSST v5 data in GOMD to look at the subpolar North Atlantic.

## The region warming skipped

{{chart:isinma_deligi}}

Between 1870–1899 and the last decade (2016–2025) the global ocean surface warmed by **0.81 °C**. The subpolar Atlantic south of Greenland warmed by only **0.10 °C**. Climate scientists call it the “warming hole” or “cold blob”. When the Atlantic carries less warm water north, this is where it shows first, so the region’s lag behind the global mean is used as an indirect gauge of long-run AMOC strength.

From January to November 2026 the global ocean ran **0.60 °C** above its 1991–2020 mean, the highest annual value in ERSST since 1870. The subpolar Atlantic ran only **0.25 °C** above.

## The fingerprint: long decline, recent swings

{{chart:amoc_iz}}

The second chart shows the difference between the two regions. From 1900 to 2025 it fell by **0.6 °C** per century: the subpolar Atlantic fell behind the global ocean. The lowest value came in **2015**, at −1.67 °C, when the region was 0.79 °C below its 1991–2020 mean; 1990–1992 follow. Since 1980 the trend has reversed, at +0.8 °C per century. In 2026 the gap is widening again (−0.97 °C).

These observations do not contradict the *Nature* study. The subpolar Atlantic has lagged for a century, but the lag has not cooled Europe’s coasts. In a box off Ireland and Britain (48–60°N, 15–2°W) the last decade was **0.79 °C** warmer than 1870–1899, almost exactly the global warming. 2025 was that box’s warmest year on record; January–November 2026 ranks second.

## What we cannot say

A surface temperature difference is not a direct measurement of the AMOC. The RAPID array has measured the circulation directly since 2004, but there is no century-long record. Winds, aerosols and natural variability also move the difference; part of the 2015 low is attributed to that winter’s strong winds. Our boxes are approximate, and the trends in the charts describe, they do not establish cause. The study also covers only average temperature, not extremes, rainfall, storm tracks or sea level. As its authors warn, no deep freeze does not mean no risk."""
d = {'id': ID, 'date': '2026-12-10', 'schema': 1, 'sira': 1,
 'tr': {'kicker': 'İklim', 'title': 'Atlantik akıntısı yavaşlarsa Avrupa donar mı? Ölçümler ne diyor',
        'dek': 'Yeni bir Nature çalışması, AMOC zayıflasa da bu yüzyılda ısınmanın baskın kalacağını söylüyor. ERSST verisi, Grönland’ın güneyindeki alt kutup Atlantik’in bir yüzyıldır ısınmanın gerisinde kaldığını, Avrupa kıyılarının ise kalmadığını gösteriyor.',
        'body': tr_body},
 'en': {'kicker': 'Climate', 'title': 'Would a slower Atlantic current freeze Europe? What the measurements say',
        'dek': 'A new Nature study finds warming will dominate this century even if the AMOC weakens. ERSST data show the subpolar Atlantic south of Greenland has lagged a century of warming, while Europe’s coasts have not.',
        'body': en_body},
 'charts': [c1, c2],
 'news': [
  {'date': '2026-12-09', 'source': 'Nature', 'url': 'https://www.nature.com/articles/s41586-026-11361-2',
   'title_tr': 'AMOC zayıflaması ve Avrupa’nın soğuma riski (Nature)', 'title_en': 'AMOC weakening and Europe’s cooling risk (Nature)',
   'sum_tr': '2015–2100 simülasyonları: ısınma, AMOC kaynaklı soğumadan baskın.', 'sum_en': 'Simulations for 2015–2100: warming dominates AMOC-driven cooling.', 'kicker_tr': 'Çalışma', 'kicker_en': 'Study'},
  {'date': '2026-12-09', 'source': 'CP24 / CNN', 'url': 'https://cp24.com/news/world/2026/12/09/ocean-current-collapse-wont-plunge-parts-of-the-planet-into-a-deep-freeze-new-study-suggests-at-least-not-yet',
   'title_tr': 'Okyanus akıntısının çökmesi derin donma getirmeyecek', 'title_en': 'Ocean current collapse won’t plunge parts of the planet into a deep freeze',
   'sum_tr': 'İrlanda için %35–50, Britanya ve İzlanda için %40–70 zayıflama eşiği.', 'sum_en': 'Thresholds: 35–50% weakening for Ireland, 40–70% for Britain and Iceland.', 'kicker_tr': 'Haber', 'kicker_en': 'News'}],
 'data_note_tr': 'Grafikler NOAA ERSST v5 aylık verisinden (son ay Kasım 2026) GOMD tarafından 10 Aralık 2026’da hesaplandı. Kaynakça’daki çalışma, bu analizin çıkış noktasıdır.',
 'data_note_en': 'Charts computed by GOMD on 10 December 2026 from NOAA ERSST v5 monthly data (latest month November 2026). The study in the references is the starting point of this analysis.',
 'image': f'gundem_veri/img/{ID}/kapak.webp'}
json.dump(d, open(f'{OUT}/{ID}.json', 'w'), ensure_ascii=False, indent=1)
print(ID)
