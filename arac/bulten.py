"""GOMD Okyanus Gündemi haftalık bülteni: son 7 günün yazılarından iki sütunlu, arkalı önlü tek yaprak (A4) TR ve EN PDF üretir.

Kullanım:  python3 arac/bulten.py [YYYY-AA-GG]      (verilmezse bugün; bülten o gün dahil son 7 günü kapsar)
Çıktı:     bulten/<tarih>/  bulten.json, gomd-bulten-<tarih>-tr.pdf, -en.pdf, onizleme-tr.jpg, onizleme-en.jpg, k-<yazı>.jpg
           bulten/index.json  (sunucu yalnız bu dosyadaki sayıları, sha256 denetimiyle çeker)
Metinler yazıların kendi başlık ve özetidir; bu araç yeni metin ya da sayı üretmez.
Gerekenler: playwright (chromium), pillow, segno, pypdf; yazı tipleri Crimson Text ve Fira Sans.
"""
import base64, datetime as dt, hashlib, html, io, json, re, sys
from pathlib import Path
import segno
from PIL import Image
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

KOK = Path(__file__).resolve().parent.parent
SITE = 'https://gomd.pirireis.edu.tr/'
AY = {'tr': 'Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık'.split(),
      'en': 'January February March April May June July August September October November December'.split()}
T = {'tr': dict(ad='Okyanus Gündemi', alt='Haftalık bülten', sayi='Sayı', ozet='Haftanın özeti', baslik='Özette neler var', oku='Analizin tamamı', not_='Bu bültendeki başlık ve sayılar GOMD analizlerinden alınmıştır; kaynaklar ve yöntem her analizin sayfasındadır.',
                abone='Bülten her hafta e-postanıza gelsin', abone2='Ücretsizdir; dilediğiniz an tek tıkla ayrılırsınız.', adres='Abone olun ve eski sayıları okuyun', hak='Global Ocean & Maritime Data Governance Platform', kurum='Piri Reis Üniversitesi', destek='Çevre Yönetimi Genel Müdürlüğü', sayfa='Arka yüzde devam ediyor', hepsi='Bütün analizler'),
     'en': dict(ad='Ocean Brief', alt='Weekly bulletin', sayi='Issue', ozet='The week in brief', baslik='In the weekly summary', oku='Full analysis', not_='Headlines and figures in this bulletin come from GOMD analyses; sources and methods are on each analysis page.',
                abone='Get the bulletin by email every week', abone2='It is free, and you can unsubscribe at any time with one click.', adres='Subscribe and read past issues', hak='Global Ocean & Maritime Data Governance Platform', kurum='Piri Reis University', destek='Directorate General of Environmental Management', sayfa='Continued overleaf', hepsi='All analyses')}
OZET_RE = re.compile(r'haftanin-deniz-gundemi$')
ATLA_RE = re.compile(r'ayrıntılı yazdık|söyleyemiyoruz|covered in detail|cannot say', re.I)
e = lambda s: html.escape(str(s), quote=True)


def aralik(a, b, l):
    A, B = AY[l][a.month - 1], AY[l][b.month - 1]
    if a.year != b.year: return f'{a.day} {A} {a.year} – {b.day} {B} {b.year}'
    if a.month != b.month: return f'{a.day} {A} – {b.day} {B} {b.year}'
    return f'{a.day}–{b.day} {B} {b.year}'


def yazilar(a, b):
    L = []
    for f in (KOK / 'arsiv').glob('*.json'):
        d = json.loads(f.read_text(encoding='utf-8'))
        if a.isoformat() <= d['date'] <= b.isoformat(): L.append(d)
    L.sort(key=lambda d: (OZET_RE.search(d['id']) is None, -dt.date.fromisoformat(d['date']).toordinal(), d.get('sira', 50), d['id']))
    return L


def kucuk(d, hedef, en=640):
    yol = KOK / d.get('image', '').replace('gundem_veri/', '')
    if not d.get('image') or not yol.is_file(): return None
    im = Image.open(yol).convert('RGB'); w, h = im.size
    H = round(w * 9 / 16)
    if H < h: im = im.crop((0, (h - H) // 2, w, (h - H) // 2 + H))
    im = im.resize((en, en * 9 // 16), Image.LANCZOS)
    im.save(hedef, 'JPEG', quality=82, optimize=True, progressive=True); return hedef.name


def b64(p): return base64.b64encode(Path(p).read_bytes()).decode()


CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:'Fira Sans',Arial,sans-serif;color:#14202b;background:#fff}
a{color:inherit;text-decoration:none}
.s{width:210mm;height:297mm;padding:11mm 12mm 9mm;display:flex;flex-direction:column;overflow:hidden;page-break-after:always;position:relative}
.s:last-child{page-break-after:auto}
.m{display:flex;align-items:center;gap:4.5mm;border-bottom:.8mm solid #0b4f6c;padding-bottom:3.5mm}
.m img{width:17mm;height:17mm}
.m .a{flex:1}.m .a b{display:block;font:700 31pt/1 'Crimson Text',serif;letter-spacing:-.01em;color:#0b4f6c}
.m .a span{display:block;font-size:8.6pt;color:#4d5b66;margin-top:1.2mm}
.m .r{text-align:right;font-size:8.8pt;line-height:1.5;color:#4d5b66}.m .r b{color:#14202b;font-weight:600}
.m2{display:flex;justify-content:space-between;align-items:baseline;border-bottom:.5mm solid #0b4f6c;padding-bottom:1.6mm;font-size:8.6pt;color:#4d5b66}
.m2 b{font:700 13pt/1 'Crimson Text',serif;color:#0b4f6c}
.l{display:grid;grid-template-columns:1fr 1fr;gap:7mm;padding:4mm 0;border-bottom:.25mm solid #b9c3ca}
.l img{width:100%;display:block;aspect-ratio:16/9;object-fit:cover}
.l h1{font:700 19pt/1.08 'Crimson Text',serif;margin:.8mm 0 1.8mm;text-wrap:balance}
.l p{font-size:9pt;line-height:1.42}
.l h2{font-size:8.2pt;font-weight:600;color:#0b4f6c;margin:2.4mm 0 .8mm}
.l li{list-style:none;font-size:8.6pt;line-height:1.36;padding-left:3mm;position:relative}
.l li:before{content:'';position:absolute;left:0;top:1.45mm;width:1.3mm;height:1.3mm;background:#c2410c}
.k{font-size:7.8pt;font-weight:600;color:#c2410c}
.c{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;gap:7mm;padding-top:4mm;position:relative}
.c:before{content:'';position:absolute;left:50%;top:4mm;bottom:0;width:.25mm;background:#b9c3ca}
.c>div{display:flex;flex-direction:column;justify-content:space-between;min-height:0}
.i{display:block;padding-bottom:calc(var(--g)*1mm)}
.i+.i{border-top:.25mm solid #d6dde2;padding-top:calc(var(--g)*1mm)}
.i{display:flow-root}.i img{float:right;width:calc(var(--h)*1mm);aspect-ratio:16/9;object-fit:cover;margin:.6mm 0 1.6mm 3.5mm}.gs .i img{display:none}
.i h3{font:700 calc(var(--f)*1.42pt)/1.12 'Crimson Text',serif;margin:.5mm 0 1.1mm;text-wrap:pretty}
.i p{font-size:calc(var(--f)*.93pt);line-height:1.38}
.n{display:flex;gap:4mm;margin-top:1.5mm;clear:both}.n div{flex:1;font-size:7.4pt;line-height:1.28;color:#4d5b66}
.n b{display:block;font:700 13pt/1.05 'Crimson Text',serif;color:#0b4f6c}
.o{font-size:7.6pt;color:#0b4f6c;font-weight:600;margin-top:1.2mm;display:block;text-decoration:underline;text-underline-offset:.5mm}
.y{display:flex;gap:5mm;align-items:center;background:#0b4f6c;color:#fff;padding:4mm 5mm;margin-top:4mm}
.y svg{width:21mm;height:21mm;background:#fff;padding:1.2mm;flex:none}
.y b{display:block;font:700 15pt/1.1 'Crimson Text',serif}.y span{display:block;font-size:8.8pt;line-height:1.45;margin-top:1mm}
.y a{text-decoration:underline;text-underline-offset:.5mm;font-weight:600}
.f{display:flex;justify-content:space-between;gap:8mm;font-size:7.2pt;line-height:1.35;color:#4d5b66;padding-top:2.2mm}
"""


def sayfa(B, l, d, gorsel):
    t = T[l]; oz, dig = B['ozet'], B['diger']
    u = lambda i: f'{SITE}gundem.php?id={i}&lang={l}'
    img = lambda i: f'<img src="data:image/jpeg;base64,{b64(d / gorsel[i])}" alt="">' if gorsel.get(i) else ''
    def kart(x):
        y = x[l]; st = (x.get('card_' + l) or {}).get('stats') or []
        n = ''.join(f'<div><b>{e(a)}</b>{e(c)}</div>' for a, c in st[:2])
        return f'<a class="i" href="{e(u(x["id"]))}">{img(x["id"])}<span class="k">{e(y.get("kicker", ""))}</span><h3>{e(y["title"])}</h3><p>{e(y["dek"])}</p><div class="n">{n}</div><span class="o">{t["oku"]}</span></a>'
    lead = ''
    if oz:
        y = oz[l]; bs = [m for m in re.findall(r'^## (.+)$', y['body'], re.M) if not ATLA_RE.search(m)]
        li = ''.join(f'<li>{e(m)}</li>' for m in bs[:9])
        lead = f'<a class="l" href="{e(u(oz["id"]))}"><div>{img(oz["id"])}</div><div><span class="k">{t["ozet"]}</span><h1>{e(y["title"])}</h1><p>{e(y["dek"])}</p></div><div style="display:none"></div></a>' if not li else \
               f'<a class="l" href="{e(u(oz["id"]))}"><div>{img(oz["id"])}<div class="n">' + \
               ''.join(f'<div><b>{e(a)}</b>{e(c)}</div>' for a, c in ((oz.get("card_" + l) or {}).get("stats") or [])[:2]) + f'</div></div><div><span class="k">{t["ozet"]}</span><h1>{e(y["title"])}</h1><p>{e(y["dek"])}</p><h2>{t["baslik"]}</h2><ul>{li}</ul><span class="o">{t["oku"]}</span></div></a>'
    bl = f'{SITE}bulten.php?id={B["id"]}&lang={l}'
    q = io.BytesIO(); segno.make(bl, error='m').save(q, kind='svg', xmldecl=False, svgns=True, border=0, dark='#0b4f6c'); qr = q.getvalue().decode()
    qr = re.sub(r'width="(\d+)" height="(\d+)"', r'viewBox="0 0 \1 \2"', qr, count=1)
    return f"""<!doctype html><html lang="{l}"><head><meta charset="utf-8"><title>GOMD {t['ad']} – {t['sayi']} {B['no']}, {B['tarih'][l]}</title><style>{CSS}</style></head><body>
<section class="s" id="s1"><div class="m"><img src="data:image/png;base64,{b64(KOK / 'arac/gomd_logo.png')}" alt="GOMD"><div class="a"><b>GOMD {t['ad']}</b><span>{t['hak']}</span></div><div class="r"><b>{t['alt']}</b><br>{t['sayi']} {B['no']}<br>{B['tarih'][l]}</div></div>
{lead}<div class="c"><div></div><div></div></div><div class="f"><span>{t['kurum']} · {t['destek']} · <a href="{SITE}?lang={l}">gomd.pirireis.edu.tr</a></span><span>{t['sayfa']}</span></div></section>
<section class="s" id="s2"><div class="m2"><b>GOMD {t['ad']}</b><span>{t['sayi']} {B['no']} · {B['tarih'][l]}</span></div>
<div class="c"><div></div><div></div></div>
<div class="y">{qr}<div><b>{t['abone']}</b><span>{t['abone2']}<br><a href="{e(bl)}">{t['adres']}: gomd.pirireis.edu.tr/bulten.php</a></span></div></div>
<div class="f"><span>{t['not_']}</span><span style="white-space:nowrap">{t['kurum']}</span></div></section>
<div id="h" hidden>{''.join(kart(x) for x in dig)}</div>
<script>
// Yazılar sırayla iki yüze, her yüzde iki sütuna dağıtılır; sığan en büyük yazı boyu ve görsel yüksekliği seçilir.
window.yerlestir=()=>{{const K=[...document.querySelectorAll('.i')],n=K.length,C=[...document.querySelectorAll('.c>div')],R=document.documentElement.style,N=C.length;
 const koy=y=>{{C.forEach(c=>c.replaceChildren());let j=0;y.forEach((a,i)=>{{for(let q=0;q<a;q++)C[i].append(K[j++])}})}};
 const bol=[];const f=(i,k,y)=>{{if(i===N-1){{bol.push([...y,k]);return}}for(let a=0;a<=k;a++)f(i+1,k-a,[...y,a])}};f(0,n,[]);
 const ok=()=>C.every(c=>{{const b=c.parentElement.getBoundingClientRect().bottom+.5;return !c.lastElementChild||(c.scrollHeight<=c.clientHeight+1&&c.lastElementChild.getBoundingClientRect().bottom<=b)}});
 const doluluk=()=>C.map(c=>[...c.children].reduce((s,x)=>s+x.getBoundingClientRect().height,0)/Math.max(1,c.clientHeight));
 let iyi=null;
 for(const F of [11.4,11,10.6,10.2,9.8,9.4,9,8.6,8.2])for(const H of [40,36,32,28,24,0]){{R.setProperty('--f',F);R.setProperty('--h',H);R.setProperty('--g',2.6);document.body.classList.toggle('gs',H===0);
   for(const y of bol){{if(y.some(a=>a===0)&&n>=N)continue;if(Math.max(...y)-Math.min(...y)>2)continue;koy(y);if(!ok())continue;const d=doluluk(),p=Math.min(...d),m=p+F*.045+H*.006-(H===0?.1:0);if(!iyi||m>iyi.m)iyi={{F,H,y,p,d,m}}}}}}
 if(!iyi)return null;R.setProperty('--f',iyi.F);R.setProperty('--h',iyi.H);document.body.classList.toggle('gs',iyi.H===0);koy(iyi.y);return iyi}};
</script></body></html>"""


def main():
    b = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else (dt.datetime.utcnow() + dt.timedelta(hours=3)).date()
    a = b - dt.timedelta(days=6)
    Y = yazilar(a, b)
    if len(Y) < 3: sys.exit(f'HATA: {a} – {b} arasında yalnız {len(Y)} yazı var; bülten üretilmedi.')
    idx_f = KOK / 'bulten/index.json'; idx = json.loads(idx_f.read_text()) if idx_f.is_file() else {'issues': []}
    var = {x['id']: x for x in idx['issues']}; kid = b.isoformat()
    no = var[kid]['no'] if kid in var else max([x['no'] for x in idx['issues']] or [0]) + 1
    d = KOK / 'bulten' / kid; d.mkdir(parents=True, exist_ok=True)
    for f in d.iterdir(): f.unlink()
    g = {x['id']: kucuk(x, d / f"k-{x['id']}.jpg") for x in Y}
    oz = next((x for x in Y if OZET_RE.search(x['id'])), None)
    B = {'id': kid, 'no': no, 'ozet': oz, 'diger': [x for x in Y if x is not oz], 'tarih': {l: aralik(a, b, l) for l in ('tr', 'en')}}
    with sync_playwright() as p:
        br = p.chromium.launch()
        for l in ('tr', 'en'):
            pg = br.new_page(viewport={'width': 794, 'height': 1123}); pg.emulate_media(media='print')
            pg.set_content(sayfa(B, l, d, g)); pg.wait_for_function('document.fonts.ready.then(()=>1)')
            r = pg.evaluate('yerlestir()')
            if not r: sys.exit(f'HATA: {l} bülteni iki yüze sığmadı ({len(Y)} yazı).')
            pdf = d / f'gomd-bulten-{kid}-{l}.pdf'; pg.pdf(path=str(pdf), prefer_css_page_size=True, print_background=True)
            n = len(PdfReader(str(pdf)).pages); assert n == 2, f'{l}: {n} sayfa'
            Image.open(io.BytesIO(pg.locator('#s1').screenshot())).convert('RGB').resize((595, 842), Image.LANCZOS).save(d / f'onizleme-{l}.jpg', 'JPEG', quality=84, optimize=True)
            print(l, 'yazı boyu', r['F'], 'görsel', r['H'], 'dağılım', r['y'], 'doluluk', [round(x, 2) for x in r['d']], pdf.stat().st_size // 1024, 'KB')
        br.close()
    kisa = lambda x: {'id': x['id'], 'date': x['date'], 'img': g[x['id']], **{l: {'kicker': x[l].get('kicker', ''), 'title': x[l]['title'], 'dek': x[l]['dek'], 'stats': ((x.get('card_' + l) or {}).get('stats') or [])[:2]} for l in ('tr', 'en')}}
    (d / 'bulten.json').write_text(json.dumps({'schema': 1, 'id': kid, 'no': no, 'from': a.isoformat(), 'to': kid, 'range_tr': B['tarih']['tr'], 'range_en': B['tarih']['en'], 'ozet_id': oz['id'] if oz else None, 'items': [kisa(x) for x in Y]}, ensure_ascii=False, indent=1), encoding='utf-8')
    var[kid] = {'id': kid, 'no': no, 'files': {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(d.iterdir())}}
    idx_f.write_text(json.dumps({'issues': sorted(var.values(), key=lambda x: x['id'], reverse=True)}, ensure_ascii=False, indent=1), encoding='utf-8')
    print('TAMAM', kid, 'sayı', no, len(Y), 'yazı')


main()
