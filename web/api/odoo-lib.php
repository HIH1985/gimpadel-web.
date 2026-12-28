<?php
/**
 * Gimpadel · utilidades comunes de los formularios (cliente de Odoo y validación).
 * Lo usan odoo-lead.php (configurador y contacto) y ficha.php (descarga de fichas técnicas).
 */

declare(strict_types=1);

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

    // Busca un campo por su etiqueta visible (p. ej. un campo creado con Studio) y devuelve [nombre técnico, tipo]
    public function fieldByLabel(string $model, array $labels): ?array
    {
        $dom = [['model', '=', $model], ['field_description', 'in', $labels], ['ttype', 'in', ['date', 'datetime']]];
        $r = $this->mode === 'json2'
            ? $this->json2('ir.model.fields', 'search_read', ['domain' => $dom, 'fields' => ['name', 'ttype'], 'limit' => 1])
            : $this->executeKw('ir.model.fields', 'search_read', [$dom], ['fields' => ['name', 'ttype'], 'limit' => 1]);
        return $r ? [$r[0]['name'], $r[0]['ttype']] : null;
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
