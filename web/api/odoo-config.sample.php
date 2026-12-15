<?php
/**
 * Copia este archivo como odoo-config.php y rellena los datos.
 * Mejor aún: guárdalo FUERA de la carpeta pública y apunta a él con la variable
 * de entorno GIMPADEL_ODOO_CONFIG. No lo subas nunca a un repositorio.
 */
return [
    // URL de vuestro Odoo, p. ej. https://gimpadel.odoo.com o https://erp.gimpadel.com
    'url'      => 'https://TU-ODOO.odoo.com',
    'db'       => 'NOMBRE_BASE_DE_DATOS',

    // Usuario técnico de Odoo (recomendado: uno dedicado, p. ej. web@gimpadel.com,
    // con permisos solo de "Ventas / CRM: usuario")
    'login'    => 'web@gimpadel.com',
    // API key de ese usuario: Odoo → Mi perfil → Seguridad de la cuenta → Nueva clave API
    'api_key'  => 'PEGA_AQUI_LA_API_KEY',

    // 'jsonrpc' para Odoo 14–18 · 'json2' para Odoo 19 o superior
    'api_mode' => 'jsonrpc',

    // 'lead' = entra como iniciativa · 'opportunity' = directo al pipeline
    'lead_type' => 'lead',
    'team_id'   => null,      // ID del equipo de ventas (opcional)
    'user_id'   => null,      // ID del comercial asignado (opcional)
    'utm_source' => 'Web gimpadel.com',

    // Dominios desde los que se acepta el formulario
    'allowed_origins' => ['https://www.gimpadel.com', 'https://gimpadel.com', 'https://pruebas.gimpadel.com', 'https://www.gimpadel.cz'],

    // Si Odoo no responde, el lead se envía por email para no perderlo
    'fallback_email' => 'sales@gimpadel.com',
];
