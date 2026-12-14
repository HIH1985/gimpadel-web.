# -*- coding: utf-8 -*-
# Páginas legales: aviso legal (LSSI-CE art. 10), política de privacidad (RGPD + LOPDGDD) y política de cookies.
# Datos del titular tomados del aviso legal de la web anterior (gimpadel.com/aviso-legal/).
# ⚠ Textos base: deben revisarlos el asesor legal / DPO de la empresa antes de publicar.

TITULAR = {
    'razon': 'ARHAM SOLUCIONES Y PROYECTOS S.L.', 'cif': 'B24674590',
    'domicilio': 'C/ Hospicio, 4 Bajo – 24003 León (España)',
    'registro': 'Registro Mercantil de León, Tomo 1284, Folio 185, Inscripción 1.ª, Hoja LE-23275',
    'email_rgpd': 'sales@gimpadel.com',   # confirmado por GIMPADEL (llega al CRM de Odoo)
}

# Primera capa informativa (AEPD) que se muestra junto a cada formulario
def rgpd_capa(pg):
    return (f'<p class="rgpd1"><b>Responsable:</b> {TITULAR["razon"]} (GIMPADEL). <b>Finalidad:</b> atender tu solicitud y enviarte el presupuesto. '
            f'<b>Legitimación:</b> tu consentimiento y la aplicación de medidas precontractuales. <b>Destinatarios:</b> no se ceden datos a terceros, salvo obligación legal; '
            f'proveedores de CRM y alojamiento como encargados del tratamiento. <b>Derechos:</b> acceso, rectificación, supresión y otros, como se explica en la '
            f'<a href="{pg.u("politica-de-privacidad/")}">política de privacidad</a>.</p>')

LEGAL_CSS = """
.rgpd1{font-size:.72rem;line-height:1.45;color:var(--mut);margin:2px 0 0}.rgpd1 a{text-decoration:underline}.dark .rgpd1,.sum .rgpd1{color:var(--mut)}
.legal .prose h2{font-size:1.35rem;margin-top:2.2rem}.legal .prose table{width:100%%;border-collapse:collapse;font-size:.9rem;margin:1rem 0}
.legal .prose th,.legal .prose td{border-bottom:1px solid var(--line);padding:9px 10px;text-align:left;vertical-align:top}.legal .prose a{text-decoration:underline}
.vnote{margin-top:8px;color:#9aa1ab;font-size:.78rem}
"""
CSS += LEGAL_CSS

def _legal_page(path, nav_name, title, desc, h1, cuerpo):
    pg = Page(path)
    body = f"""{header(pg, 'legal', solid=True)}
<main id="main">
<section class="ph-hero" style="padding-bottom:48px"><div class="w"><nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span>{nav_name}</nav>
<h1 style="font-size:clamp(2rem,4vw,3rem)">{h1}</h1><p class="upd" style="color:#b6bcc6">Última actualización: <time datetime="{TODAY}">{fecha_es(TODAY)}</time></p></div></section>
<section class="legal"><div class="w prose">{cuerpo(pg)}</div></section>
</main>
{footer(pg)}
{BASE_JS}
</body></html>"""
    return pg, head(pg, title, desc, [crumbs_ld(pg, [('Inicio', ''), (nav_name, pg.path)])]) + body

def page_aviso_legal():
    T = TITULAR
    def c(pg): return f"""
<h2>1. Datos identificativos</h2>
<p>En cumplimiento del artículo 10 de la Ley 34/2002, de Servicios de la Sociedad de la Información y de Comercio Electrónico (LSSI-CE), se informa de que este sitio web, gimpadel.com, es titularidad de:</p>
<table><tbody>
<tr><th scope="row">Titular</th><td>{T['razon']} (marca comercial GIMPADEL)</td></tr>
<tr><th scope="row">CIF</th><td>{T['cif']}</td></tr>
<tr><th scope="row">Domicilio</th><td>{T['domicilio']}</td></tr>
<tr><th scope="row">Datos registrales</th><td>{T['registro']}</td></tr>
<tr><th scope="row">Contacto</th><td><a href="mailto:{EMPRESA['email']}">{EMPRESA['email']}</a> · {EMPRESA['tel']}</td></tr>
</tbody></table>
<h2>2. Objeto y condiciones de uso</h2>
<p>Este sitio web informa sobre los productos y servicios de GIMPADEL: diseño, fabricación, instalación y mantenimiento de pistas de pádel, cubiertas, plataformas y accesorios. El acceso es gratuito e implica la aceptación de estas condiciones. El usuario se compromete a hacer un uso lícito del sitio y de sus contenidos, sin dañar su funcionamiento ni la seguridad de sus sistemas.</p>
<h2>3. Propiedad intelectual e industrial</h2>
<p>Los textos, imágenes, renders, planos, vídeos, logotipos, marcas y el diseño del sitio son propiedad de {T['razon']} o de terceros que han autorizado su uso. Queda prohibida su reproducción, distribución o transformación sin autorización expresa. Las marcas de terceros (por ejemplo, de nuestros partners) pertenecen a sus respectivos titulares.</p>
<h2>4. Información y precios</h2>
<p>La información técnica y comercial del sitio es orientativa. Las características definitivas, plazos y precios de cada proyecto se fijan en el presupuesto y en el contrato correspondientes. Las imágenes generadas por el configurador 3D son una representación aproximada.</p>
<h2>5. Responsabilidad y enlaces</h2>
<p>GIMPADEL no se responsabiliza de los daños derivados de un uso indebido del sitio ni de los contenidos de sitios de terceros enlazados (por ejemplo, YouTube, WhatsApp o redes sociales), sobre los que no tiene control.</p>
<h2>6. Protección de datos y cookies</h2>
<p>El tratamiento de datos personales se rige por la <a href="{pg.u('politica-de-privacidad/')}">política de privacidad</a>, y el uso de cookies por la <a href="{pg.u('politica-de-cookies/')}">política de cookies</a>.</p>
<h2>7. Legislación aplicable</h2>
<p>Estas condiciones se rigen por la legislación española. Para cualquier controversia, las partes se someten a los juzgados y tribunales que correspondan conforme a la ley.</p>"""
    return _legal_page('aviso-legal/', 'Aviso legal', 'Aviso legal | GIMPADEL', f'Aviso legal del sitio web de GIMPADEL ({T["razon"]}): datos identificativos, condiciones de uso y propiedad intelectual.', 'Aviso legal', c)

def page_privacidad():
    T = TITULAR
    def c(pg): return f"""
<h2>1. Responsable del tratamiento</h2>
<p><b>{T['razon']}</b> (GIMPADEL) · CIF {T['cif']} · {T['domicilio']} · Email: <a href="mailto:{T['email_rgpd']}">{T['email_rgpd']}</a></p>
<h2>2. Qué datos tratamos</h2>
<p>Los que nos facilitas en los formularios del configurador 3D y de contacto: nombre, empresa o club, email, teléfono, país, mensaje y la configuración de pista elegida (con la imagen 3D generada). No recogemos datos especialmente protegidos. Si nos escribes por WhatsApp o email, tratamos los datos de esa conversación.</p>
<h2>3. Finalidades y base legal</h2>
<table><thead><tr><th>Finalidad</th><th>Base legal</th></tr></thead><tbody>
<tr><td>Atender tu solicitud de presupuesto, información o distribución y hacer el seguimiento comercial de la misma</td><td>Aplicación de medidas precontractuales a petición tuya (art. 6.1.b RGPD) y tu consentimiento (art. 6.1.a RGPD)</td></tr>
<tr><td>Gestionar la relación con clientes y distribuidores (contratos, instalación, postventa)</td><td>Ejecución de un contrato (art. 6.1.b RGPD)</td></tr>
<tr><td>Cumplir obligaciones legales (fiscales, contables)</td><td>Obligación legal (art. 6.1.c RGPD)</td></tr>
<tr><td>Prevenir el abuso de los formularios (límite de envíos por dirección IP)</td><td>Interés legítimo en la seguridad del sitio (art. 6.1.f RGPD)</td></tr>
</tbody></table>
<p>No tomamos decisiones automatizadas ni elaboramos perfiles con tus datos. Solo te enviaremos comunicaciones comerciales si nos das tu consentimiento expreso para ello.</p>
<h2>4. Plazo de conservación</h2>
<p>Conservamos los datos de las solicitudes el tiempo necesario para atenderlas y, si no llegan a convertirse en un proyecto, como máximo 2 años desde el último contacto. Los datos de clientes se conservan mientras dure la relación y, después, durante los plazos legales de prescripción.</p>
<h2>5. Destinatarios</h2>
<p>No cedemos tus datos a terceros, salvo obligación legal. Para prestar el servicio contamos con proveedores que actúan como encargados del tratamiento, con contrato conforme al art. 28 RGPD:</p>
<ul><li><b>CRM (Odoo):</b> gestión de solicitudes y clientes.</li><li><b>Alojamiento web</b> del sitio y de los formularios.</li><li><b>Google Analytics (Google Ireland Ltd.):</b> estadísticas de uso de la web, solo si aceptas las cookies de analítica.</li>
<li><b>Distribuidores oficiales de GIMPADEL</b> en tu país, solo si tu solicitud procede de su zona y es necesario para atenderla.</li></ul>
<p>Si contactas por <b>WhatsApp</b>, la comunicación pasa por los servidores de WhatsApp (Meta), sujetos a su propia política de privacidad.</p>
<h2>6. Tus derechos</h2>
<p>Puedes ejercer tus derechos de acceso, rectificación, supresión, oposición, limitación del tratamiento y portabilidad, y retirar tu consentimiento en cualquier momento, escribiendo a <a href="mailto:{T['email_rgpd']}">{T['email_rgpd']}</a> o por correo postal a la dirección indicada, identificándote adecuadamente. Si consideras que no hemos atendido correctamente tu solicitud, puedes presentar una reclamación ante la Agencia Española de Protección de Datos (aepd.es).</p>
<h2>7. Seguridad</h2>
<p>Aplicamos medidas técnicas y organizativas adecuadas: conexión cifrada (HTTPS), acceso restringido al CRM, credenciales protegidas en el servidor y control de envíos para evitar el abuso de los formularios.</p>"""
    return _legal_page('politica-de-privacidad/', 'Política de privacidad', 'Política de privacidad | GIMPADEL', 'Política de privacidad de GIMPADEL: qué datos tratamos, para qué, durante cuánto tiempo y cómo ejercer tus derechos (RGPD).', 'Política de privacidad', c)

def page_cookies():
    def c(pg): return f"""
<h2>1. ¿Qué son las cookies?</h2>
<p>Son pequeños archivos que un sitio web guarda en tu navegador para recordar información sobre tu visita.</p>
<h2>2. Cookies que usa este sitio</h2>
<p>Las fuentes tipográficas, las imágenes y el configurador 3D se sirven desde nuestro propio servidor y no instalan cookies. Solo usamos <b>cookies de analítica de Google Analytics</b>, y únicamente si las aceptas en el aviso que aparece en tu primera visita. Si las rechazas o no respondes, no se instalan.</p>
<table><thead><tr><th>Cookie</th><th>Titular</th><th>Finalidad</th><th>Duración</th></tr></thead><tbody>
<tr><td>_ga</td><td>Google (Google Analytics 4)</td><td>Distinguir visitantes de forma anónima para obtener estadísticas de uso</td><td>2 años</td></tr>
<tr><td>_ga_&lt;id&gt;</td><td>Google (Google Analytics 4)</td><td>Mantener el estado de la sesión para las estadísticas</td><td>2 años</td></tr>
</tbody></table>
<p>La IP se anonimiza. Google puede tratar estos datos fuera del Espacio Económico Europeo con las garantías previstas en el RGPD (Marco de Privacidad de Datos UE-EE. UU.). Tu elección se guarda en tu navegador (almacenamiento local, sin cookie) durante 12 meses; después te lo volveremos a preguntar.</p>
<h2>3. Contenidos de terceros que solo se cargan si tú lo pides</h2>
<table><thead><tr><th>Servicio</th><th>Cuándo se carga</th><th>Más información</th></tr></thead><tbody>
<tr><td>YouTube (modo de privacidad mejorada, youtube-nocookie.com)</td><td>Solo al pulsar el botón de reproducir un vídeo</td><td>Política de privacidad de Google</td></tr>
<tr><td>WhatsApp</td><td>Solo al pulsar un botón de WhatsApp (se abre la aplicación o web de WhatsApp)</td><td>Política de privacidad de WhatsApp</td></tr>
</tbody></table>
<p>Al reproducir un vídeo, YouTube puede almacenar información en tu navegador conforme a su propia política. Si no lo deseas, no reproduzcas el vídeo.</p>
<h2>4. Cómo cambiar tu elección</h2>
<p>Puedes cambiar o retirar tu consentimiento en cualquier momento desde el enlace <a href="#" data-ck>Configurar cookies</a> (también en el pie de todas las páginas). Si las rechazas, eliminamos las cookies de Google Analytics de tu navegador. También puedes bloquearlas o borrarlas desde la configuración de tu navegador (Chrome, Safari, Firefox, Edge).</p>
<h2>5. Cambios</h2>
<p>Si incorporamos nuevas herramientas, actualizaremos esta política y te pediremos el consentimiento antes de instalarlas.</p>"""
    return _legal_page('politica-de-cookies/', 'Política de cookies', 'Política de cookies | GIMPADEL', 'Política de cookies de GIMPADEL: solo usamos Google Analytics si lo aceptas. Cómo cambiar tu elección e información sobre YouTube y WhatsApp.', 'Política de cookies', c)

def legal_pages():
    return [page_aviso_legal(), page_privacidad(), page_cookies()]
