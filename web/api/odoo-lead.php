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
require __DIR__ . '/odoo-lib.php';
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
$enlace  = trim((string)($in['enlace'] ?? ''));   // enlace (corto) que reabre exactamente esta configuración
if (!preg_match('#^https://(www\.|pruebas\.)?gimpadel\.com/(c/[A-Za-z0-9]{7}|(?:[a-z]{2}/)?[a-z0-9-]+/\?c=[A-Za-z0-9_-]{10,8000})$#', $enlace)) { $enlace = ''; }
$idioma  = clean($in['idioma'] ?? 'es', 5);
$contacto = (($in['canal'] ?? '') === 'contacto');   // formulario de la página Contacto
if (!$contacto && (strlen(preg_replace('/\D/', '', $tel)) < 6 || $pais === '')) { fail(422, 'Teléfono y país son obligatorios'); }

if ($nombre === '' || !$email) { fail(422, 'Nombre y email son obligatorios'); }
if (empty($in['rgpd'])) { fail(422, 'Falta aceptar la política de privacidad'); }

$consulta = !$contacto && !isset($conf['Modelo']);   // enviado desde el configurador con «Solo contactar»
$modelo = clean((string)($conf['Modelo'] ?? 'Pista de pádel'), 80);
$pistas = max(1, min(200, (int)($conf['Nº de pistas'] ?? 1)));

// ---- Descripción del lead (HTML, se ve formateada en Odoo 16+) ----
$fecha = (new DateTime('now', new DateTimeZone('Europe/Madrid')))->format('d/m/Y H:i');   // fecha y hora del contacto (hora de España)
$rows = '<tr><td><b>Fecha de contacto</b></td><td>' . $fecha . '</td></tr>';
foreach ($conf as $k => $v) {
    $rows .= '<tr><td><b>' . h((string)$k) . '</b></td><td>' . h(is_scalar($v) ? (string)$v : json_encode($v)) . '</td></tr>';
}
$description = '<p><b>' . ($contacto ? 'Consulta desde el formulario de contacto de la web' : ($consulta ? 'Consulta desde el configurador de la web, sin configurar pista' : 'Solicitud desde el configurador 3D de la web')) . '</b></p>'
    . '<table border="1" cellpadding="4" style="border-collapse:collapse">' . $rows . '</table>'
    . ($enlace !== '' ? '<p><b>Abrir esta configuración en el configurador 3D:</b> <a href="' . h($enlace) . '" target="_blank">' . h($enlace) . '</a></p>' : '')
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

    // «Fecha de primer contacto» (campo propio de Odoo): se rellena con la fecha del lead
    if ($fp = $opt(fn() => $odoo->fieldByLabel('crm.lead', ['Fecha de primer contacto', 'Fecha primer contacto']))) {
        $vals[$fp[0]] = $fp[1] === 'date' ? gmdate('Y-m-d') : gmdate('Y-m-d H:i:s');   // Odoo guarda en UTC
    }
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
