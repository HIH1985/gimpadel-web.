<?php
/**
 * Gimpadel · Configurador 3D → Odoo CRM
 *
 * Recibe la solicitud del configurador (JSON), crea un lead en Odoo (crm.lead)
 * y adjunta la imagen 3D de la pista configurada (ir.attachment).
 *
 * Requisitos: PHP 7.4+ con cURL. Sirve en cualquier hosting (WordPress incluido).
 * Las credenciales van en odoo-config.php (fuera del directorio público si es posible).
 * La API key de Odoo NUNCA se envía al navegador.
 */

declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');

$configFile = getenv('GIMPADEL_ODOO_CONFIG') ?: __DIR__ . '/odoo-config.php';
if (!is_file($configFile)) { fail(500, 'Configuración de Odoo no encontrada'); }
$cfg = require $configFile;

// ---- CORS: solo vuestros dominios ----
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '') {
    if (!in_array($origin, $cfg['allowed_origins'], true)) { fail(403, 'Origen no permitido'); }
    header('Access-Control-Allow-Origin: ' . $origin);
    header('Vary: Origin');
}
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'OPTIONS') {
    header('Access-Control-Allow-Methods: POST');
    header('Access-Control-Allow-Headers: Content-Type');
    exit;
}
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { fail(405, 'Método no permitido'); }

// ---- Límite simple anti-abuso: 5 envíos por IP cada 10 min ----
rateLimit($_SERVER['REMOTE_ADDR'] ?? 'x', 5, 600);

// ---- Lectura y validación ----
$raw = file_get_contents('php://input', false, null, 0, 4 * 1024 * 1024); // máx. 4 MB (imagen 3D y logo incluidos)
$in = json_decode($raw ?: '', true);
if (!is_array($in)) { fail(400, 'Datos no válidos'); }
if (!empty($in['website'])) { echo json_encode(['ok' => true]); exit; } // honeypot: bot

$nombre  = clean($in['nombre'] ?? '', 120);
$empresa = clean($in['empresa'] ?? '', 120);
$email   = filter_var(trim((string)($in['email'] ?? '')), FILTER_VALIDATE_EMAIL);
$tel     = clean($in['telefono'] ?? '', 40);
$pais    = strtoupper(clean($in['pais'] ?? '', 2));   // 'XX' = otro país
$mensaje = clean($in['mensaje'] ?? '', 2000);
$conf    = is_array($in['configuracion'] ?? null) ? $in['configuracion'] : [];
$utm     = is_array($in['utm'] ?? null) ? $in['utm'] : [];
$origen  = clean($in['origen'] ?? '', 300);
$idioma  = clean($in['idioma'] ?? 'es', 5);
$contacto = (($in['canal'] ?? '') === 'contacto');   // formulario de la página Contacto
if (!$contacto && (strlen(preg_replace('/\D/', '', $tel)) < 6 || $pais === '')) { fail(422, 'Teléfono y país son obligatorios'); }

if ($nombre === '' || !$email) { fail(422, 'Nombre y email son obligatorios'); }
if (empty($in['rgpd'])) { fail(422, 'Falta aceptar la política de privacidad'); }

$consulta = !$contacto && !isset($conf['Modelo']);   // enviado desde el configurador con «Solo contactar»
$modelo = clean((string)($conf['Modelo'] ?? 'Pista de pádel'), 80);
$pistas = max(1, min(200, (int)($conf['Nº de pistas'] ?? 1)));

// ---- Descripción del lead (HTML, se ve formateada en Odoo 16+) ----
$rows = '';
foreach ($conf as $k => $v) {
    $rows .= '<tr><td><b>' . h((string)$k) . '</b></td><td>' . h(is_scalar($v) ? (string)$v : json_encode($v)) . '</td></tr>';
}
$description = '<p><b>' . ($contacto ? 'Consulta desde el formulario de contacto de la web' : ($consulta ? 'Consulta desde el configurador de la web, sin configurar pista' : 'Solicitud desde el configurador 3D de la web')) . '</b></p>'
    . '<table border="1" cellpadding="4" style="border-collapse:collapse">' . $rows . '</table>'
    . ($mensaje !== '' ? '<p><b>Mensaje:</b><br>' . nl2br(h($mensaje)) . '</p>' : '')
    . '<p style="color:#888">Página: ' . h($origen) . ' · Idioma: ' . h($idioma)
    . ($utm ? ' · UTM: ' . h(http_build_query($utm)) : '') . '</p>';

try {
    $odoo = new OdooClient($cfg);

    $vals = [
        'name'         => ($contacto || $consulta)
                            ? sprintf('%s – %s', clean((string)($conf['Tipo de consulta'] ?? $conf['Tipo de solicitud'] ?? 'Consulta web'), 80), $empresa ?: $nombre)
                            : sprintf('%s × %d – %s', $modelo, $pistas, $empresa ?: $nombre),
        'type'         => $cfg['lead_type'] ?? 'lead',          // 'lead' u 'opportunity'
        'contact_name' => $nombre,
        'partner_name' => $empresa,
        'email_from'   => $email,
        'phone'        => $tel,
        'description'  => $description,
    ];
    // Lo opcional nunca impide crear el lead: si una búsqueda falla, se sigue sin ese dato
    $opt = function (callable $f) { try { return $f(); } catch (Throwable $e) { error_log('[gimpadel-odoo] ' . $e->getMessage()); return null; } };

    // Cliente: si el email ya existe como contacto en Odoo, se vincula al lead
    if ($pid = $opt(fn() => $odoo->findId('res.partner', [['email', '=ilike', $email]]))) { $vals['partner_id'] = $pid; }
    // Idioma del cliente (para responderle en su idioma con las plantillas de Odoo)
    $langs = ['es' => 'es_ES', 'en' => 'en_US', 'fr' => 'fr_FR', 'it' => 'it_IT', 'de' => 'de_DE', 'pt' => 'pt_PT', 'ru' => 'ru_RU', 'cs' => 'cs_CZ'];
    if (isset($langs[$idioma]) && ($lid = $opt(fn() => $odoo->findId('res.lang', [['code', '=', $langs[$idioma]]])))) { $vals['lang_id'] = $lid; }
    // Prioridad (estrellas) según el número de pistas: 2-3 ★, 4-9 ★★, 10+ ★★★
    if (!$contacto && !$consulta) { $vals['priority'] = $pistas >= 10 ? '3' : ($pistas >= 4 ? '2' : ($pistas >= 2 ? '1' : '0')); }
    if ($pais !== '' && ($cid = $odoo->findId('res.country', [['code', '=', $pais]]))) { $vals['country_id'] = $cid; }
    if (!empty($cfg['team_id'])) { $vals['team_id'] = (int)$cfg['team_id']; }
    if (!empty($cfg['user_id'])) { $vals['user_id'] = (int)$cfg['user_id']; }   // comercial asignado

    // Etiquetas: "Configurador 3D" + modelo (se crean si no existen)
    $tags = [];
    $tipo = clean((string)($conf['Tipo de consulta'] ?? $conf['Tipo de solicitud'] ?? ''), 60);
    $tagNames = $contacto ? ['Formulario de contacto'] : ($consulta ? ['Consulta web'] : array_merge(['Configurador 3D'], array_map('trim', explode(' + ', $modelo))));
    if ($tipo !== '') { $tagNames[] = $tipo; }
    foreach ($tagNames as $t) { if ($id = $opt(fn() => $odoo->findOrCreate('crm.tag', 'name', $t))) { $tags[] = $id; } }
    $vals['tag_ids'] = [[6, 0, $tags]];

    // UTM: origen "Web gimpadel.com", medio y campaña si llegan en la URL
    $vals['source_id'] = $odoo->findOrCreate('utm.source', 'name', $utm['utm_source'] ?? ($cfg['utm_source'] ?? 'Web'));
    if (!empty($utm['utm_medium']))   { $vals['medium_id']   = $odoo->findOrCreate('utm.medium', 'name', clean($utm['utm_medium'], 60)); }
    elseif ($mid = $opt(fn() => $odoo->findId('utm.medium', [['name', 'in', ['Website', 'Sitio web', 'Web']]]))) { $vals['medium_id'] = $mid; }
    if (!empty($utm['utm_campaign'])) { $vals['campaign_id'] = $odoo->findOrCreate('utm.campaign', 'name', clean($utm['utm_campaign'], 60)); }

    $leadId = $odoo->create('crm.lead', $vals);

    // Imagen 3D de la configuración como adjunto del lead (si falla, el lead ya está creado)
    // Imagen 3D y, si lo ha subido, el logo del cliente (como PNG reescalado en el navegador)
    $adjErr = null;
    foreach (['imagen' => 'configuracion-3d-', 'logo' => 'logo-cliente-'] as $clave => $pref) {
        if (empty($in[$clave]) || !preg_match('#^data:image/(jpeg|png);base64,([A-Za-z0-9+/=]+)$#', (string)$in[$clave], $m)) continue;
        $bin = base64_decode($m[2], true);
        if ($bin === false || strlen($bin) >= 2.5 * 1024 * 1024 || !@getimagesizefromstring($bin)) continue;
        $att = ['name' => $pref . $leadId . '.' . ($m[1] === 'png' ? 'png' : 'jpg'), 'res_model' => 'crm.lead', 'res_id' => $leadId];
        // Odoo 19.3+ recibe el contenido en 'raw' (base64); versiones anteriores en 'datas'
        foreach (['raw', 'datas'] as $campo) {
            try { $odoo->create('ir.attachment', $att + [$campo => base64_encode($bin)]); $adjErr = null; break; }
            catch (Throwable $e) { error_log('[gimpadel-odoo] adjunto ' . $clave . ' (' . $campo . '): ' . $e->getMessage()); $adjErr = $e->getMessage(); }
        }
    }

    echo json_encode(['ok' => true, 'id' => $leadId] + ($adjErr && !empty($in['_diag']) ? ['adjunto' => $adjErr] : []));
    exit;

} catch (Throwable $e) {
    error_log('[gimpadel-odoo] ' . $e->getMessage());
    // Respaldo: si Odoo no responde, que el lead no se pierda
    if (!empty($cfg['fallback_email'])) {
        @mail($cfg['fallback_email'], 'Lead web (Odoo no disponible): ' . $modelo,
            strip_tags(str_replace(['</tr>', '</p>'], ["\n", "\n\n"], $description)) . "\n\n$nombre · $empresa · $email · $tel · $pais",
            'Content-Type: text/plain; charset=utf-8');
        echo json_encode(['ok' => true, 'fallback' => true]);
        exit;
    }
    fail(502, 'No se pudo registrar la solicitud');
}

// =====================================================================

final class OdooClient
{
    private string $url; private string $db; private string $login; private string $key;
    private string $mode; private ?int $uid = null;

    public function __construct(array $c)
    {
        $this->url = rtrim($c['url'], '/'); $this->db = $c['db'];
        $this->login = $c['login'] ?? ''; $this->key = $c['api_key'];
        $this->mode = $c['api_mode'] ?? 'jsonrpc'; // 'jsonrpc' (Odoo 14–18) o 'json2' (Odoo 19+)
    }

    public function create(string $model, array $vals): int
    {
        if ($this->mode === 'json2') {
            $r = $this->json2($model, 'create', ['vals_list' => [$vals]]);
            return (int)(is_array($r) ? $r[0] : $r);
        }
        return (int)$this->executeKw($model, 'create', [$vals]);
    }

    public function findId(string $model, array $domain): ?int
    {
        $r = $this->mode === 'json2'
            ? $this->json2($model, 'search', ['domain' => $domain, 'limit' => 1])
            : $this->executeKw($model, 'search', [$domain], ['limit' => 1]);
        return $r ? (int)$r[0] : null;
    }

    public function findOrCreate(string $model, string $field, string $value): int
    {
        return $this->findId($model, [[$field, '=', $value]]) ?? $this->create($model, [$field => $value]);
    }

    // ---- Odoo 14-18: /jsonrpc con login + API key ----
    private function executeKw(string $model, string $method, array $args, array $kw = [])
    {
        if ($this->uid === null) {
            $this->uid = (int)$this->rpc('common', 'authenticate', [$this->db, $this->login, $this->key, new stdClass()]);
            if (!$this->uid) { throw new RuntimeException('Autenticación en Odoo fallida'); }
        }
        return $this->rpc('object', 'execute_kw', [$this->db, $this->uid, $this->key, $model, $method, $args, $kw ?: new stdClass()]);
    }

    private function rpc(string $service, string $method, array $args)
    {
        $body = ['jsonrpc' => '2.0', 'method' => 'call', 'id' => random_int(1, PHP_INT_MAX),
                 'params' => ['service' => $service, 'method' => $method, 'args' => $args]];
        $r = $this->post($this->url . '/jsonrpc', $body, []);
        if (isset($r['error'])) { throw new RuntimeException($r['error']['data']['message'] ?? $r['error']['message'] ?? 'Error Odoo'); }
        return $r['result'] ?? null;
    }

    // ---- Odoo 19+: API externa /json/2 con API key como bearer ----
    private function json2(string $model, string $method, array $params)
    {
        $r = $this->post("{$this->url}/json/2/{$model}/{$method}", $params, [
            'Authorization: bearer ' . $this->key,
            'X-Odoo-Database: ' . $this->db,
        ]);
        if (is_array($r) && isset($r['name'], $r['message']) && !isset($r[0])) { throw new RuntimeException($r['message']); }
        return $r;
    }

    private function post(string $url, array $body, array $headers)
    {
        $ch = curl_init($url);
        curl_setopt_array($ch, [
            CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 20, CURLOPT_CONNECTTIMEOUT => 8,
            CURLOPT_HTTPHEADER => array_merge(['Content-Type: application/json', 'User-Agent: gimpadel-web'], $headers),
            CURLOPT_POSTFIELDS => json_encode($body),
        ]);
        $res = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); $err = curl_error($ch); curl_close($ch);
        if ($res === false) { throw new RuntimeException('Odoo inaccesible: ' . $err); }
        $j = json_decode($res, true);
        if ($code >= 400 && !is_array($j)) { throw new RuntimeException("Odoo HTTP $code"); }
        return $j;
    }
}

function clean($v, int $max): string
{
    $v = trim(preg_replace('/[\x00-\x1F\x7F]+/u', ' ', (string)$v) ?? '');
    return mb_substr($v, 0, $max);
}
function h(string $s): string { return htmlspecialchars($s, ENT_QUOTES, 'UTF-8'); }
function fail(int $code, string $msg): void { http_response_code($code); echo json_encode(['ok' => false, 'error' => $msg]); exit; }
function rateLimit(string $ip, int $max, int $window): void
{
    $f = sys_get_temp_dir() . '/gimpadel_rl_' . md5($ip);
    $hits = array_filter(is_file($f) ? (array)json_decode((string)file_get_contents($f), true) : [], fn($t) => $t > time() - $window);
    if (count($hits) >= $max) { fail(429, 'Demasiadas solicitudes, inténtalo en unos minutos'); }
    $hits[] = time(); @file_put_contents($f, json_encode(array_values($hits)), LOCK_EX);
}
