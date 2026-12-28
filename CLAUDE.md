# Web de GIMPADEL: instrucciones para Claude

Este archivo lo lee Claude al empezar cada sesión. Resume cómo está hecha la web y las reglas del cliente.

## Quién y qué
- GIMPADEL, fabricante de pistas de pádel en León (España). Sociedad: ARHAM SOLUCIONES Y PROYECTOS S.L.
- Responde **siempre en español**.
- Objetivo: la web mejor posicionada del sector en el mundo (velocidad, SEO clásico, SEO para IA).
- Contacto público: WhatsApp +34 747 74 94 60 · sales@gimpadel.com.

## Cómo está hecha
- Web estática generada con Python: `python3 src/build.py`. Escribe en `web/`, que es la carpeta de producción.
- Otros comandos:
  - `python3 src/build.py --preview` genera `web-preview/` (rutas relativas, para la vista previa).
  - `python3 src/build.py --idiomas` genera los 7 idiomas. Las traducciones están en `src/i18n/<idioma>.tsv`; `python3 src/i18n.py extract` lista lo que falta.
- Fuentes:
  - `src/build.py`: inicio, fichas de modelo, normativa, configurador, `llms.txt`, `llms-full.txt`, `robots.txt` y sitemap.
  - `src/soluciones.py`: cubiertas, plataformas, accesorios y contacto.
  - `src/blog.py`: artículos del blog.
  - `src/legal.py`: textos legales.
  - `src/redirecciones.py`: redirecciones de la web antigua.
- En las cadenas CSS de `build.py`, que se formatean con `%`, cada `%` literal se escribe `%%`. El HTML del configurador no se formatea con `%`.
- Configurador 3D:
  - fuente en `web/assets/js/configurador3d.js` (three.js);
  - tras cambiarlo hay que regenerar `configurador3d.bundle.js` con esbuild (formato iife, minificado);
  - modelos CAD en `web/assets/models/*.glb`.
- Imágenes: se generan con la clave interna del `manifest.json`, pero se publican con un nombre SEO (`src/img_alias.json`, p. ej. `proyecto-olama-leon` → `pistas-padel-olama-leon`). `write()` traduce las rutas y añade `?v=<huella>` para que un cambio de foto se vea al momento aunque el navegador guarde caché 30 días. Una imagen nueva: nombre descriptivo con «pista(s)-padel» y lugar o modelo, y texto alternativo descriptivo (si falta, `alt_def()` lo genera para proyectos). El sitemap incluye las imágenes.
- Formulario → Odoo con `web/api/odoo-lead.php`. La clave vive solo en el servidor, en `api/odoo-config.php`, que no va a git ni a FTP. Odoo recibe los valores en español.

## Publicar
1. Cada cambio sube de versión:
   - una fila nueva en `VERSIONES.md` (`vNN-nombre | fecha | qué cambia`);
   - un commit;
   - un tag `vNN-nombre`.
2. `git push origin main` despliega solo en **pruebas.gimpadel.com** (GitHub Action `pruebas.yml`, por FTPS con los secretos de GitHub). La carpeta `lab/` no se despliega.
3. Compruebo el cambio con Playwright (capturas a 1440 y 390 px, sin errores de JS) antes de dar nada por hecho.
4. Producción www.gimpadel.com: el día del lanzamiento:
   - quitar `noindex`;
   - dar de alta en Search Console y Bing Webmaster;
   - ejecutar `python3 src/indexnow.py`.

## Reglas del cliente
- No cambiar colores de forma global: se cambian módulo a módulo.
- Credenciales (FTP, Odoo) nunca en el chat ni en git.
- No nombrar a Velar Sports ni usar sus logos o planos. Las cubiertas ponen «Fabricación: Portugal».
- Nada de logos de terceros (onCourt, AC PADEL) en recortes ni en la web.
- Ni caras de personas sin permiso, ni precios o datos de clientes de los presupuestos.
- Títulos y descripciones de cada página: títulos de unos 60 caracteres como máximo y descripciones de unos 160, con mayúscula solo donde la pide el español, y sin dos páginas compitiendo por la misma búsqueda.
- Los datos técnicos tienen que coincidir en toda la web: fichas, configurador, normativa, blog, `llms.txt` y `llms-full.txt`.

## Datos de producto vigentes
- Modelos: Berilio Pro (montantes), Berilio Panoramic, Berilio Full Panoramic (sin pilares en las esquinas).
- Iluminación (8 ud; en pista individual, 4):
  - 200 W · 579 lx · Clase II
  - 240 W · 697 lx · Clase II (por defecto)
  - 320 W · 788 lx · Clase I
  - perimetral · 1.000 lx · Clase I: rectángulo suspendido, sin báculos
- Césped por fabricante:

  | Fabricante | Colores |
  |---|---|
  | Mondo | azul, verde, teja, negro, rojo, bitono (claro en la zona de saque, oscuro en el centro) |
  | ACT Sport | azul, negro, rojo, teja, violeta, verde |
  | Realturf | azul, negro, rojo, teja, violeta, azul navy, gris, verde |

- Vidrio: 10 mm, 12 mm, 6+6 mm, Acoustic.
- Extras: SmartPadel, protecciones y bancos (estos dos marcados por defecto).
