# GIMPADEL – Estado y pendientes (actualizado 14/12/2026)

## Dónde está todo
- **Código y web:** GitHub privado `HIH1985/gimpadel-web.` (rama `main`). Cada envío a `main` publica solo en https://pruebas.gimpadel.com (GitHub Actions → FTP, credenciales en *Settings → Secrets → Actions*: FTP_SERVER, FTP_USERNAME, FTP_PASSWORD).
- **Vista previa en Claude:** artifact «GIMPADEL – vista previa nueva web».
- **Historial de versiones:** `VERSIONES.md` (v1 … v38). Las etiquetas git (vNN-…) están en la copia local; en GitHub va el historial completo de commits.
- **Generador:** `python3 src/build.py` → `web/` (producción) · `--preview` → `web-preview/` · `--idiomas` → los 7 idiomas.
- **Clave de Odoo:** NUNCA en git. Va solo en el servidor, en `api/odoo-config.php` (plantilla: `web/api/odoo-config.sample.php`).

## Servidor de pruebas (en curso)
- [x] Subdominio `pruebas.gimpadel.com` creado en Plesk (VPS Arxanet 5.175.47.253, Plesk Obsidian, AlmaLinux).
- [x] Registro DNS A `pruebas → 5.175.47.253` en el panel de Arxanet (ya resuelve, 14/12 16:37).
- [x] Usuario FTP `webpruebas` limitado a `/pruebas.gimpadel.com` y claves en GitHub. Primera subida OK (381 archivos).
- [ ] Certificado Let's Encrypt en Plesk (pruebas.gimpadel.com → Certificados SSL/TLS → Instalar gratuito) cuando el DNS termine de propagar.
- [x] Velocidad medida en pruebas (Lighthouse): móvil 89–96, PC 100, LCP móvil 1,7 s, 274 KB (actual: 68 móvil, LCP 8,1 s, 872 KB). Caché del navegador activa (v41).
- [ ] Subir una vez `api/odoo-config.php` con la API key por el gestor de archivos de Plesk y probar el formulario → CRM.
- [ ] Probar el vídeo de YouTube en pruebas (error 153 corregido en v36).

## Pendientes de decisión / información
- [ ] Revisión de los textos legales por el asesor.
- [ ] Certificado ISO (ADOK): ¿a nombre de GIMPADEL o de ARHAM SOLUCIONES Y PROYECTOS S.L.?
- [ ] Google Tag Manager de la web actual (GTM-PHR38JFB): revisar qué contiene (Ads, píxel de Meta, conversiones…) antes del lanzamiento. Ahora la web nueva solo carga GA4 G-YDD6137NQ5 tras aceptar cookies.
- [ ] Renders/archivos de la iluminación LED lineal para Pro y Panoramic.
- [ ] Fecha y descripción del vídeo de fabricación (datos estructurados VideoObject).
- [ ] Lista real de países (cifras «+20 países») y frases de detalle de las cifras.
- [ ] Rangos de precio para un artículo «¿Cuánto cuesta una pista de pádel?».
- [ ] ¿Se puede nombrar Be One (Boadilla)?
- [ ] Antiguos: datos del sistema LED / marca onCourt, membrana 650 vs 700 g/m², diferencias de ficha de Line Club, fotos de banco/papelera/marcador, revisión nativa de alemán y ruso.

## Antes de lanzar
- [x] Redirecciones 301 de las 113 URL de la web anterior (v43, comprobadas una a una).
- [ ] Acceso a Google Search Console de gimpadel.com (ver qué páginas y búsquedas traen tráfico) y exportar las 1.000 URL con más clics.
- [ ] Decidir si crear páginas propias de proyectos (la web anterior tenía 10 fichas de proyecto; ahora redirigen a la portada).
- [ ] Día del lanzamiento: quitar noindex, enviar sitemap en Search Console, comprobar redirecciones en el servidor real y vigilar errores 404 durante 4–6 semanas.
- [ ] Día del lanzamiento: copiar `api/odoo-config.php` de pruebas.gimpadel.com/api/ a la carpeta api/ de gimpadel.com (no va en GitHub ni en la subida automática). Odoo conectado en pruebas el 15/12/2026 (JSON-2, arhamsyp.odoo.com, lead de prueba id 2750).
- [ ] Firmas de Navidad (/firmas-navidad/): borrar después de las fiestas (página noindex, no estorba).
- [ ] Ejecutar `--idiomas` y traducir lo nuevo (blog, contacto, legales, cookies, cifras, pilares).
- [ ] Redirigir los posts antiguos en EN/IT/FR.
- [ ] Datos de contacto confirmados: WhatsApp +34 747 74 94 60 · sales@gimpadel.com (también email de privacidad).
- [ ] Panel de administración (decidido 17/12/2026: se monta al lanzar en gimpadel.com, no antes):
  - Sveltia CMS en gimpadel.com/admin, alojado en el propio Plesk (sin cuentas nuevas).
  - Entrada con la cuenta de GitHub que ya existe, mediante un pequeño PHP de OAuth en Plesk.
  - Pasar a archivos de contenido editables: blog, proyectos, preguntas frecuentes, datos de producto y textos principales.
  - Al guardar en el panel, la GitHub Action regenera y sube la web sola. Probar primero en pruebas.gimpadel.com.
- [ ] Mantenimiento: confirmar en Plesk que las actualizaciones automáticas (sistema, PHP, SSL Let's Encrypt) están activas.
