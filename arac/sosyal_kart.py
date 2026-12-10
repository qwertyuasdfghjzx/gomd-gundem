"""Okyanus gündemi sosyal medya kartı: başlık, iki çarpıcı sayı ve yazının ilk grafiğinden küçük bir çizim.

Kullanım:
  python3 sosyal_kart.py <yazi.json> <cikis_klasoru>
Yazı JSON'unda "card_tr" ve "card_en" alanları gerekir:
  {"headline": "...", "stats": [["+0,81 °C", "küresel okyanus"], ["+0,10 °C", "Grönland'ın güneyi"]],
   "note": "1870–1899'dan 2016–2025'e ısınma", "chart": "<grafik id>"}
Çıktı: og-tr.jpg, og-en.jpg (1200x627, bağlantı önizlemesi) ve post-tr.jpg, post-en.jpg (1080x1350, görselli gönderi).
"""
import json, sys, textwrap
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

for d in ('/usr/share/fonts/truetype/google-fonts/ofl/crimsontext', '/usr/share/fonts/truetype/google-fonts/ofl/firasans'):
    for f in fm.findSystemFonts(d):
        fm.fontManager.addfont(f)
SERIF, SANS = 'Crimson Text', 'Fira Sans'
INK, MUTE, HI, BLUE, BG, RULE = '#14202b', '#5b6873', '#c2410c', '#0b4f6c', '#f7f4ee', '#d8d2c6'

d = json.load(open(sys.argv[1], encoding='utf-8')); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)


def seri(c):
    x = [str(v) for v in c['x']]
    ys = [np.array([np.nan if v is None else v for v in s['data']], float) for s in c['series']]
    return x, ys, [s.get('color', BLUE) for s in c['series']]


def ciz(ax, c, kalin):
    x, ys, cols = seri(c)
    t = np.arange(len(x))
    if c['type'] == 'bar':
        y = ys[0]
        ax.bar(t, y, color=[HI if v < 0 else BLUE for v in np.nan_to_num(y)], width=.85)
    else:
        for y, col in zip(ys, cols):
            ax.plot(t, y, color=col, lw=kalin)
    hep = np.concatenate([y[~np.isnan(y)] for y in ys]) if ys else np.array([0.0])
    if hep.size and hep.min() < 0 < hep.max():
        ax.axhline(0, color=RULE, lw=1)
    import re
    yy = [(re.search(r'(1[89]|20)\d\d', v) or [None])[0] for v in x]
    yil, gor = [], set()
    for i, v in enumerate(yy):
        if v and v not in gor:
            gor.add(v)
            if int(v) % 25 == 0:
                yil.append(i)
    if len(yil) < 2:
        yil = [0, len(x) - 1]
    ax.set_xticks(yil); ax.set_xticklabels([yy[i] or x[i][:10] for i in yil])
    for k in ('top', 'right', 'left'):
        ax.spines[k].set_visible(False)
    ax.spines['bottom'].set_color(RULE); ax.tick_params(length=0, colors=MUTE, labelsize=13); ax.set_yticks([])
    ax.set_facecolor(BG)


def kart(lang, w, h, ad):
    k = d.get('card_' + lang)
    if not k:
        return
    c = next(x for x in d['charts'] if x['id'] == k['chart'])
    f = plt.figure(figsize=(w / 100, h / 100), dpi=100); f.patch.set_facecolor(BG)
    dikey = h > w
    mx = 0.06
    f.text(mx, 0.94 if not dikey else 0.955, ('OKYANUS GÜNDEMİ' if lang == 'tr' else 'OCEAN BRIEF'),
           color=HI, fontsize=15 if not dikey else 19, fontweight='bold', family=SANS, va='top')
    sar = 30 if not dikey else 26
    bas = textwrap.fill(k['headline'].replace("'", '\u2019'), sar)
    satir = bas.count('\n') + 1
    if not dikey and satir > 3:
        bas = textwrap.fill(k['headline'].replace("'", '\u2019'), 38); satir = bas.count('\n') + 1
    fs = (36 if satir <= 3 else 30) if not dikey else (44 if satir <= 4 else 38)
    f.text(mx, 0.87 if not dikey else 0.915, bas, color=INK, fontsize=fs, family=SERIF, fontweight='bold',
           va='top', linespacing=1.02)
    st = k['stats']
    if not dikey:
        y0 = 0.37
        uz = max(len(v) for v, _ in st)
        fsv = 44 if uz <= 8 else (36 if uz <= 10 else 30)
        for i, (v, e) in enumerate(st):
            xx = mx + i * 0.22
            f.text(xx, y0, v, color=[HI, BLUE][i % 2], fontsize=fsv, family=SERIF, fontweight='bold', va='bottom')
            f.text(xx, y0 - 0.02, textwrap.fill(e.replace("'", '\u2019'), 22), color=MUTE, fontsize=15, family=SANS, va='top')
        ax = f.add_axes([0.53, 0.2, 0.42, 0.36])
    else:
        y0 = 0.50
        for i, (v, e) in enumerate(st):
            xx = mx + i * 0.46
            f.text(xx, y0, v, color=[HI, BLUE][i % 2], fontsize=60, family=SERIF, fontweight='bold', va='bottom')
            f.text(xx, y0 - 0.012, textwrap.fill(e.replace("'", '\u2019'), 22), color=MUTE, fontsize=21, family=SANS, va='top')
        ax = f.add_axes([mx, 0.2, 1 - 2 * mx, 0.2])
    ciz(ax, c, 2.2 if not dikey else 2.6)
    f.text(mx, 0.11 if not dikey else 0.14, textwrap.fill(k.get('note', ''), 200 if not dikey else 80), color=MUTE, fontsize=14 if not dikey else 19, family=SANS, va='top')
    f.add_artist(plt.Line2D([mx, 1 - mx], [0.07 if not dikey else 0.065] * 2, color=RULE, lw=1, transform=f.transFigure))
    f.text(mx, 0.045 if not dikey else 0.04, ('Okyanus Veri Platformu · Piri Reis Üniversitesi' if lang == 'tr' else 'Ocean Data Platform · Piri Reis University'),
           color=MUTE, fontsize=13 if not dikey else 18, family=SANS, va='center')
    # GOMD logosu ve adi, sag ust kose
    logo = plt.imread(str(Path(__file__).resolve().parent / 'gomd_logo.png'))
    boy = 0.085 if not dikey else 0.075
    lx = f.add_axes([1 - mx - boy * h / w, (0.965 if not dikey else 0.975) - boy, boy * h / w, boy]); lx.imshow(logo); lx.axis('off')
    f.text(1 - mx - boy * h / w - 0.008, (0.965 if not dikey else 0.975) - boy / 2, 'GOMD', color=INK, fontsize=22 if not dikey else 28,
           family=SANS, fontweight='bold', va='center', ha='right')
    f.text(1 - mx, 0.045 if not dikey else 0.04, 'gomd.pirireis.edu.tr', color=BLUE, fontsize=13 if not dikey else 18, family=SANS,
           fontweight='bold', va='center', ha='right')
    p = out / f'{ad}-{lang}.jpg'
    f.savefig(p, format='jpg', facecolor=BG, pil_kwargs={'quality': 88, 'optimize': True, 'progressive': True})
    plt.close(f); print(p, p.stat().st_size)


for lang in ('tr', 'en'):
    kart(lang, 1200, 627, 'og')
    kart(lang, 1080, 1350, 'post')
