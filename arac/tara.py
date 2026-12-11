#!/usr/bin/env python3
"""Günlük geniş tarama: haber (Google News RSS, TR/EN/diğer), RSS akışları, Bluesky (anahtar kelime + izlenen hesaplar).
Kullanım: python3 arac/tara.py [arac/tarama_kaynaklar.json] > tarama/<tarih>.md
Çıktı: güncellik ve etkiye göre sıralı aday havuzu, sosyal medyada öne çıkanlar, aykırı sesler, son 14 günle çakışma uyarısı.
Yalnız standart kütüphane. Bir kaynak hata verirse atlanır ve raporun sonunda listelenir."""
import json, sys, re, math, time, glob, html, urllib.request, urllib.parse, email.utils, datetime as dt
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
CFG = json.load(open(sys.argv[1] if len(sys.argv) > 1 else KOK / 'arac/tarama_kaynaklar.json'))
SIMDI = dt.datetime.now(dt.timezone.utc)
PENCERE = dt.timedelta(hours=CFG.get('pencere_saat', 48))
UA = {'User-Agent': 'Mozilla/5.0 (GOMD gundem taramasi)'}
HATALAR = []

def al(url, t=25):
    for deneme in range(2):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t).read()
        except Exception as e:
            if deneme: HATALAR.append(f'{url[:90]} → {e}')
            time.sleep(1.5)
    return None

def zaman(s):
    try:
        d = email.utils.parsedate_to_datetime(s)
    except Exception:
        try: d = dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
        except Exception: return None
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)

def alan(url):
    return re.sub(r'^www\.', '', urllib.parse.urlparse(url).netloc.lower())

# ---------- haber ----------
def gnews(q, hl='en-US', gl='US', ceid='US:en'):
    u = 'https://news.google.com/rss/search?' + urllib.parse.urlencode({'q': f'{q} when:2d', 'hl': hl, 'gl': gl, 'ceid': ceid})
    return rss(u, etiket=f'GN:{q}')

def rss(u, etiket=None):
    b = al(u); out = []
    if not b: return out
    try: kok = ET.fromstring(b)
    except Exception as e: HATALAR.append(f'{u[:90]} → XML {e}'); return out
    for it in kok.iter('item'):
        g = lambda k: (it.findtext(k) or '').strip()
        z = zaman(g('pubDate'))
        if not z or SIMDI - z > PENCERE: continue
        src = it.find('source')
        kaynak = src.text.strip() if src is not None and src.text else alan(g('link'))
        kaynak_url = src.get('url', '') if src is not None else g('link')
        baslik = html.unescape(re.sub(r'\s+-\s+' + re.escape(kaynak) + r'$', '', g('title')))
        out.append({'tur': 'haber', 'baslik': baslik, 'url': g('link'), 'kaynak': kaynak, 'alan': alan(kaynak_url or g('link')),
                    'zaman': z, 'sorgu': etiket or alan(u), 'etkilesim': 0})
    return out

# ---------- Bluesky ----------
BS = 'https://api.bsky.app/xrpc/'
def bsky_post(p, etiket):
    r = p.get('record', {}); z = zaman(r.get('createdAt', ''))
    if not z or SIMDI - z > PENCERE: return None
    a = p['author']; rk = p['uri'].split('/')[-1]
    link = ''
    emb = (p.get('embed') or {}).get('external') or {}
    if emb.get('uri'): link = emb['uri']
    return {'tur': 'bluesky', 'baslik': re.sub(r'\s+', ' ', r.get('text', ''))[:280], 'url': f"https://bsky.app/profile/{a['handle']}/post/{rk}",
            'kaynak': '@' + a['handle'], 'alan': alan(link) if link else 'bsky.app', 'dis_baglanti': link, 'zaman': z, 'sorgu': etiket,
            'etkilesim': p.get('likeCount', 0) + 2 * p.get('repostCount', 0) + 2 * p.get('quoteCount', 0) + p.get('replyCount', 0)}

def bsky_ara(q):
    since = (SIMDI - PENCERE).strftime('%Y-%m-%dT%H:%M:%SZ')
    b = al(BS + 'app.bsky.feed.searchPosts?' + urllib.parse.urlencode({'q': q, 'sort': 'top', 'since': since, 'limit': 50}))
    if not b: return []
    return [x for x in (bsky_post(p, f'BS:{q}') for p in json.loads(b).get('posts', [])) if x]

def bsky_hesap(h, grup):
    b = al(BS + 'app.bsky.feed.getAuthorFeed?' + urllib.parse.urlencode({'actor': h, 'limit': 30, 'filter': 'posts_no_replies'}))
    if not b: return []
    out = []
    for f in json.loads(b).get('feed', []):
        if f.get('reason'): continue  # yeniden paylaşımları atla
        x = bsky_post(f['post'], f'hesap:{grup}')
        if x: x['grup'] = grup; out.append(x)
    return out

# ---------- kümeleme ----------
DUR = set('''a an the of to in on for and or with by at from as is are was were be been it its this that these those new says said over after into
about than more most up out how why what will can could may might not no but has have had their they we you he she his her our your
bir ve ile için bu da de ki mi ne olarak daha çok en gibi kadar sonra önce olan oldu var yok ise ama hem şu o'''.split())
def kelimeler(s):
    return {w for w in re.findall(r'[a-zçğıöşüâîûéèàáíóúñäß0-9]{3,}', s.lower()) if w not in DUR}

def kumele(ogeler):
    kumeler = []
    for o in sorted(ogeler, key=lambda x: x['zaman'], reverse=True):
        k = kelimeler(o['baslik'])
        if len(k) < 3: continue
        en, sk = None, 0
        for c in kumeler:
            ortak = len(k & c['k'])
            s = ortak / max(1, min(len(k), len(c['k'])))
            if ortak >= 3 and s > sk: en, sk = c, s
        if en and sk >= 0.45:
            en['ogeler'].append(o); en['k'] |= k
        else:
            kumeler.append({'k': set(k), 'ogeler': [o]})
    return kumeler

def puanla(c):
    og = c['ogeler']; haber = [o for o in og if o['tur'] == 'haber']
    kaynaklar = {o['kaynak'] for o in haber} | {o['kaynak'] for o in og if o['tur'] != 'haber'}
    sosyal = sum(o['etkilesim'] for o in og)
    yeni = max(o['zaman'] for o in og); saat = (SIMDI - yeni).total_seconds() / 3600
    resmi = any(any(o['alan'].endswith(r) for r in CFG['resmi_alanlar']) for o in og)
    guncellik = 1.0 if saat <= 24 else 0.6
    etki = math.log1p(len({o['kaynak'] for o in haber})) * 2 + math.log1p(sosyal) * 0.6
    c.update(puan=round(guncellik * (etki + (0.8 if resmi else 0)), 2), kaynak_sayisi=len(kaynaklar), sosyal=sosyal, saat=round(saat, 1), resmi=resmi)
    return c

KONU_I = re.compile('|'.join(CFG['konu_sozcukleri']['i']), re.I)
KONU_CS = re.compile('|'.join(CFG['konu_sozcukleri']['cs']))
def konuyla_ilgili(o):
    t = o['baslik'] + ' ' + o.get('dis_baglanti', '')
    return bool(KONU_I.search(t) or KONU_CS.search(t))

def aykiri_mi(o, aykiri_hesaplar):
    t = o['baslik'].lower()
    return o['kaynak'].lstrip('@') in aykiri_hesaplar or any(m in t for m in CFG['aykiri_isaretler'])

GENEL = kelimeler('ocean oceans sea seas marine warming climate record study scientists new data water waters global world deniz okyanus rekor '
                  'iklim sıcaklık temperature change year years million billion report says could warns')

def son14():
    out = []
    sinir = (SIMDI - dt.timedelta(days=14)).date().isoformat()
    for f in glob.glob(str(KOK / 'arsiv/*.json')):
        d = json.load(open(f))
        if d.get('date', '') >= sinir:
            out.append((d['id'], kelimeler(d['tr']['title'] + ' ' + d['en']['title'] + ' ' + d['en'].get('dek', ''))))
    return out

def main():
    isler = []
    with ThreadPoolExecutor(8) as ex:
        for q in CFG['haber_sorgulari_en']: isler.append(ex.submit(gnews, q))
        for q in CFG['haber_sorgulari_tr']: isler.append(ex.submit(gnews, q, 'tr', 'TR', 'TR:tr'))
        for d in CFG.get('haber_sorgulari_diger', []):
            isler.append(ex.submit(gnews, d['q'], d['hl'], d['gl'], f"{d['gl']}:{d['hl']}"))
        for u in CFG['rss']: isler.append(ex.submit(rss, u))
        for q in CFG['bluesky_sorgulari']: isler.append(ex.submit(bsky_ara, q))
        for grup, hs in CFG['bluesky_hesaplari'].items():
            for h in hs: isler.append(ex.submit(bsky_hesap, h, grup))
        ogeler = [o for i in isler for o in (i.result() or [])]
    # aynı adres bir kez
    tek = {}
    for o in ogeler: tek.setdefault(o['url'], o)
    ham = len(tek)
    ogeler = [o for o in tek.values() if konuyla_ilgili(o)]
    aykiri_h = set(CFG['bluesky_hesaplari'].get('aykiri', []))
    haber = [o for o in ogeler if o['tur'] == 'haber']
    sosyal = [o for o in ogeler if o['tur'] == 'bluesky']
    kumeler = sorted((puanla(c) for c in kumele(haber + [s for s in sosyal if s['etkilesim'] >= 20 or s.get('grup')])),
                     key=lambda c: -c['puan'])
    gecmis = son14()
    p = print
    p(f"# Tarama — {SIMDI.astimezone(dt.timezone(dt.timedelta(hours=3))).strftime('%Y-%m-%d %H:%M')} (İstanbul)\n")
    p(f"Pencere: son {int(PENCERE.total_seconds()//3600)} saat · {len(haber)} haber, {len(sosyal)} Bluesky gönderisi · {len(kumeler)} küme (konu süzgecinden önce {ham} öğe)\n")
    p("Puan = güncellik × (2·ln(1+haber kaynağı) + 0,6·ln(1+sosyal etkileşim) + resmî kaynak 0,8). Puan yalnız sıralama içindir; seçimi editör yapar.\n")
    p("## Aday havuzu (ilk 30 küme)\n")
    for i, c in enumerate(kumeler[:30], 1):
        og = sorted(c['ogeler'], key=lambda o: (o['tur'] != 'haber', -o['etkilesim']))
        cakisma = [g for g, k in gecmis if len((c['k'] & k) - GENEL) >= 2]
        p(f"### {i}. {og[0]['baslik']}")
        p(f"puan {c['puan']} · {c['kaynak_sayisi']} kaynak · sosyal {c['sosyal']} · en yeni {c['saat']} sa önce"
          + (' · RESMÎ' if c['resmi'] else '') + (f" · ⚠ son 14 gün: {', '.join(cakisma)}" if cakisma else '')
          + (' · AYKIRI SES' if any(aykiri_mi(o, aykiri_h) for o in og) else ''))
        for o in og[:6]:
            p(f"- [{o['kaynak']}] {o['baslik'][:160]} — {o['zaman']:%d.%m %H:%M}Z — {o['url']}"
              + (f" (etkileşim {o['etkilesim']})" if o['tur'] != 'haber' else ''))
        p()
    p("## Sosyal medyada en çok etkileşim alan 20 gönderi (Bluesky)\n")
    for o in sorted(sosyal, key=lambda o: -o['etkilesim'])[:20]:
        p(f"- {o['etkilesim']} · {o['kaynak']} · {o['zaman']:%d.%m %H:%M}Z · {o['baslik'][:200]} — {o['url']}"
          + (f" → {o['dis_baglanti']}" if o.get('dis_baglanti') else ''))
    p("\n## İzlenen hesapların son gönderileri (gruba göre, etkileşime göre ilk 5)\n")
    for grup in CFG['bluesky_hesaplari']:
        g = sorted([o for o in sosyal if o.get('grup') == grup], key=lambda o: -o['etkilesim'])[:5]
        if not g: continue
        p(f"**{grup}**")
        for o in g: p(f"- {o['etkilesim']} · {o['kaynak']} · {o['baslik'][:200]} — {o['url']}")
        p()
    p("## Aykırı sesler (makul ve veriyle sınanabilir olanlar havuza alınır)\n")
    ay = [o for o in ogeler if aykiri_mi(o, aykiri_h)]
    for o in sorted(ay, key=lambda o: -o['etkilesim'])[:15]:
        p(f"- [{o['kaynak']}] {o['baslik'][:200]} — {o['url']}")
    if not ay: p("- (bu taramada yok)")
    p("\n## X (Twitter) izleme listesi\n")
    p("X gönderileri bu ortamdan doğrudan okunamıyor. Aşağıdaki hesapları WebSearch ile tara (ör. `site:x.com IMOHQ`), gönderiyi yalnız ipucu say:\n")
    for grup, hs in CFG['x_hesaplari'].items():
        if grup.startswith('_'): continue
        p(f"- **{grup}**: " + ', '.join('@' + h for h in hs))
    if HATALAR:
        p("\n## Erişilemeyen kaynaklar\n")
        for h in HATALAR[:40]: p(f"- {h}")

if __name__ == '__main__':
    main()
