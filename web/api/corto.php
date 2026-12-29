<?php
/**
 * Gimpadel · Enlaces cortos del configurador 3D
 *
 * POST {"u": "/configurador-pista-padel-3d/?c=..."}  →  {"ok": true, "k": "Ab3xK9q"}
 * GET  /c/Ab3xK9q (reescrito a corto.php?k=...)        →  302 a la configuración guardada
 *
 * Solo guarda rutas internas del configurador (nunca URLs externas): no sirve como redirector abierto.
 * Los enlaces viven en api/cortos/ (bloqueado al público) y no se suben ni borran por FTP.
 */

declare(strict_types=1);
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');

$dir = __DIR__ . '/cortos';
if (!is_dir($dir)) { @mkdir($dir, 0750); }
if (!is_file($dir . '/.htaccess')) { @file_put_contents($dir . '/.htaccess', "Require all denied\n"); }

$method = $_SERVER['REQUEST_METHOD'] ?? '';
$valida = fn(string $p): bool => (bool)preg_match('#^/(?:[a-z]{2}/)?[a-z0-9-]+/\?c=[A-Za-z0-9_-]{10,6000}$#', $p);

if ($method === 'GET') {
    $k = (string)($_GET['k'] ?? '');
    $f = $dir . '/' . $k . '.txt';
    $p = (preg_match('/^[A-Za-z0-9]{7}$/', $k) && is_file($f)) ? trim((string)file_get_contents($f)) : '';
    header('X-Robots-Tag: noindex');
    header('Location: ' . ($valida($p) ? $p : '/configurador-pista-padel-3d/'), true, 302);
    exit;
}

header('Content-Type: application/json; charset=utf-8');
function sal(int $code, array $j): void { http_response_code($code); echo json_encode($j); exit; }
if ($method !== 'POST') { sal(405, ['ok' => false]); }

// Solo desde la propia web
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '' && parse_url($origin, PHP_URL_HOST) !== ($_SERVER['HTTP_HOST'] ?? '')) { sal(403, ['ok' => false]); }

$in = json_decode((string)file_get_contents('php://input', false, null, 0, 8192), true);
$p = is_array($in) ? (string)($in['u'] ?? '') : '';
if (!$valida($p)) { sal(422, ['ok' => false]); }

$k = substr(preg_replace('/[^A-Za-z0-9]/', '', base64_encode(hash('sha256', $p, true))), 0, 7);
$f = $dir . '/' . $k . '.txt';
if (!is_file($f)) {
    // Límite anti-abuso: 30 enlaces nuevos por IP cada 10 minutos
    $rl = sys_get_temp_dir() . '/gimpadel_corto_' . md5($_SERVER['REMOTE_ADDR'] ?? 'x');
    $hits = array_filter(is_file($rl) ? (array)json_decode((string)file_get_contents($rl), true) : [], fn($t) => $t > time() - 600);
    if (count($hits) >= 30) { sal(429, ['ok' => false]); }
    $hits[] = time(); @file_put_contents($rl, json_encode(array_values($hits)), LOCK_EX);
    if (@file_put_contents($f, $p, LOCK_EX) === false) { sal(500, ['ok' => false]); }
}
sal(200, ['ok' => true, 'k' => $k]);
