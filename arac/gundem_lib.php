<?php
/**
 * GOMD-GUNDEM-100 — Okyanus gündemi: günlük analiz yazıları ve haber seçkisi.
 * Her gün bir JSON dosyası: gundem_veri/<YYYY-MM-DD-kisa-ad>.json (şema: gundemDogrula).
 * Yazılar gundem.php'de, en yenisi ana sayfada (gundem_kart.php) gösterilir.
 */
declare(strict_types=1);

const GUNDEM_DIR = __DIR__ . '/gundem_veri';
const GUNDEM_ID_RE = '/^\d{4}-\d{2}-\d{2}-[a-z0-9-]{3,60}$/';

/** Bir yazıyı denetler. Hata listesi boşsa geçerlidir. */
function gundemDogrula($d): array
{
    $e = [];
    if (!is_array($d)) { return ['JSON nesnesi değil']; }
    $id = (string)($d['id'] ?? '');
    if (!preg_match(GUNDEM_ID_RE, $id)) { $e[] = 'id biçimi yanlış'; }
    if (!preg_match('/^\d{4}-\d{2}-\d{2}$/', (string)($d['date'] ?? '')) || substr($id, 0, 10) !== (string)($d['date'] ?? '')) { $e[] = 'tarih yanlış ya da id ile uyuşmuyor'; }
    foreach (['tr', 'en'] as $l) {
        $x = $d[$l] ?? null;
        if (!is_array($x)) { $e[] = "$l bölümü yok"; continue; }
        foreach (['title' => 200, 'dek' => 600, 'body' => 60000] as $k => $max) {
            $v = $x[$k] ?? '';
            if (!is_string($v) || trim($v) === '' || mb_strlen($v) > $max) { $e[] = "$l.$k boş ya da çok uzun"; }
        }
    }
    $ids = [];
    foreach ((array)($d['charts'] ?? []) as $i => $c) {
        if (!is_array($c) || !preg_match('/^[a-z0-9_]{2,40}$/', (string)($c['id'] ?? ''))) { $e[] = "grafik $i: id yanlış"; continue; }
        $ids[] = $c['id'];
        if (!in_array($c['type'] ?? '', ['line', 'bar'], true)) { $e[] = "grafik {$c['id']}: tür line ya da bar olmalı"; }
        $n = is_array($c['x'] ?? null) ? count($c['x']) : 0;
        if ($n < 2 || $n > 5000) { $e[] = "grafik {$c['id']}: x ekseni 2-5000 nokta olmalı"; }
        foreach ((array)($c['series'] ?? []) as $s) {
            if (!is_array($s['data'] ?? null) || count($s['data']) !== $n) { $e[] = "grafik {$c['id']}: seri uzunluğu x ile aynı değil"; break; }
            foreach ($s['data'] as $v) { if ($v !== null && !is_int($v) && !is_float($v)) { $e[] = "grafik {$c['id']}: sayı olmayan değer"; break 2; } }
            if (isset($s['color']) && !preg_match('/^#[0-9a-fA-F]{6}$/', (string)$s['color'])) { $e[] = "grafik {$c['id']}: renk biçimi"; break; }
        }
        if (empty($c['series'])) { $e[] = "grafik {$c['id']}: seri yok"; }
        if (isset($c['link']) && !preg_match('#^[a-z_]+\.php\?[A-Za-z0-9_=&%.\-]*$#', (string)$c['link'])) { $e[] = "grafik {$c['id']}: bağlantı yalnız site içi olabilir"; }
    }
    foreach (['tr', 'en'] as $l) {
        if (preg_match_all('/\{\{chart:([a-z0-9_]+)\}\}/', (string)($d[$l]['body'] ?? ''), $m)) {
            foreach ($m[1] as $cid) { if (!in_array($cid, $ids, true)) { $e[] = "$l metninde tanımsız grafik: $cid"; } }
        }
    }
    if (isset($d['sira']) && (!is_int($d['sira']) || $d['sira'] < 1 || $d['sira'] > 99)) { $e[] = 'sira 1-99 arası tam sayı olmalı'; }
    $imgRe = '#^gundem_veri/img/' . preg_quote($id, '#') . '/[a-z0-9_-]{2,40}\.(webp|png|jpg)$#';
    if (isset($d['image']) && !preg_match($imgRe, (string)$d['image'])) { $e[] = 'kapak görseli yolu yanlış'; }
    $news = $d['news'] ?? [];
    if (!is_array($news) || count($news) > 12) { $e[] = 'haber listesi en çok 12 kayıt'; $news = []; }
    foreach ($news as $i => $n) {
        if (!preg_match('#^https://[^\s"<>]+$#', (string)($n['url'] ?? ''))) { $e[] = "haber $i: adres https ile başlamalı"; }
        if (isset($n['image']) && !preg_match($imgRe, (string)$n['image'])) { $e[] = "haber $i: görsel yolu yanlış"; }
        foreach (['kicker_tr' => 30, 'kicker_en' => 30] as $k => $mx) { if (isset($n[$k]) && (!is_string($n[$k]) || mb_strlen($n[$k]) > $mx)) { $e[] = "haber $i: $k çok uzun"; } }
        foreach (['title_tr', 'title_en', 'sum_tr', 'sum_en', 'source'] as $k) { if (!is_string($n[$k] ?? null) || trim($n[$k]) === '') { $e[] = "haber $i: $k eksik"; } }
    }
    return $e;
}

/** Bütün yazılar: yeni tarih önce, aynı gün içinde 'sira' küçük olan önce. Bozuk dosyalar atlanır. */
function gundemListe(): array
{
    $out = [];
    foreach (glob(GUNDEM_DIR . '/*.json') ?: [] as $f) {
        $d = json_decode((string)file_get_contents($f), true);
        if (is_array($d) && !gundemDogrula($d) && basename($f, '.json') === $d['id']) { $out[] = $d; }
    }
    usort($out, static fn($a, $b) => [$b['date'], (int)($a['sira'] ?? 50), $a['id']] <=> [$a['date'], (int)($b['sira'] ?? 50), $b['id']]);
    return $out;
}

function gundemTarih(string $d, bool $en): string
{
    $tr = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'];
    $enm = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
    if (!preg_match('/^(\d{4})-(\d{2})-(\d{2})$/', $d, $m)) { return $d; }
    $i = max(1, min(12, (int)$m[2])) - 1;
    return $en ? ((int)$m[3] . ' ' . $enm[$i] . ' ' . $m[1]) : ((int)$m[3] . ' ' . $tr[$i] . ' ' . $m[1]);
}

/** Yazının yayında var olan görseli (yoksa boş). */
function gundemGorsel($yol): string
{
    $yol = (string)$yol;
    return ($yol !== '' && is_file(__DIR__ . '/' . $yol)) ? $yol : '';
}
