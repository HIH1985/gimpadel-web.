<?php
/**
 * Gimpadel · Descarga de fichas técnicas a cambio de los datos de contacto
 *
 * POST (JSON): registra el lead en Odoo (etiqueta «Descarga ficha técnica») y devuelve
 *              un pase firmado, válido 30 días, para descargar cualquier ficha.
 * GET  ?f=berilio-pro-es&p=PASE : entrega el PDF si el pase es válido; si no, vuelve a la
 *              página del modelo para rellenar el formulario.
 *
 * Los PDF están en api/fichas/, que el servidor no sirve directamente (.htaccess).
 * Si Odoo falla o aún no está configurado, el lead se envía por email y la descarga sigue.
 */

declare(strict_types=1);
require __DIR__ . '/odoo-lib.php';
header('X-Content-Type-Options: nosniff');
header('X-Robots-Tag: noindex, nofollow');

const FICHA_MODELOS = ['plataforma-portatil' => 'Plataforma portátil', 'plataforma-flotante' => 'Plataforma flotante', 'berilio-pro' => 'Berilio Pro', 'berilio-panoramic' => 'Berilio Panoramic', 'berilio-full-panoramic' => 'Berilio Full Panoramic'];
const FICHA_IDIOMAS = ['es' => 'Español', 'en' => 'Inglés', 'fr' => 'Francés', 'de' => 'Alemán', 'it' => 'Italiano', 'pt' => 'Portugués'];
const PASE_DIAS = 30;

$configFile = getenv('GIMPADEL_ODOO_CONFIG') ?: __DIR__ . '/odoo-config.php';
$cfg = is_file($configFile) ? (require $configFile) : [];

// ---------------------------------------------------------------- descarga
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'GET') {
    $f = (string)($_GET['f'] ?? '');
    if (!preg_match('/^(berilio-(?:pro|panoramic|full-panoramic)|plataforma-portatil|plataforma-flotante)-(es|en|fr|de|it|pt)$/', $f, $m)) { http_response_code(404); exit('Ficha no encontrada'); }
    if (!paseValido((string)($_GET['p'] ?? ''), $cfg)) {
        header('Location: ' . (strpos($m[1], 'plataforma-') === 0 ? '/' . $m[1] . '-pista-padel/' : '/pistas/' . $m[1] . '/') . '#ficha', true, 302);
        exit;
    }
    $file = __DIR__ . '/fichas/ficha-tecnica-' . $f . '.pdf';
    if (!is_file($file)) { http_response_code(404); exit('Ficha no encontrada'); }
    header('Content-Type: application/pdf');
    header('Content-Length: ' . filesize($file));
    header('Content-Disposition: attachment; filename="GIMPADEL-ficha-tecnica-' . $f . '.pdf"');
    header('Cache-Control: private, max-age=0, no-store');
    readfile($file);
    exit;
}

// ---------------------------------------------------------------- formulario
header('Content-Type: application/json; charset=utf-8');
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
$permitidos = $cfg['allowed_origins'] ?? [];
$mismo = $origin !== '' && parse_url($origin, PHP_URL_HOST) === parse_url('//' . ($_SERVER['HTTP_HOST'] ?? ''), PHP_URL_HOST);
if ($origin !== '' && !$mismo && !in_array($origin, $permitidos, true)) { fail(403, 'Origen no permitido'); }
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { fail(405, 'Método no permitido'); }
rateLimit($_SERVER['REMOTE_ADDR'] ?? 'x', 5, 600);

$in = json_decode((string)file_get_contents('php://input', false, null, 0, 64 * 1024), true);
if (!is_array($in)) { fail(400, 'Datos no válidos'); }
if (!empty($in['website'])) { echo json_encode(['ok' => true]); exit; }   // honeypot

$nombre  = clean($in['nombre'] ?? '', 120);
$empresa = clean($in['empresa'] ?? '', 120);
$email   = filter_var(trim((string)($in['email'] ?? '')), FILTER_VALIDATE_EMAIL);
$tel     = clean($in['telefono'] ?? '', 40);
$pais    = strtoupper(clean($in['pais'] ?? '', 2));
$modelo  = (string)($in['modelo'] ?? '');
$lengua  = (string)($in['lengua'] ?? 'es');
$origen  = clean($in['origen'] ?? '', 300);
$utm     = is_array($in['utm'] ?? null) ? $in['utm'] : [];
if ($nombre === '' || !$email) { fail(422, 'Nombre y email son obligatorios'); }
if ($pais === '') { fail(422, 'Indica tu país'); }
if (empty($in['rgpd'])) { fail(422, 'Falta aceptar la política de privacidad'); }
if (!isset(FICHA_MODELOS[$modelo]) || !isset(FICHA_IDIOMAS[$lengua])) { fail(422, 'Ficha no válida'); }

$nm = FICHA_MODELOS[$modelo];
$contactar = !empty($in['contactar']);   // casilla opcional, aparte de la de privacidad
$conf = ['Tipo de solicitud' => 'Descarga ficha técnica', 'Ficha técnica' => $nm, 'Idioma de la ficha' => FICHA_IDIOMAS[$lengua],
         'Acepta que le contactemos' => $contactar ? 'Sí' : 'No (solo descarga)'];
$fecha = (new DateTime('now', new DateTimeZone('Europe/Madrid')))->format('d/m/Y H:i');   // fecha y hora del contacto (hora de España)
$rows = '<tr><td><b>Fecha de contacto</b></td><td>' . $fecha . '</td></tr>';
foreach ($conf as $k => $v) { $rows .= '<tr><td><b>' . h($k) . '</b></td><td>' . h($v) . '</td></tr>'; }
$description = '<p><b>Descarga de la ficha técnica desde la web</b></p><table border="1" cellpadding="4" style="border-collapse:collapse">' . $rows . '</table>'
    . '<p style="color:#888">Página: ' . h($origen) . ($utm ? ' · UTM: ' . h(http_build_query($utm)) : '') . '</p>';

try {
    if (empty($cfg['api_key']) || $cfg['api_key'] === 'PEGA_AQUI_LA_API_KEY') { throw new RuntimeException('Odoo sin configurar'); }
    $odoo = new OdooClient($cfg);
    $opt = function (callable $f) { try { return $f(); } catch (Throwable $e) { error_log('[gimpadel-ficha] ' . $e->getMessage()); return null; } };
    $vals = [
        'name' => sprintf('Ficha técnica %s – %s', $nm, $empresa ?: $nombre),
        'type' => $cfg['lead_type'] ?? 'lead',
        'contact_name' => $nombre, 'partner_name' => $empresa, 'email_from' => $email, 'phone' => $tel,
        'description' => $description,
    ];
    if ($pid = $opt(fn() => $odoo->findId('res.partner', [['email', '=ilike', $email]]))) { $vals['partner_id'] = $pid; }
    if ($cid = $opt(fn() => $odoo->findId('res.country', [['code', '=', $pais]]))) { $vals['country_id'] = $cid; }
    if (!empty($cfg['team_id'])) { $vals['team_id'] = (int)$cfg['team_id']; }
    if (!empty($cfg['user_id'])) { $vals['user_id'] = (int)$cfg['user_id']; }
    $tags = [];
    foreach (array_merge(['Descarga ficha técnica', $nm], $contactar ? ['Quiere contacto'] : ['Solo descarga']) as $t) { if ($id = $opt(fn() => $odoo->findOrCreate('crm.tag', 'name', $t))) { $tags[] = $id; } }
    $vals['tag_ids'] = [[6, 0, $tags]];
    if ($sid = $opt(fn() => $odoo->findOrCreate('utm.source', 'name', $utm['utm_source'] ?? ($cfg['utm_source'] ?? 'Web')))) { $vals['source_id'] = $sid; }
    // «Fecha de primer contacto» (campo propio de Odoo): se rellena con la fecha del lead
    if ($fp = $opt(fn() => $odoo->fieldByLabel('crm.lead', ['Fecha de primer contacto', 'Fecha primer contacto']))) {
        $vals[$fp[0]] = $fp[1] === 'date' ? gmdate('Y-m-d') : gmdate('Y-m-d H:i:s');   // Odoo guarda en UTC
    }
    $odoo->create('crm.lead', $vals);
} catch (Throwable $e) {
    // Sin Odoo: el lead llega por email y el usuario descarga igualmente
    error_log('[gimpadel-ficha] ' . $e->getMessage());
    @mail($cfg['fallback_email'] ?? 'sales@gimpadel.com', 'Descarga ficha técnica: ' . $nm,
        strip_tags(str_replace(['</tr>', '</p>'], ["\n", "\n\n"], $description)) . "\n\n$nombre · $empresa · $email · $tel · $pais",
        'Content-Type: text/plain; charset=utf-8');
}

$exp = time() + PASE_DIAS * 86400;
$pase = $exp . '.' . firma((string)$exp, $cfg);
echo json_encode(['ok' => true, 'pase' => $pase, 'exp' => $exp, 'url' => '/api/ficha.php?f=' . $modelo . '-' . $lengua . '&p=' . $pase]);

// ----------------------------------------------------------------
function clave(array $cfg): string
{
    if (!empty($cfg['ficha_secret'])) { return (string)$cfg['ficha_secret']; }
    if (!empty($cfg['api_key']) && $cfg['api_key'] !== 'PEGA_AQUI_LA_API_KEY') { return 'ficha|' . $cfg['api_key']; }
    // Sin configuración: clave aleatoria guardada fuera de la carpeta pública
    $f = sys_get_temp_dir() . '/gimpadel_ficha_' . md5(__DIR__);
    if (!is_file($f)) { @file_put_contents($f, bin2hex(random_bytes(32)), LOCK_EX); }
    return (string)@file_get_contents($f);
}
function firma(string $exp, array $cfg): string { return substr(hash_hmac('sha256', 'pase|' . $exp, clave($cfg)), 0, 32); }
function paseValido(string $p, array $cfg): bool
{
    if (!preg_match('/^(\d{10})\.([a-f0-9]{32})$/', $p, $m) || (int)$m[1] < time()) { return false; }
    return hash_equals(firma($m[1], $cfg), $m[2]);
}
