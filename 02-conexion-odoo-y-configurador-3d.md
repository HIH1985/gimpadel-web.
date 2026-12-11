# Configurador 3D + Odoo CRM: guía de instalación

## Qué hace
1. El cliente diseña su pista en 3D: modelo (Berilio Pro, Berilio Panoramic o Berilio Full Panoramic), color RAL, césped, ubicación, cristal, extras y número de pistas.
2. Al enviar el formulario, el servidor web crea en **Odoo CRM** un lead con:

| Campo de Odoo | Contenido |
|---|---|
| Nombre del lead | `Berilio Full Panoramic × 4 – Padel Club Roma` |
| Contacto, empresa, email, teléfono | Los datos del formulario |
| País | El elegido en el formulario (`res.country`) |
| Notas internas | Tabla con toda la configuración, el mensaje del cliente, la página de origen y las UTM |
| Etiquetas | «Configurador 3D» y el modelo, que se crean solas si no existen |
| Origen / Medio / Campaña (UTM) | Se leen de la URL (`?utm_source=google&utm_medium=cpc…`). Si no vienen, se usa «Web gimpadel.com» |
| Adjunto | **Imagen JPG de la pista tal como la configuró el cliente** |
| Equipo y comercial | Opcionales, desde la configuración |

3. Si Odoo no responde, la solicitud se envía por email a `sales@gimpadel.com` para que no se pierda ningún lead.

Probado de principio a fin contra un servidor que imita la API de Odoo, en los dos modos (Odoo 14-18 y Odoo 19+), con validación de datos, control de dominios, antispam y límite de envíos.

## Instalación (unos 15 minutos)

### 1. En Odoo
1. Crear un **usuario técnico**, por ejemplo `web@gimpadel.com`, con permiso *Ventas: Usuario (solo sus documentos)* o *Todos los documentos*.
2. Entrar con ese usuario y ir a **Mi perfil → Seguridad de la cuenta → Nueva clave API**. Copiar la clave.
3. (Opcional) Anotar el ID del equipo de ventas y del comercial al que se asignarán los leads.

### 2. En el servidor web
1. Subir la carpeta `web/` (o solo `api/` y `assets/` si la web va sobre WordPress).
2. Copiar `api/odoo-config.sample.php` como `api/odoo-config.php` y rellenar estos datos:
   - `url`: la dirección de vuestro Odoo, por ejemplo `https://gimpadel.odoo.com`
   - `db`: el nombre de la base de datos
   - `login` y `api_key`: los del usuario técnico
   - `api_mode`: `jsonrpc` para Odoo 14 a 18, `json2` para Odoo 19 o superior
3. **Seguridad:** la clave API nunca llega al navegador. Lo ideal es guardar `odoo-config.php` fuera de la carpeta pública y definir `GIMPADEL_ODOO_CONFIG=/ruta/odoo-config.php`. Si se queda dentro, el `.htaccess` incluido bloquea su descarga (Apache). En Nginx hay que añadir `location ~ /api/odoo-config { deny all; }`.
4. Requisitos: PHP 7.4 o superior con cURL, lo normal en cualquier hosting.

### 3. Comprobar
Enviar una solicitud de prueba desde la web. En Odoo → CRM → Iniciativas debe aparecer el lead con la imagen adjunta.

## Si la web se hace en Odoo Website
También es posible. El configurador funciona igual y basta con cambiar `LEAD_ENDPOINT` en `index.html` por un controlador de Odoo o por el formulario nativo `/website/form/crm.lead`. Para SEO y velocidad recomiendo mantener la web fuera de Odoo (WordPress o una web estática) y conectarla como está hecho aquí.

## Archivos

```
src/build.py                     Generador: todos los textos, modelos, proyectos, normas y FAQ están aquí
web/                             Web de producción (esta carpeta es la que se sube al servidor)
├── index.html                   Home con configurador 3D
├── pistas/berilio-pro/          Ficha de producto (y berilio-panoramic/, berilio-full-panoramic/)
├── normativa-pistas-padel/      Guía de normativa FIP/FEP y UNE (página SEO)
├── 404.html, sitemap.xml, robots.txt, site.webmanifest, favicon
├── assets/brand/                Logos GIMPADEL (SVG), sellos ADOK ISO 9001/14001
├── assets/fonts/                Montserrat (la tipografía del dossier), alojada en el propio servidor
├── assets/img/                  Renders y fotos en AVIF + WebP en varios tamaños
├── assets/js/                   Configurador 3D (Three.js r170), se descarga solo al llegar a él
└── api/
    ├── odoo-lead.php            Endpoint que crea el lead en Odoo
    ├── odoo-config.sample.php   Plantilla de credenciales
    └── .htaccess                Protege la configuración
web-preview/                     La misma web para ver en local con doble clic en index.html (sin envío a Odoo)
```

Para cambiar un texto: editar `src/build.py` y ejecutar `python3 src/build.py` (producción) y `python3 src/build.py --preview` (vista previa).

## Rendimiento y SEO medidos (Lighthouse 12, móvil con 4G lenta simulada)

| Página | Rendimiento | Accesibilidad | Buenas prácticas | SEO | LCP |
|---|---|---|---|---|---|
| Home | 99 | 100 | 100 | 100 | 2,0 s |
| Berilio Full Panoramic | 100 | 100 | 100 | 100 | 1,6 s |
| Berilio Pro | 100 | 100 | 100 | 100 | 1,7 s |
| Normativa | 100 | 100 | 100 | 100 | 1,5 s |

En escritorio: 100 en las cuatro categorías y LCP de 0,4 a 0,6 s. CLS 0 y TBT 0 ms. La home pesa unos 210 KB antes de llegar al configurador.

Para mantener estas cifras en el hosting:
- Activar compresión **Brotli o gzip** para HTML, CSS, JS, SVG y JSON.
- Activar **HTTP/2 o HTTP/3** y HTTPS.
- Cachear `/assets/` un año (`Cache-Control: public, max-age=31536000, immutable`) y el HTML con `no-cache`.
- Servir las URL limpias (`/pistas/berilio-pro/`) y hacer las redirecciones 301 de las URL antiguas que se indican en `01-analisis-y-estrategia-seo.md`.

## Sobre el modelo 3D
Las tres pistas se generan por código a partir de vuestros renders y de las medidas reglamentarias:
- 20 × 10 m de juego.
- Fondos de 3 m de cristal más 1 m de malla.
- Cristales laterales escalonados de 3 m y 2 m.
- Malla central con dos accesos por lado.

Cada modelo conserva su estructura y su iluminación característica. Si tenéis los **modelos 3D de fabricación** (SolidWorks, Inventor, SketchUp, Rhino, 3ds Max…), se pueden exportar a **GLB** y cargarlos en el mismo visor para una fidelidad del 100 %, con pernos, perfiles reales y logotipos incluidos.
