# -*- coding: utf-8 -*-
# Blog de GIMPADEL: índice en /blog-pistas-de-padel/ (misma URL que la web anterior) y artículos en /blog-pistas-de-padel/<slug>/
# Se ejecuta dentro de build.py (exec), igual que soluciones.py.
# En los cuerpos, {{u:ruta}} se sustituye por el enlace relativo correcto (pg.u).

BLOG = 'blog-pistas-de-padel/'

BLOG_CSS = """
.bgh{display:grid;grid-template-columns:1.15fr .85fr;gap:28px;margin-top:8px}
.bgc{display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);border-radius:20px;overflow:hidden;transition:box-shadow .3s,transform .3s;color:inherit}
.bgc:hover{box-shadow:0 18px 40px rgba(10,10,11,.08);transform:translateY(-3px)}
.bgc .im{aspect-ratio:16/9;overflow:hidden;background:var(--bg)}.bgc .im img{width:100%%;height:100%%;object-fit:cover;transition:transform .5s}.bgc:hover .im img{transform:scale(1.04)}
.bgc .tx{padding:22px 24px 24px;display:flex;flex-direction:column;flex:1}.bgc h2,.bgc h3{font-size:1.25rem;margin:.4rem 0 .5rem;line-height:1.25}.bgc p{color:var(--mut);font-size:.93rem}
.bgc .mt{margin-top:auto;padding-top:14px;font-size:.8rem;color:var(--mut);display:flex;gap:12px}.bgk{font-size:.74rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--steel)}
.bgc.big h2{font-size:clamp(1.5rem,2.4vw,2rem)}.bgc.big .im{aspect-ratio:16/10}
.bgs{display:grid;gap:28px}.bgs .bgc{flex-direction:row}.bgs .bgc .im{width:42%%;aspect-ratio:auto;flex:none}.bgs .bgc h3{font-size:1.08rem}
.bgg{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:28px}
.bgf{display:flex;gap:8px;flex-wrap:wrap;margin-top:22px}.bgf button{font:inherit;cursor:pointer;background:none;padding:.45rem .9rem;border:1px solid rgba(255,255,255,.25);border-radius:999px;font-size:.82rem;color:#d5d9df;transition:background .2s,color .2s}.bgf button:hover{border-color:#9fd8f3}.bgf button[aria-pressed=true]{background:#fff;color:#0a0a0b;border-color:#fff}.bgc[hidden]{display:none!important}.bgc .mt{display:flex;flex-wrap:wrap;gap:4px 12px}
.art{display:grid;grid-template-columns:minmax(0,1fr) 260px;gap:56px;align-items:start}
.art .prose{max-width:none}.art .prose h2{scroll-margin-top:90px}.art .prose table{width:100%%;border-collapse:collapse;margin:1rem 0 1.4rem;font-size:.93rem}
.art .prose th,.art .prose td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}.art .prose thead th{background:var(--bg);font-weight:700}
.art .prose a:not(.btn){color:var(--steel);text-decoration:underline;text-underline-offset:3px}.bgc .im picture,.ahero picture{display:block;height:100%%}
.tldr{background:var(--bg);border-left:4px solid var(--cyan);border-radius:0 16px 16px 0;padding:20px 24px;margin:0 0 28px}.tldr>b{display:block;font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;color:#3f66a5;margin-bottom:6px}
.tldr ul{margin:0;padding-left:1.1rem}.tldr li{margin-bottom:.35rem!important}
.toc{position:sticky;top:96px;border:1px solid var(--line);border-radius:18px;padding:20px 22px;font-size:.88rem}.toc b{display:block;font-size:.74rem;letter-spacing:.12em;text-transform:uppercase;color:var(--mut);margin-bottom:10px}
.toc ol{padding-left:1.1rem;display:grid;gap:8px}.toc a{color:var(--ink)}.toc a:hover{color:var(--steel)}
.toc .tcta{display:block;margin-top:18px;padding:16px;border-radius:14px;background:var(--k);color:#fff;font-weight:700;font-size:.9rem}.toc .tcta span{display:block;font-weight:400;color:#b6bcc6;font-size:.8rem;margin-top:4px}
.ahero{margin:0 0 28px;border-radius:20px;overflow:hidden;aspect-ratio:16/8}.ahero img{width:100%%;height:100%%;object-fit:cover}
.afg{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:1.4rem 0 1.8rem}.afi{margin:0}.afi picture{display:block;border-radius:16px;overflow:hidden;aspect-ratio:2/3}.afi img{width:100%%;height:100%%;object-fit:cover}.afi figcaption{font-size:.82rem;color:var(--mut);margin-top:8px}@media(max-width:640px){.afg{grid-template-columns:1fr}}
.acta{margin:36px 0 8px;padding:28px;border-radius:20px;background:var(--k);color:#fff;display:flex;justify-content:space-between;align-items:center;gap:18px;flex-wrap:wrap}
.acta h3{margin:0;font-size:1.3rem;color:#fff}.acta p{margin:4px 0 0!important;color:#b6bcc6!important;font-size:.92rem}
.ameta{display:flex;gap:14px;flex-wrap:wrap;font-size:.85rem;color:#b6bcc6;margin-top:18px}
@media(max-width:1000px){.art{grid-template-columns:minmax(0,1fr)}.art .prose table{display:block;overflow-x:auto}.toc{position:static}.bgh{grid-template-columns:1fr}.bgg{grid-template-columns:1fr 1fr}}
@media(max-width:640px){.bgg{grid-template-columns:1fr}.bgs .bgc{flex-direction:column}.bgs .bgc .im{width:100%%;aspect-ratio:16/9}.ahero{aspect-ratio:16/10}}
"""
CSS += BLOG_CSS

# ---------------------------------------------------------------- ARTÍCULOS
# antiguo: URL de la web anterior (para la redirección 301). pub: fecha de publicación original o nueva.
ARTICULOS = [
dict(slug='padelta-campeon-one-point-challenge-tour', cat='Noticias', img='noticia-opct-campeones', min=3, pub='2026-12-21',
 titulo='Padelta, partner de GIMPADEL, gana la One Point Challenge Tour', seo='Padelta gana la One Point Challenge Tour | GIMPADEL',
 h1='Nuestro partner en Suiza, <em>campeón del mundo</em> en Múnich',
 desc='José Manuel Blánquez Montoya, de Padelta Academy, partner estratégico de GIMPADEL en Suiza, gana en Múnich la World Final de la One Point Challenge Tour.',
 resumen=['<b>José Manuel Blánquez Montoya</b>, director de la <b>Padelta Academy</b>, y el entrenador de Padelta <b>David Antolín</b> ganaron en <b>Múnich</b> la <b>World Final de la One Point Challenge Tour</b>.',
          'Son <b>un leonés y un almeriense</b> que han hecho su carrera deportiva dentro del proyecto suizo de Padelta.',
          'En la One Point Challenge Tour un solo punto decide cada eliminatoria: no hay segunda oportunidad. En juego, <b>100.000 euros</b> en premios.',
          '<b>Padelta</b> es nuestro partner estratégico en Suiza: su red de clubes por todo el país juega sobre pistas GIMPADEL.'],
 cuerpo='''
<h2 id="la-victoria">Un punto, ninguna segunda oportunidad</h2>
<p>El sábado 19 de diciembre, en <b>Múnich</b>, <b>José Manuel Blánquez Montoya</b> y <b>David Antolín</b>, de Padelta, se proclamaron campeones de la <b>World Final de la One Point Challenge Tour (OPCT)</b>. La OPCT es un formato único: <b>cada eliminatoria se decide a un solo punto</b>, sin margen de error, con <b>100.000 euros</b> en juego.</p>
<div class="afg">{{img:noticia-opct-salida|José y David, con la equipación de Padelta, salen a la pista en Múnich.}}{{img:noticia-opct-cheque|José Blánquez con el trofeo y el cheque de 100.000 € de campeones del mundo.}}</div>
<p>Les bastaron <b>cinco puntos</b> para ser campeones del mundo. Padelta forma parte de este circuito internacional, y la victoria es también un orgullo para todos los que trabajamos con ellos.</p>
<h2 id="la-historia">Del primer empleado al título mundial</h2>
<p>Como contó Yannick Moser, cofundador de Padelta, en <a href="https://www.linkedin.com/feed/update/urn:li:ugcPost:7540828474022731778/" rel="noopener" target="_blank">su publicación en LinkedIn</a>, José fue el <b>primer empleado</b> de Padelta hace casi seis años, cuando el proyecto era «una idea con más valor que plan». Hoy dirige la <b>Padelta Academy</b>, con <b>25 entrenadores</b>.</p>
<h2 id="leon-almeria">De León y Almería a Suiza</h2>
<p>La pareja campeona es, además, muy nuestra: <b>un leonés y un almeriense</b> que han desarrollado su carrera deportiva en Suiza dentro del proyecto de Padelta, entrenando y dando clase en clubes equipados con pistas fabricadas en León. Que el talento español del pádel crezca en Suiza, sobre pistas GIMPADEL, es la mejor muestra de lo que significa esta alianza.</p>
<p>Una historia de suizos y españoles que han acabado creando su propio idioma entre el alemán, el suizo alemán y el español. Y, como dice José, el resultado es «nada malo».</p>
<h2 id="padelta-gimpadel">Padelta y GIMPADEL: partners estratégicos en Suiza</h2>
<p><b>Padelta</b> es uno de los grandes operadores de pádel indoor de Suiza y nuestro <b>partner estratégico</b> en el país. Juntos hemos equipado <b>muchos clubes por toda Suiza</b> con pistas fabricadas en León por GIMPADEL. Algunos ejemplos:</p>
<ul>
<li><b>Padelta Arosa</b>, una Berilio Full Panoramic sobre plataforma flotante en el lago.</li>
<li><b>Padelta Milandia</b> y <b>Padelta Puls 5</b>, en Zúrich.</li>
<li><b>Padelta Chur City</b>, <b>Padelta Baden City</b>, <b>Padelta St. Gallen</b> y <b>Padelta Thun</b>, centros indoor multipista.</li>
</ul>
<p>Puedes ver estos y otros clubes en nuestros <a href="{{u:proyectos-pistas-padel/}}">proyectos</a> o en el <a href="{{u:#internacional}}">mapa de países</a>. ¡Enhorabuena, José, David y todo el equipo de Padelta!</p>
<p>¿Quieres que tu club sea el siguiente? Diseña tu pista en el <a href="{{u:#configurador}}">configurador 3D</a> o descubre los modelos <a href="{{u:pistas/berilio-pro/}}">Berilio Pro</a>, <a href="{{u:pistas/berilio-panoramic/}}">Berilio Panoramic</a> y <a href="{{u:pistas/berilio-full-panoramic/}}">Berilio Full Panoramic</a>.</p>''',
 faq=[('¿Quién ha ganado la World Final de la One Point Challenge Tour?', 'José Manuel Blánquez Montoya, director de la Padelta Academy, y el entrenador David Antolín ganaron la World Final de la One Point Challenge Tour en Múnich el 19 de diciembre de 2026. Son un leonés y un almeriense que han hecho su carrera deportiva en el proyecto suizo de Padelta.'),
      ('¿Qué relación tiene Padelta con GIMPADEL?', 'Padelta es el partner estratégico de GIMPADEL en Suiza. Juntos han equipado muchos clubes por toda Suiza con pistas de pádel GIMPADEL, como Padelta Arosa, Milandia, Puls 5, Chur City, Baden City, St. Gallen o Thun.')]),
dict(slug='premios-gimpadel-padelcyl-fele', cat='Noticias', img='premios-gimpadel', min=3, pub='2026-12-18',
 titulo='GIMPADEL recibe las menciones especiales de Padelcyl y FELE', seo='Menciones especiales de Padelcyl y FELE para GIMPADEL',
 h1='GIMPADEL, <em>doble mención especial</em> en Castilla y León',
 desc='La Federación de Pádel de Castilla y León y FELE (Empresas de León) reconocen a GIMPADEL, fabricante leonés de pistas de pádel, con dos menciones especiales.',
 resumen=['La <b>Federación de Pádel de Castilla y León</b> entregó a GIMPADEL la <b>Mención Especial 2025</b> en la Gala Padelcyl 2026.',
          '<b>FELE · Empresas de León</b> distinguió a ARHAM Soluciones y Proyectos S.L. (GIMPADEL) con la <b>Mención Especial Sector Servicios</b> en el XXXIV Día de la Empresa.',
          'Ambos reconocimientos se suman al premio <b>Best Padel Club in Italy</b> de los Italian Padel Awards, logrado por Padel Arena Perugia con pistas GIMPADEL.'],
 cuerpo='''
<h2 id="padelcyl">Mención Especial 2025 de la Federación de Pádel de Castilla y León</h2>
<p>En la <b>Gala Padelcyl 2026</b>, la Federación de Pádel de Castilla y León reconoció a GIMPADEL con la <b>Mención Especial 2025</b>. La gala reúne cada año a jugadores, clubes, técnicos y empresas que impulsan el pádel en la comunidad.</p>
<p>Para un fabricante nacido en León, que la federación de nuestra tierra valore el trabajo hecho en sus clubes es especialmente importante: muchas de nuestras pistas, como las de <a href="{{u:#proyectos}}">Bamvolea León o La Milla del Río</a>, se juegan cada día en Castilla y León.</p>
<h2 id="fele">Mención Especial Sector Servicios de FELE</h2>
<p>La Federación Leonesa de Empresarios (<b>FELE · Empresas de León</b>) celebró su <b>XXXIV Día de la Empresa</b>, en el que ARHAM Soluciones y Proyectos S.L., la empresa que está detrás de GIMPADEL, recibió la <b>Mención Especial Sector Servicios</b>.</p>
<p>Este premio reconoce el crecimiento de una empresa que diseña, fabrica, instala y mantiene pistas de pádel desde León para <a href="{{u:#internacional}}">26 países</a>.</p>
<h2 id="que-significa">Qué significan estos premios para nuestros clientes</h2>
<ul>
<li><b>Fabricación propia y control de calidad:</b> sistema de gestión certificado ISO 9001 e ISO 14001 por ADOK Certificación.</li>
<li><b>Experiencia internacional:</b> pistas en España, Italia, Suiza, Reino Unido, Estados Unidos, Kenia o Australia, entre otros países.</li>
<li><b>Proyectos de referencia:</b> desde el Misano World Circuit hasta Padel Arena Perugia, elegido <b>Best Padel Club in Italy</b> en los Italian Padel Awards.</li>
</ul>
<p>Gracias a la Federación de Pádel de Castilla y León, a FELE y, sobre todo, a los clubes que confían en nosotros. Si estás pensando en tu próximo proyecto, puedes diseñar tu pista en el <a href="{{u:#configurador}}">configurador 3D</a> o ver nuestros modelos <a href="{{u:pistas/berilio-pro/}}">Berilio Pro</a>, <a href="{{u:pistas/berilio-panoramic/}}">Berilio Panoramic</a> y <a href="{{u:pistas/berilio-full-panoramic/}}">Berilio Full Panoramic</a>.</p>''',
 faq=[('¿Qué premios ha recibido GIMPADEL?', 'La Mención Especial 2025 de la Federación de Pádel de Castilla y León (Gala Padelcyl 2026) y la Mención Especial Sector Servicios de FELE en el XXXIV Día de la Empresa. Además, Padel Arena Perugia, equipado con pistas GIMPADEL, fue elegido Best Padel Club in Italy en los Italian Padel Awards.'),
      ('¿Dónde fabrica GIMPADEL sus pistas de pádel?', 'En España, en León, con producción propia y sistema de gestión certificado ISO 9001 e ISO 14001.')]),
dict(slug='pista-panoramica-o-normal', cat='Guías de compra', img='proyecto-requiao-portugal', min=7, pub='2026-12-14',
 titulo='Pista de pádel panorámica o normal: cuál elegir',
 h1='Pista de pádel panorámica o normal: <em>diferencias y cuál elegir</em>',
 desc='Diferencias entre pista de pádel normal (con montantes), panorámica y full panorámica: visibilidad, estructura, juego y cuál elegir para tu club.',
 resumen=['Una pista <b>normal</b> tiene montantes metálicos entre los cristales; una <b>panorámica</b> elimina esos montantes y deja el vidrio limpio.',
          'Una <b>full panorámica</b> va un paso más allá: también elimina los pilares de las esquinas y ofrece visión de 360°.',
          'Las tres son reglamentarias (20 × 10 m) y usan el mismo vidrio templado de 10 o 12 mm.',
          'Elige según el uso: amortizar muchas horas de juego (normal), club premium (panorámica) o pista central y torneos (full panorámica).'],
 cuerpo='''
<h2 id="diferencia">¿Qué diferencia hay entre una pista normal y una panorámica?</h2>
<p>Todas las pistas de pádel reglamentarias miden <b>20 × 10 m</b> y tienen la misma combinación de vidrio y malla. Lo que cambia es <b>cómo se sujeta el vidrio</b>, y eso determina la visibilidad, la estética y el tipo de club al que encaja cada pista.</p>
<ul>
<li><b>Pista normal (con montantes):</b> los cristales se fijan a montantes verticales de acero colocados a lo largo de todo el perímetro. Es la solución más extendida, robusta y económica.</li>
<li><b>Pista panorámica:</b> los cristales se sujetan sin montantes intermedios, enmarcados por una viga perimetral y con pilares solo en las esquinas. El jugador y el público ven la pista a través del vidrio sin cortes.</li>
<li><b>Pista full panorámica:</b> elimina también los pilares de las esquinas. Es el diseño de las pistas centrales de torneo: visión de 360° sin obstáculos.</li>
</ul>
<h2 id="comparativa">Comparativa rápida</h2>
<table><thead><tr><th>Característica</th><th>Normal</th><th>Panorámica</th><th>Full panorámica</th></tr></thead><tbody>
<tr><td>Montantes entre cristales</td><td>Sí, cada 2 m</td><td>No</td><td>No</td></tr>
<tr><td>Pilares en las esquinas</td><td>Sí</td><td>Sí</td><td>No</td></tr>
<tr><td>Visibilidad para el público</td><td>Buena</td><td>Muy buena</td><td>Total (360°)</td></tr>
<tr><td>Uso ideal</td><td>Clubes, polideportivos, hoteles, exportación</td><td>Clubes premium y exhibición</td><td>Pistas centrales, torneos y eventos</td></tr>
<tr><td>Modelo GIMPADEL</td><td><a href="{{u:pistas/berilio-pro/}}">Berilio Pro</a></td><td><a href="{{u:pistas/berilio-panoramic/}}">Berilio Panoramic</a></td><td><a href="{{u:pistas/berilio-full-panoramic/}}">Berilio Full Panoramic</a></td></tr>
</tbody></table>
<h2 id="juego">¿Cambia el juego?</h2>
<p>Las medidas y el reglamento son los mismos, pero la sensación sí cambia. Sin montantes, el vidrio trabaja como un paño continuo y el rebote es más homogéneo en toda la pared. En una pista full panorámica, además, desaparece la referencia visual del pilar en la esquina, algo que los jugadores de nivel valoran en las bajadas de pared.</p>
<p>En las pistas con montantes, un buen diseño y un montaje preciso consiguen también un rebote muy regular: la clave está en el anclaje del vidrio y en la rigidez de la estructura, no solo en el modelo.</p>
<h2 id="cual">¿Cuál elegir para tu club?</h2>
<h3>Si buscas rentabilidad y muchas horas de juego</h3>
<p>Una pista con montantes como la <a href="{{u:pistas/berilio-pro/}}">Berilio Pro</a> ofrece la mejor relación calidad-precio. Es la opción habitual para ampliar un club, para polideportivos municipales, urbanizaciones y proyectos de exportación, porque además es más fácil de transportar y montar.</p>
<h3>Si quieres una imagen premium</h3>
<p>La <a href="{{u:pistas/berilio-panoramic/}}">Berilio Panoramic</a> da al club una estética limpia y moderna que se nota en las fotos, en las redes sociales y en el precio por hora que puedes cobrar.</p>
<h3>Si vas a organizar torneos o tener una pista central</h3>
<p>La <a href="{{u:pistas/berilio-full-panoramic/}}">Berilio Full Panoramic</a> es la pista de referencia para competición, exhibiciones y retransmisiones. Es la elegida en instalaciones como Padel Arena Perugia, reconocido como mejor club de pádel de Italia en los Italian Padel Awards.</p>
<p>Una estrategia muy habitual es <b>combinar modelos</b>: una pista central full panorámica para torneos y eventos, y el resto de pistas con montantes o panorámicas para el juego diario.</p>
<h2 id="comun">Lo que no cambia entre modelos</h2>
<ul><li>Medidas reglamentarias de 20 × 10 m.</li><li>Vidrio templado de seguridad de 10 o 12 mm conforme a la UNE-EN 12150-1.</li><li>Estructura en cualquier color de la carta RAL.</li><li>Césped fibrilado o texturizado y opciones de iluminación LED.</li><li>Uso interior o exterior.</li></ul>
<p>Puedes ver las tres pistas con tus colores en el <a href="{{u:#configurador}}">configurador 3D</a> y comparar el resultado antes de pedir presupuesto.</p>''',
 faq=[('¿Una pista panorámica es reglamentaria?', 'Sí. Las pistas panorámicas y full panorámicas cumplen las mismas medidas (20 × 10 m) y alturas de cerramiento que una pista con montantes. Solo cambia el sistema de sujeción del vidrio.'),
      ('¿Qué pista es mejor para exterior?', 'Las tres pueden instalarse en exterior. En zonas con mucho viento, el estudio de la estructura y del anclaje es más importante que el modelo; nuestro equipo técnico lo valora en cada proyecto.'),
      ('¿Se puede pasar de una pista normal a una panorámica?', 'No es una simple sustitución de piezas, porque la estructura es distinta. Lo habitual es instalar la pista panorámica como pista nueva o central y mantener las existentes.')]),

dict(slug='iluminacion-pistas-de-padel', cat='Técnica', img='led-perimetral-detalle', min=8, pub='2026-12-14',
 titulo='Iluminación de pistas de pádel: lux y LED',
 h1='Iluminación de pistas de pádel: <em>lux, LED y normativa</em>',
 desc='Cómo iluminar una pista de pádel: lux según la norma UNE-EN 12193, proyector LED o luminaria lineal, deslumbramiento, consumo e iluminación perimetral.',
 resumen=['La referencia en Europa es la norma <b>UNE-EN 12193</b>, que fija iluminancia y uniformidad según el nivel de juego.',
          'Hoy se usa casi siempre <b>LED</b>: menos consumo, encendido instantáneo y mejor uniformidad que las lámparas de halogenuros.',
          'El <b>proyector</b> es la opción más versátil; la <b>luminaria lineal asimétrica</b> reduce el deslumbramiento y es ideal para pistas centrales e indoor.',
          'La <b>iluminación LED perimetral</b> no ilumina el juego: dibuja el contorno de la pista y aporta imagen de club premium.'],
 cuerpo='''
<h2 id="norma">Qué dice la normativa</h2>
<p>La iluminación de instalaciones deportivas se rige en Europa por la norma <b>UNE-EN 12193</b>. No fija una única cifra: establece <b>clases de iluminación</b> según el nivel de competición, con valores mínimos de iluminancia media (lux) y de uniformidad. Cuanto más alto el nivel de juego, más luz y más uniforme debe ser.</p>
<p>Como referencia orientativa para pádel se suelen manejar estos niveles:</p>
<table><thead><tr><th>Uso</th><th>Iluminancia orientativa</th></tr></thead><tbody>
<tr><td>Uso recreativo y entrenamiento</td><td>Desde unos 300 lux</td></tr>
<tr><td>Clubes y competición de nivel medio</td><td>Unos 500 lux</td></tr>
<tr><td>Competición de alto nivel</td><td>Unos 750 lux</td></tr>
<tr><td>Retransmisión por televisión</td><td>Niveles superiores, según el operador</td></tr>
</tbody></table>
<p>Son cifras de referencia: el valor exigible depende de la clase concreta, del país y de la federación. Por eso cada proyecto debe acompañarse de un <b>estudio lumínico</b> que confirme iluminancia y uniformidad sobre la pista real. Puedes ver el resto de normas en nuestra <a href="{{u:normativa-pistas-padel/}}">guía de normativa de pistas de pádel</a>.</p>
<h2 id="uniformidad">Más allá de los lux: uniformidad y deslumbramiento</h2>
<p>Una pista con muchos lux pero mal repartidos se juega peor que una con menos luz bien distribuida. Tres factores marcan la diferencia:</p>
<ul><li><b>Uniformidad:</b> que no haya zonas oscuras junto a las paredes ni en las esquinas, donde se juegan muchas bolas.</li>
<li><b>Deslumbramiento:</b> en pádel se mira mucho hacia arriba (globos y remates). Las ópticas asimétricas dirigen la luz a la pista sin que el foco quede en el campo visual del jugador.</li>
<li><b>Altura y posición:</b> los báculos deben dejar libre la altura mínima de juego y no interferir con los globos.</li></ul>
<h2 id="tipos">Tipos de iluminación LED para pádel</h2>
<h3>Proyector LED</h3>
<p>Es la solución más versátil. En GIMPADEL trabajamos con proyectores de <b>200 W</b>, en versiones de haz estándar y asimétrico, montados sobre báculo recto o curvo según el modelo de pista. Es la iluminación de serie de la <a href="{{u:pistas/berilio-pro/}}">Berilio Pro</a> y la <a href="{{u:pistas/berilio-panoramic/}}">Berilio Panoramic</a>.</p>
<h3>Luminaria LED lineal asimétrica</h3>
<p>Barras LED de <b>240 W</b> con óptica asimétrica: reparten la luz a lo largo de la pista con muy poco deslumbramiento. La <a href="{{u:pistas/berilio-full-panoramic/}}">Berilio Full Panoramic</a> monta 2 luminarias por báculo, 8 por pista. Es la opción preferida para pistas centrales e instalaciones indoor.</p>
<h3>Iluminación LED perimetral</h3>
<p>Son líneas LED suspendidas sobre el perímetro de cada pista que la dibujan con un rectángulo de luz. No sustituyen a la iluminación de juego: su función es estética y de marca. En clubes indoor da una imagen espectacular nada más entrar y luce mucho en fotos y redes sociales. Puedes añadirla desde la página de <a href="{{u:accesorios-pistas-padel/}}">accesorios</a> o en el <a href="{{u:?extra=perimetral#configurador}}">configurador 3D</a>.</p>
<h2 id="exterior">Pistas exteriores e interiores</h2>
<p>En exterior hay que tener en cuenta el viento sobre los báculos, la estanqueidad de las luminarias y la contaminación lumínica hacia viviendas cercanas: las ópticas asimétricas ayudan a contener la luz dentro de la pista. En interior, la altura de la nave y el color de paredes y techo influyen mucho en el resultado, y la luminaria lineal suele dar el mejor confort visual.</p>
<h2 id="consumo">Consumo y mantenimiento</h2>
<p>El LED ha reducido de forma drástica el consumo frente a las antiguas lámparas de halogenuros metálicos, se enciende al instante y apenas necesita mantenimiento. Combinado con un sistema de reservas que encienda la luz solo cuando hay partido, el ahorro es considerable.</p>''',
 faq=[('¿Cuántos lux necesita una pista de pádel?', 'Depende del uso. Como referencia orientativa: desde unos 300 lux para uso recreativo, unos 500 lux para clubes y competición media y unos 750 lux para competición de alto nivel, según la norma UNE-EN 12193. Un estudio lumínico lo confirma en cada proyecto.'),
      ('¿Cuántos focos lleva una pista de pádel?', 'Lo habitual son 8 puntos de luz por pista, repartidos en 4 báculos. El número exacto depende del tipo de luminaria, de la potencia y del nivel de iluminación que se quiera conseguir.'),
      ('¿Qué es mejor, proyector o luminaria lineal?', 'El proyector es más versátil y económico; la luminaria lineal asimétrica reduce el deslumbramiento y da una luz más uniforme, por eso se prefiere en pistas centrales e indoor.')]),

dict(slug='cubiertas-para-pistas-de-padel', cat='Guías de compra', img='cubierta-arena-competition', min=7, pub='2026-12-14',
 titulo='Cómo cubrir una pista de pádel: guía completa',
 h1='Cómo cubrir una pista de pádel: <em>qué tener en cuenta</em>',
 desc='Cómo cubrir una pista de pádel: altura libre, estructura de aluminio o acero, membrana de PVC, cálculo por Eurocódigos, cimentación y licencias.',
 resumen=['Cubrir una pista permite jugar todo el año y aumenta las horas reservables, sobre todo en climas con lluvia o calor intenso.',
          'La altura libre mínima de juego es de <b>6 m</b> sobre toda la pista; para obra nueva se recomiendan más.',
          'Las cubiertas de <b>aluminio con membrana de PVC</b> son ligeras, rápidas de montar y no necesitan mantenimiento de pintura.',
          'Toda cubierta necesita cálculo estructural (Eurocódigos), cimentación y licencia municipal.'],
 cuerpo='''
<h2 id="por-que">¿Por qué cubrir las pistas?</h2>
<p>Una pista descubierta pierde horas de juego cada vez que llueve, hace mucho calor o hay viento. Cubrirla convierte esas horas perdidas en horas reservables y permite al club garantizar los partidos, las clases y los torneos. Además, protege el césped y la estructura de la radiación solar y alarga su vida útil.</p>
<h2 id="altura">Altura libre y dimensiones</h2>
<p>El reglamento exige una <b>altura libre mínima de 6 m</b> sobre toda la superficie de juego, sin que ningún elemento (focos, vigas o tirantes) la invada. En obra nueva conviene ir por encima de ese mínimo para que los globos no toquen la cubierta.</p>
<p>En planta, cada pista necesita sus 20 × 10 m más los espacios perimetrales y de paso. Las cubiertas se diseñan para 1, 2, 3 o más pistas: en GIMPADEL fabricamos modelos con luces de <b>10,70 a 23 m de ancho</b>.</p>
<h2 id="estructura">Estructura: aluminio o acero</h2>
<p>Las cubiertas tradicionales son de acero. Las de <b>aluminio estructural</b> (por ejemplo, aleación 6082 T6) pesan bastante menos, lo que reduce la cimentación y acelera el montaje, y no se oxidan, por lo que no necesitan repintado. Por eso nuestra gama <a href="{{u:cubiertas-pistas-padel/}}">Line y Arena</a> es de aluminio.</p>
<h2 id="membrana">Cerramiento: membrana de PVC</h2>
<p>La cubierta se cierra con una membrana técnica de PVC tensada. Debe ser <b>ignífuga</b> (clasificación M2 o equivalente), resistente a la radiación UV y fácil de limpiar. Su color influye en la luz natural dentro de la instalación. Los laterales pueden quedar abiertos, cerrarse con lonas enrollables o cerrarse por completo para un club indoor.</p>
<h2 id="calculo">Cálculo, cimentación y licencias</h2>
<ul><li><b>Cálculo estructural:</b> la cubierta debe calcularse para las cargas de viento y nieve de su ubicación según los <b>Eurocódigos</b>.</li>
<li><b>Cimentación:</b> se resuelve con zapatas de hormigón y pernos de anclaje dimensionados para cada pilar.</li>
<li><b>Licencia:</b> una cubierta es una construcción y necesita licencia o autorización municipal, con proyecto firmado por técnico competente.</li></ul>
<h2 id="ejemplo">Un ejemplo real: 4 pistas en Boadilla del Monte</h2>
<p>Para un club de 4 pistas en Boadilla del Monte (Madrid) estamos ejecutando una cubierta <b>Arena Competition</b> de 23 × 48 m, con pórticos de aluminio cada 5 m, membrana de PVC y anclajes calculados para cada zapata. Puedes ver la ficha técnica del proyecto en la página de <a href="{{u:cubiertas-pistas-padel/}}">cubiertas</a>.</p>
<h2 id="alternativa">¿Y si no puedo hacer obra?</h2>
<p>Si el terreno no permite obra civil o la instalación es temporal, la <a href="{{u:plataforma-portatil-pista-padel/}}">plataforma portátil</a> permite colocar la pista sin cimentación, salvando desniveles de hasta 1,50 m.</p>''',
 faq=[('¿Qué altura debe tener una cubierta de pádel?', 'La altura libre mínima sobre toda la pista es de 6 m. En obra nueva se recomienda superar ese mínimo para mejorar el juego de globos.'),
      ('¿Necesito licencia para cubrir una pista de pádel?', 'Sí. Es una construcción que requiere licencia o autorización municipal y un proyecto técnico con cálculo estructural.'),
      ('¿Cuántas pistas puede cubrir una cubierta?', 'Desde una sola pista hasta instalaciones de varias pistas. Los modelos de GIMPADEL van de 10,70 a 23 m de ancho y se alargan en módulos según el número de pistas.')]),

dict(slug='como-montar-un-club-de-padel', cat='Negocio', img='club-indoor', min=8, pub='2026-12-14',
 titulo='Cómo montar un club de pádel: guía paso a paso',
 h1='Cómo montar un club de pádel: <em>guía paso a paso</em>',
 desc='Cómo montar un club de pádel paso a paso: estudio de mercado, ubicación, número de pistas, licencias, elección de pistas, iluminación y reservas.',
 resumen=['Empieza por el <b>mercado</b>: población, competencia cercana y precio por hora de la zona.',
          'La <b>ubicación</b> y el tipo de instalación (interior, exterior o cubierta) condicionan la inversión y las horas de juego.',
          'Planifica <b>licencias</b> y obra antes de pedir las pistas: son el camino crítico del proyecto.',
          'Elige pistas, iluminación y sistema de reservas pensando en la <b>ocupación</b>, no solo en el precio inicial.'],
 cuerpo='''
<h2 id="mercado">1. Estudia el mercado</h2>
<p>Antes de hablar de pistas, analiza la demanda: población en un radio razonable, número de pistas existentes, horas de máxima ocupación y precio por hora en la zona. Un club rentable es el que llena las franjas de tarde y fin de semana y tiene una propuesta para las horas valle: clases, ligas, empresas o academias.</p>
<h2 id="ubicacion">2. Elige la ubicación y el tipo de instalación</h2>
<ul><li><b>Nave industrial (indoor):</b> juego garantizado todo el año. Necesita una altura libre mínima de 6 m sobre la pista.</li>
<li><b>Exterior:</b> menor inversión inicial, pero dependes del clima. Orienta las pistas con el eje largo norte-sur para evitar el sol de cara.</li>
<li><b>Exterior con cubierta:</b> el equilibrio entre ambas. Consulta nuestra <a href="{{u:blog-pistas-de-padel/cubiertas-para-pistas-de-padel/}}">guía de cubiertas</a>.</li></ul>
<h2 id="pistas">3. Decide el número de pistas</h2>
<p>Con 2 o 3 pistas puedes empezar, pero a partir de 4 el club gana ambiente, permite organizar torneos y reparte mejor los costes fijos. Calcula unos 200 m² por pista más zonas de paso, vestuarios, recepción y zona social.</p>
<h2 id="licencias">4. Licencias y proyecto</h2>
<p>Necesitarás licencia de obra o de actividad, según el caso, con un proyecto técnico. Si es una nave, comprueba la altura, la evacuación y las instalaciones. Este paso suele ser el que más tiempo lleva: inícialo cuanto antes.</p>
<h2 id="eleccion">5. Elige las pistas</h2>
<p>Combina modelos según el uso. Una pista central <a href="{{u:pistas/berilio-full-panoramic/}}">full panorámica</a> para torneos y eventos, y pistas <a href="{{u:pistas/berilio-pro/}}">Berilio Pro</a> o <a href="{{u:pistas/berilio-panoramic/}}">Panoramic</a> para el juego diario. Te lo explicamos en <a href="{{u:blog-pistas-de-padel/pista-panoramica-o-normal/}}">pista panorámica o normal</a>. Revisa también los <a href="{{u:blog-pistas-de-padel/errores-al-elegir-pista-de-padel/}}">errores más comunes al elegir pista</a>.</p>
<h2 id="suelo">6. Suelo y césped</h2>
<p>La base debe ser plana (menos de 3 mm con regla de 3 m) y con la pendiente adecuada. Sobre ella, césped fibrilado o texturizado de calidad: es lo que más notan los jugadores y lo que más se desgasta.</p>
<h2 id="luz">7. Iluminación</h2>
<p>Elige la iluminación según el nivel de juego y el tipo de instalación. Te lo contamos en detalle en <a href="{{u:blog-pistas-de-padel/iluminacion-pistas-de-padel/}}">iluminación de pistas de pádel</a>. Si buscas diferenciarte, la iluminación LED perimetral da una imagen de club muy reconocible.</p>
<h2 id="gestion">8. Reservas, control de acceso y servicios</h2>
<p>Un buen sistema de reservas online es imprescindible hoy. Plataformas como Playtomic y la tecnología de Smartpadel (marcadores, cámaras y control de luces) mejoran la experiencia y la ocupación. Suma servicios que fidelizan: escuela, tienda, cafetería y zona social.</p>
<h2 id="marca">9. Imagen de marca</h2>
<p>Personaliza las pistas con el color RAL de tu club, protecciones de red con tu logo y rótulos de entrada. Lo puedes ver todo en nuestros <a href="{{u:accesorios-pistas-padel/}}">accesorios personalizados</a>.</p>''',
 faq=[('¿Cuánto espacio necesita un club de pádel?', 'Cada pista ocupa 20 × 10 m de juego; con espacios perimetrales y de paso, calcula unos 200 m² por pista, más vestuarios, recepción y zona social.'),
      ('¿Cuántas pistas son necesarias para que un club sea rentable?', 'Depende del mercado, pero a partir de 4 pistas el club puede organizar ligas y torneos y reparte mejor los costes fijos.'),
      ('¿Qué altura necesita una nave para pádel?', 'La altura libre mínima sobre la pista es de 6 m, sin vigas ni focos que la invadan.')]),

dict(slug='como-se-fabrica-una-pista-de-padel', cat='Técnica', img='fabrica-detalle', min=6, pub='2022-08-30', antiguo='pistas-de-padel/fabricacion-de-pista-de-padel/',
 titulo='Cómo se fabrica una pista de pádel',
 h1='Cómo se fabrica una pista de pádel: <em>materiales y montaje</em>',
 desc='Qué partes tiene una pista de pádel y cómo se fabrica: estructura de acero, vidrio templado, malla, césped, iluminación y montaje en obra.',
 resumen=['Una pista de pádel se compone de <b>estructura metálica, vidrio templado, malla, césped e iluminación</b>.',
          'Medidas reglamentarias: <b>20 × 10 m</b>, fondos de 4 m de altura y red de 0,88 m en el centro.',
          'El vidrio debe ser templado de seguridad (<b>UNE-EN 12150-1</b>), de 10 o 12 mm.',
          'La calidad se juega en la precisión de fabricación y en el montaje: de eso depende el rebote.'],
 cuerpo='''
<h2 id="partes">Las partes de una pista de pádel</h2>
<ul><li><b>Estructura:</b> perfiles y pilares de acero galvanizado, lacados en el color RAL elegido, que sostienen vidrio y malla.</li>
<li><b>Vidrio:</b> paneles de vidrio templado de seguridad en los fondos y en los primeros metros de los laterales.</li>
<li><b>Malla metálica:</b> cierra el resto del perímetro hasta la altura reglamentaria.</li>
<li><b>Superficie de juego:</b> césped artificial sobre una base plana de hormigón o similar.</li>
<li><b>Red y postes</b>, <b>puertas de acceso</b> e <b>iluminación</b>.</li></ul>
<h2 id="medidas">Medidas reglamentarias</h2>
<p>La zona de juego es un rectángulo de <b>20 × 10 m</b> (medidas interiores) dividido por una red. Las líneas de saque están a <b>6,95 m</b> de la red y las líneas tienen 5 cm de ancho. La red mide 10 m de largo y tiene una altura de <b>0,88 m</b> en el centro y 0,92 m en los extremos. Los fondos tienen 4 m de altura: 3 m de vidrio y 1 m de malla. Todo el detalle está en nuestra <a href="{{u:normativa-pistas-padel/}}">guía de normativa</a>.</p>
<h2 id="fabricacion">Fabricación en taller</h2>
<h3>Estructura de acero</h3>
<p>Los perfiles se cortan, se mecanizan y se sueldan con plantillas para que todas las piezas encajen al milímetro en obra. Después se galvanizan y se lacan en el color de la carta RAL que elija el cliente. En GIMPADEL fabricamos en nuestras propias instalaciones de 6.000 m², lo que nos permite controlar plazos y calidad.</p>
<h3>Vidrio templado</h3>
<p>El vidrio es la pieza más delicada: debe ser templado térmicamente de seguridad conforme a la <b>UNE-EN 12150-1</b>, con cantos pulidos y taladros hechos antes del templado. Usamos espesores de <b>10 y 12 mm</b>.</p>
<h3>Malla, puertas y accesorios</h3>
<p>La malla electrosoldada se fabrica en paneles que se atornillan a la estructura. Las puertas, la red, los postes y los accesorios (protecciones con logo, rótulos, bancos) se preparan a juego con la pista.</p>
<h2 id="montaje">Montaje en obra</h2>
<ol><li><b>Comprobación de la base:</b> la planeidad debe ser inferior a 3 mm con regla de 3 m.</li>
<li><b>Replanteo y anclaje</b> de la estructura a la base.</li>
<li><b>Colocación del vidrio</b> y de la malla.</li>
<li><b>Instalación del césped</b>, arena de sílice y marcado de líneas.</li>
<li><b>Iluminación</b>, red y puesta a punto.</li></ol>
<p>Si el terreno no permite obra, la pista puede ir sobre una <a href="{{u:plataforma-portatil-pista-padel/}}">plataforma portátil</a> sin cimentación.</p>
<h2 id="orientacion">Orientación e iluminación</h2>
<p>En exterior se recomienda orientar el eje largo de la pista en dirección <b>norte-sur</b> (admitiendo una variación entre norte-noreste y norte-noroeste) para que el sol no deslumbre. La iluminación debe cumplir la norma UNE-EN 12193; te lo explicamos en <a href="{{u:blog-pistas-de-padel/iluminacion-pistas-de-padel/}}">iluminación de pistas de pádel</a>.</p>''',
 faq=[('¿De qué material es una pista de pádel?', 'Estructura de acero galvanizado y lacado, vidrio templado de seguridad de 10 o 12 mm, malla metálica electrosoldada y césped artificial sobre una base plana.'),
      ('¿Cuánto se tarda en montar una pista de pádel?', 'Trabajamos habitualmente con material en stock y, en los pedidos por encargo, el plazo de fabricación es de 6 a 8 semanas, según la carga de trabajo y el número de pistas. Con la base preparada, el montaje lleva aproximadamente 3 días por pista. El plazo total depende sobre todo de la obra civil y de las licencias.'),
      ('¿Qué orientación debe tener una pista de pádel exterior?', 'Se recomienda que el eje largo de la pista vaya en dirección norte-sur, con una variación admisible entre norte-noreste y norte-noroeste.')]),

dict(slug='errores-al-elegir-pista-de-padel', cat='Guías de compra', img='vista-aerea-pistas', min=6, pub='2022-08-30', antiguo='pistas-de-padel/errores-mas-comunes-al-elegir-tu-pista-de-padel/',
 titulo='8 errores al comprar una pista de pádel',
 h1='8 errores al elegir una pista de pádel <em>y cómo evitarlos</em>',
 desc='Los errores más comunes al comprar una pista de pádel: elegir solo por precio, no estudiar el terreno, olvidar la iluminación o la garantía. Cómo acertar.',
 resumen=['El precio inicial no es el coste real: cuenta también la durabilidad, el mantenimiento y las horas de juego.',
          'Estudia el terreno, la orientación y si la pista será interior, exterior o cubierta antes de elegir modelo.',
          'Exige vidrio certificado, cálculo de la estructura y garantía por escrito.',
          'Iluminación y césped son lo que más notan los jugadores: no los dejes para el final.'],
 cuerpo='''
<p>En más de 30 años fabricando e instalando pistas hemos visto muchas veces los mismos errores. Casi todos se evitan con información y con una buena conversación técnica antes de comprar.</p>
<h2 id="e1">1. Elegir solo por precio</h2>
<p>Una pista barata con estructura poco rígida, vidrio sin certificar o malos anclajes acaba costando más en reparaciones, quejas por el rebote y horas sin jugar. Compara lo que incluye cada presupuesto: espesor de vidrio, estructura, césped, iluminación, montaje y garantía.</p>
<h2 id="e2">2. No estudiar el terreno ni la base</h2>
<p>La base debe ser plana (menos de 3 mm con regla de 3 m) y con la pendiente correcta. Si no lo es, el césped se deforma y la pista se juega mal. Si no puedes hacer obra, valora una <a href="{{u:plataforma-portatil-pista-padel/}}">plataforma portátil</a>.</p>
<h2 id="e3">3. Olvidar la orientación y el clima</h2>
<p>En exterior, el eje largo de la pista debe ir en dirección norte-sur para que el sol no deslumbre. En zonas de lluvia o calor intenso, plantéate una <a href="{{u:blog-pistas-de-padel/cubiertas-para-pistas-de-padel/}}">cubierta</a> desde el principio.</p>
<h2 id="e4">4. Elegir un modelo que no encaja con el uso</h2>
<p>No es lo mismo una pista privada que la pista central de un club. Te ayudamos a decidir en <a href="{{u:blog-pistas-de-padel/pista-panoramica-o-normal/}}">pista panorámica o normal</a>.</p>
<h2 id="e5">5. No comprobar el vidrio</h2>
<p>El vidrio debe ser templado de seguridad conforme a la UNE-EN 12150-1. Pide el certificado y confirma el espesor (10 o 12 mm).</p>
<h2 id="e6">6. Dejar la iluminación para el final</h2>
<p>Una iluminación insuficiente o que deslumbra arruina la experiencia, sobre todo por la tarde, que es cuando más se juega. Te lo contamos en <a href="{{u:blog-pistas-de-padel/iluminacion-pistas-de-padel/}}">iluminación de pistas de pádel</a>.</p>
<h2 id="e7">7. Escoger mal el césped</h2>
<p>El tipo de césped (fibrilado o texturizado), la arena y el color influyen en el bote y en la velocidad de la bola. Elige fabricantes contrastados: somos distribuidores oficiales de Mondo, Realturf y ACT Sport.</p>
<h2 id="e8">8. No pedir garantía ni servicio posventa</h2>
<p>Exige garantía por escrito sobre estructura, vidrio e instalación, y pregunta quién se encargará del mantenimiento y de la reposición de piezas.</p>
<h2 id="como">Cómo acertar</h2>
<p>Define el uso, el lugar y el presupuesto, y habla con un fabricante que te asesore de principio a fin. Puedes empezar diseñando tu pista en el <a href="{{u:#configurador}}">configurador 3D</a>: te enviamos el presupuesto con tu configuración en menos de 24 h.</p>''',
 faq=[('¿Qué tengo que mirar en un presupuesto de pista de pádel?', 'Modelo y estructura, espesor y certificado del vidrio, tipo de césped, iluminación incluida, montaje, transporte y garantía por escrito.'),
      ('¿Qué garantía debe tener una pista de pádel?', 'Pide siempre la garantía por escrito, detallando qué cubre (estructura, vidrio, instalación) y durante cuánto tiempo.')]),

dict(slug='exportacion-pistas-de-padel', cat='Pádel en el mundo', img='proyecto-misano-world-circuit', min=6, pub='2022-08-30', antiguo='padel-en-el-mundo/exportacion-pistas-de-padel-a-paises-internacionales/',
 titulo='Exportación de pistas de pádel a cualquier país',
 h1='Exportación de pistas de pádel: <em>tu pista en cualquier país</em>',
 desc='Cómo se exporta una pista de pádel: transporte en contenedor, Incoterms, montaje internacional, normativa del país de destino y proyectos de GIMPADEL en Europa.',
 resumen=['GIMPADEL ha llevado pistas a 26 países, con proyectos destacados en Italia, Suiza, Bélgica y Países Bajos.',
          'Las pistas viajan en <b>contenedor</b> por barco o en camión, embaladas para que el vidrio llegue intacto.',
          'Hay que acordar el <b>Incoterm</b> (EXW, FOB, CIF, DAP, DDP…) para saber quién paga y asume cada tramo.',
          'El montaje lo hace nuestro equipo o un instalador local formado por nosotros.'],
 cuerpo='''
<h2 id="mercado">El pádel, un deporte cada vez más internacional</h2>
<p>España sigue siendo el gran mercado del pádel, pero la demanda crece con fuerza en el resto de Europa, Oriente Medio y América. Italia, Portugal, Francia, Bélgica, Países Bajos, Suecia o Suiza han construido miles de pistas en los últimos años, y cada vez más clubes buscan pistas fabricadas en España, la referencia del sector.</p>
<h2 id="transporte">Cómo viaja una pista de pádel</h2>
<p>Una pista se envía desmontada: estructura, vidrio, malla, césped, iluminación y accesorios. Lo habitual es cargarla en <b>contenedores de 40 pies</b>, open top cuando conviene cargar por arriba, por barco o en camión según el destino. El vidrio viaja en caballetes específicos para evitar roturas.</p>
<h2 id="incoterms">Incoterms: quién paga cada tramo</h2>
<p>En cada exportación se acuerda un Incoterm que fija hasta dónde llega la responsabilidad del fabricante:</p>
<table><thead><tr><th>Incoterm</th><th>Qué significa, en resumen</th></tr></thead><tbody>
<tr><td>EXW</td><td>El cliente recoge la mercancía en fábrica.</td></tr>
<tr><td>FOB</td><td>Entregada a bordo del barco en el puerto de origen.</td></tr>
<tr><td>CIF</td><td>Incluye transporte y seguro hasta el puerto de destino.</td></tr>
<tr><td>DAP / DDP</td><td>Entregada en destino; con DDP, también con los impuestos de importación pagados.</td></tr>
</tbody></table>
<h2 id="montaje">Montaje en destino</h2>
<p>El montaje puede hacerlo nuestro propio equipo o un instalador local con nuestra formación, información técnica y soporte. La pista <a href="{{u:pistas/berilio-pro/}}">Berilio Pro</a> está pensada especialmente para exportar: es versátil, se transporta con facilidad y se monta con rapidez.</p>
<h2 id="normativa">Normativa del país de destino</h2>
<p>Las medidas de juego son internacionales, pero cada país puede tener requisitos propios de estructura, cargas de viento, vidrio o iluminación. Lo revisamos antes de fabricar para que la pista cumpla en destino.</p>
<h2 id="proyectos">Algunos proyectos internacionales</h2>
<ul><li><b>Padel Arena Perugia (Italia):</b> pistas Berilio Full Panoramic en el club reconocido como mejor club de pádel de Italia en los Italian Padel Awards.</li>
<li><b>Misano World Circuit (Italia):</b> pista de exhibición en el circuito de MotoGP.</li>
<li><b>Colors Play District (Montesilvano, Italia):</b> 8 pistas cubiertas.</li>
<li><b>Padelta Thun (Suiza)</b> y <b>Excelsior T.C. (Hasselt, Bélgica)</b>.</li></ul>
<p>¿Quieres vender nuestras pistas en tu país? Consulta nuestra <a href="{{u:#distribuidores}}">red de distribución</a>.</p>''',
 faq=[('¿Exportáis pistas de pádel a cualquier país?', 'Sí. Hemos llevado pistas a 26 países. Estudiamos el transporte, la normativa y el montaje de cada destino.'),
      ('¿Cómo se transporta una pista de pádel?', 'Desmontada, normalmente en contenedores de 40 pies por barco o en camión, con el vidrio protegido en caballetes específicos.'),
      ('¿Quién monta la pista en el extranjero?', 'Nuestro equipo de montaje o un instalador local formado y apoyado por GIMPADEL.')]),

dict(slug='internacionalizacion-del-padel', cat='Pádel en el mundo', img='proyecto-colors-play-district', min=5, pub='2022-08-30', antiguo='padel-en-el-mundo/world-padel-tour-y-la-internacionalizacion-del-padel/',
 titulo='Internacionalización del pádel y Premier Padel',
 h1='La internacionalización del pádel: <em>de World Padel Tour a Premier Padel</em>',
 desc='Cómo el pádel se ha extendido por el mundo: del World Padel Tour al circuito Premier Padel, los mercados que más crecen y qué supone para clubes e inversores.',
 resumen=['El pádel nació en México y se consolidó en España y Argentina, sus dos grandes referentes.',
          'El circuito profesional <b>World Padel Tour</b> impulsó su expansión internacional; desde 2024 el circuito principal es <b>Premier Padel</b>, impulsado por la Federación Internacional de Pádel.',
          'Europa (Italia, Portugal, Francia, Suecia, Bélgica, Países Bajos), Oriente Medio y América son hoy los mercados más activos.',
          'Para un club, la profesionalización del circuito eleva el listón: pistas panorámicas, buena iluminación e imagen de marca.'],
 cuerpo='''
<h2 id="origen">De México a todo el mundo</h2>
<p>El pádel nació en México y se hizo popular en España y Argentina, que durante décadas han sido los dos grandes países del pádel. Desde allí se extendió primero a sus vecinos (Portugal, Francia, Uruguay, Chile…) y después al resto del mundo.</p>
<h2 id="circuito">El circuito profesional como motor</h2>
<p>El <b>World Padel Tour</b> fue durante años el gran circuito profesional y llevó torneos a ciudades de Europa y América, dando a conocer el deporte fuera de España. Desde 2024, el circuito de referencia es <b>Premier Padel</b>, impulsado por la Federación Internacional de Pádel (FIP), que ha llevado el pádel profesional a nuevos países y escenarios.</p>
<h2 id="mercados">Los mercados que más crecen</h2>
<ul><li><b>Europa:</b> Italia es uno de los países con más crecimiento de pistas de los últimos años, junto a Portugal, Francia, Suecia, Bélgica y Países Bajos. Alemania, Suiza y Reino Unido avanzan con fuerza.</li>
<li><b>Oriente Medio:</b> Emiratos Árabes, Catar y Arabia Saudí apuestan por instalaciones premium.</li>
<li><b>América:</b> además de Argentina y México, Estados Unidos es uno de los mercados con más potencial.</li></ul>
<h2 id="clubes">Qué supone para los clubes</h2>
<p>Un deporte más profesional y más visto cambia las expectativas de los jugadores. Las pistas <a href="{{u:blog-pistas-de-padel/pista-panoramica-o-normal/}}">panorámicas</a>, una <a href="{{u:blog-pistas-de-padel/iluminacion-pistas-de-padel/}}">iluminación</a> de calidad y una imagen de club cuidada ya no son un lujo: son lo que diferencia a un club en un mercado cada vez más competitivo.</p>
<h2 id="gimpadel">GIMPADEL en el mundo</h2>
<p>Con presencia en 26 países, en GIMPADEL fabricamos e instalamos pistas para clubes de toda Europa, desde León hasta Italia, Suiza o Bélgica. Te contamos cómo lo hacemos en <a href="{{u:blog-pistas-de-padel/exportacion-pistas-de-padel/}}">exportación de pistas de pádel</a>.</p>''',
 faq=[('¿Dónde nació el pádel?', 'El pádel nació en México y se consolidó como deporte de masas en España y Argentina.'),
      ('¿Qué es Premier Padel?', 'Es el circuito profesional de pádel de referencia desde 2024, impulsado por la Federación Internacional de Pádel (FIP).')]),
]
ART = {a['slug']: a for a in ARTICULOS}
CATS = ['Guías de compra', 'Técnica', 'Negocio', 'Pádel en el mundo', 'Noticias']

def blog_links(pg, html_):
    # {{img:slug|pie}} inserta una foto con pie (figura de dos columnas si van seguidas dentro de <div class="afg">)
    html_ = re.sub(r'\{\{img:([^|}]*)\|([^}]*)\}\}', lambda m: f'<figure class="afi">{picture(pg, m.group(1), m.group(2), "(max-width:640px) 100vw, 430px")}<figcaption>{m.group(2)}</figcaption></figure>', html_)
    return re.sub(r'\{\{u:([^}]*)\}\}', lambda m: pg.u(m.group(1)), html_)

def blog_card(pg, a, cls='', h='h3', sizes='(max-width:640px) 100vw, 400px'):
    return (f'<a class="bgc {cls}" data-cat="{esc(a["cat"])}" href="{pg.u(BLOG + a["slug"] + "/")}"><div class="im">{picture(pg, a["img"], "", sizes)}</div>'
            f'<div class="tx"><span class="bgk">{a["cat"]}</span><{h}>{esc(a["titulo"])}</{h}><p>{esc(a["desc"])}</p>'
            f'<div class="mt"><time datetime="{a["pub"]}">{a["pub"][8:10]}/{a["pub"][5:7]}/{a["pub"][:4]}</time><span>Equipo GIMPADEL</span><span>{a["min"]} min de lectura</span></div></div></a>')

BLOG_JS = r"""<script>(function(){var L=document.documentElement.lang||'es';document.querySelectorAll('.bgc time').forEach(function(t){var d=new Date(t.getAttribute('datetime')+'T12:00:00');if(!isNaN(d))t.textContent=d.toLocaleDateString(L,{day:'numeric',month:'short',year:'numeric'})});
var B=[].slice.call(document.querySelectorAll('.bgf button'));B.forEach(function(b){b.addEventListener('click',function(){var c=b.dataset.cat;B.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});document.querySelectorAll('.bgc').forEach(function(a){a.hidden=!!c&&a.dataset.cat!==c})})})})()</script>"""

def page_blog():
    pg = Page(BLOG)
    title = 'Blog de pistas de pádel: guías técnicas y de compra | GIMPADEL'
    desc = 'Guías de GIMPADEL sobre pistas de pádel: cómo elegir pista, panorámica o normal, iluminación, cubiertas, cómo montar un club, fabricación y exportación.'
    a0, rest = ARTICULOS[0], ARTICULOS[1:]
    side = ''.join(blog_card(pg, a) for a in rest[:2])
    grid = ''.join(blog_card(pg, a) for a in rest[2:])
    body = f"""{header(pg, 'blog', solid=True)}
<main id="main">
<section class="ph-hero" style="padding-bottom:56px"><div class="w"><nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span>Blog</nav>
<span class="eb">Blog GIMPADEL</span><h1>Blog de pistas de pádel: <em>guías para tu proyecto</em></h1>
<p class="lead" style="max-width:680px">Lo que hemos aprendido en más de 30 años fabricando e instalando pistas: cómo elegirlas, iluminarlas, cubrirlas y sacar el máximo partido a tu club.</p>
<div class="bgf" role="group" aria-label="Filtrar por categoría"><button type="button" data-cat="" aria-pressed="true">Todas</button>{''.join(f'<button type="button" data-cat="{esc(c)}" aria-pressed="false">{c}</button>' for c in CATS if any(x["cat"] == c for x in ARTICULOS))}</div></div></section>
<section class="soft"><div class="w">
<div class="bgh">{blog_card(pg, a0, 'big', 'h2', '(max-width:1000px) 100vw, 680px')}<div class="bgs">{side}</div></div>
<div class="bgg">{grid}</div>
</div></section>
</main>
{footer(pg)}
{BASE_JS}
{BLOG_JS}
</body></html>"""
    blog = {'@context': 'https://schema.org', '@type': 'Blog', 'name': 'Blog de pistas de pádel GIMPADEL', 'url': pg.canonical, 'inLanguage': LANG, 'publisher': {'@id': SITE + '/#org'},
            'blogPost': [{'@type': 'BlogPosting', 'headline': a['titulo'], 'url': SITE + '/' + loc(BLOG + a['slug'] + '/'), 'datePublished': a['pub'], 'dateModified': TODAY} for a in ARTICULOS]}
    return pg, head(pg, title, desc, [blog, crumbs_ld(pg, [('Inicio', ''), ('Blog', pg.path)])], og_img='club-indoor') + body

def page_articulo(slug):
    a = ART[slug]
    pg = Page(BLOG + slug + '/')
    cuerpo = blog_links(pg, a['cuerpo'])
    toc = ''.join(f'<li><a href="#{i}">{re.sub("<[^>]+>", "", t)}</a></li>' for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', cuerpo))
    rel = [x for x in ARTICULOS if x['slug'] != slug and x['cat'] == a['cat']] + [x for x in ARTICULOS if x['slug'] != slug and x['cat'] != a['cat']]
    pub = a['pub']
    fechas = (f'Publicado el <time datetime="{pub}">{fecha_es(pub)}</time> · Actualizado el <time datetime="{TODAY}">{fecha_es(TODAY)}</time>' if pub != TODAY
              else f'<time datetime="{TODAY}">{fecha_es(TODAY)}</time>')
    body = f"""{header(pg, 'blog', solid=True)}
<main id="main">
<section class="ph-hero" style="padding-bottom:56px"><div class="w"><nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span><a href="{pg.u(BLOG)}">Blog</a><span>/</span>{esc(a['cat'])}</nav>
<span class="eb">{a['cat']}</span><h1 style="max-width:900px">{a['h1']}</h1>
<div class="ameta"><span>Por el equipo técnico de GIMPADEL</span><span>{fechas}</span><span>{a['min']} min de lectura</span></div></div></section>
<section style="padding-top:48px"><div class="w art">
<article class="prose">
<div class="ahero">{picture(pg, a['img'], '', '(max-width:1000px) 100vw, 860px', eager=True)}</div>
<div class="tldr"><b>En resumen</b><ul>{''.join(f'<li>{x}</li>' for x in a['resumen'])}</ul></div>
{cuerpo}
<h2 id="preguntas">Preguntas frecuentes</h2>{faq_html(a['faq'])}
<div class="acta"><div><h3>¿Tienes un proyecto?</h3><p>Diseña tu pista en 3D y recibe el presupuesto en menos de 24 h.</p></div><a class="btn b2" href="{pg.u('#configurador')}">Diseña tu pista en 3D →</a></div>
</article>
<aside class="toc" aria-label="En este artículo"><b>En este artículo</b><ol>{toc}</ol>
<a class="tcta" href="{pg.u('contacto/')}">¿Dudas con tu proyecto?<span>Habla con nuestro equipo técnico →</span></a></aside>
</div></section>
<section class="soft"><div class="w"><span class="eb">Sigue leyendo</span><h2>Más guías <em>de pádel</em></h2>
<div class="bgg">{''.join(blog_card(pg, x) for x in rel[:3])}</div></div></section>
</main>
{footer(pg)}
{BASE_JS}
</body></html>"""
    post = {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': a['titulo'], 'description': a['desc'], 'inLanguage': LANG,
            'datePublished': pub, 'dateModified': TODAY, 'author': {'@type': 'Organization', '@id': SITE + '/#org', 'name': 'GIMPADEL'},
            'publisher': {'@id': SITE + '/#org'}, 'mainEntityOfPage': pg.canonical, 'image': SITE + f'/assets/img/{a["img"]}-og.jpg', 'articleSection': a['cat']}
    schema = [post, faq_ld(a['faq']), crumbs_ld(pg, [('Inicio', ''), ('Blog', BLOG), (a['titulo'], pg.path)])]
    return pg, head(pg, a.get('seo', a['titulo'] + ' | GIMPADEL'), a['desc'], schema, og_img=a['img']) + body

def blog_pages():
    return [page_blog()] + [page_articulo(a['slug']) for a in ARTICULOS]

def htaccess():
    # Redirecciones 301 de las URL del blog anterior a las nuevas (sin perder posicionamiento)
    r = '\n'.join(f'Redirect 301 /{a["antiguo"]} /{BLOG}{a["slug"]}/' for a in ARTICULOS if a.get('antiguo'))
    return f"""# GIMPADEL · generado por src/build.py — no editar a mano
ErrorDocument 404 /404.html
DirectoryIndex index.html

# Una sola dirección para Google: siempre https y siempre con www (pruebas.gimpadel.com no se toca)
<IfModule mod_rewrite.c>
RewriteEngine On
RewriteCond %{{HTTPS}} off
RewriteCond %{{HTTP:X-Forwarded-Proto}} !https
RewriteRule ^ https://%{{HTTP_HOST}}%{{REQUEST_URI}} [L,R=301]
RewriteCond %{{HTTP_HOST}} ^gimpadel\.com$ [NC]
RewriteRule ^ https://www.gimpadel.com%{{REQUEST_URI}} [L,R=301]
# Restos del WordPress anterior: el acceso de administración queda cerrado; las fotos antiguas siguen sirviéndose
RewriteRule ^(wp-login\.php|xmlrpc\.php|wp-admin(/.*)?|wp-config\.php|wp-includes/.*\.php)$ - [F,L]
RewriteRule ^(feed|comments/feed)/?$ /blog-pistas-de-padel/ [L,R=301]
# Sitemaps del WordPress anterior (Yoast) y categorías sin página propia
RewriteRule ^(sitemap_index|page-sitemap|post-sitemap|portfolio-sitemap|category-sitemap|wp-sitemap)\.xml$ /sitemap.xml [L,R=301]
RewriteRule ^blog/?$ /blog-pistas-de-padel/ [L,R=301]
RewriteRule ^c/([A-Za-z0-9]{{7}})/?$ /api/corto.php?k=$1 [L,QSA]
RewriteRule ^(pistas-de-padel|padel-en-el-mundo)/?$ /blog-pistas-de-padel/ [L,R=301]
RewriteRule ^([a-z]{{2}}/)?portfolio-category/ /proyectos-pistas-padel/ [L,R=301]
RewriteRule ^[a-z]{{2}}/blog-pistas-de-padel/[^/]+/?$ /blog-pistas-de-padel/ [L,R=301]
RewriteRule ^blog-pistas-de-padel/(pistas-de-padel|padel-en-el-mundo)/?$ /blog-pistas-de-padel/ [L,R=301]
# Cortafuegos: escáneres y herramientas de ataque automatizadas (los buscadores y asistentes de IA legítimos sí entran)
RewriteCond %{{HTTP_USER_AGENT}} (sqlmap|nikto|masscan|zgrab|nmap|nuclei|acunetix|netsparker|wpscan|dirbuster|gobuster|feroxbuster|ffuf|wfuzz|hydra|httrack|libwww-perl|python-requests|python-urllib|aiohttp|go-http-client|scrapy|zmeu|morfeus|jorgee) [NC,OR]
RewriteCond %{{HTTP_USER_AGENT}} ^$
RewriteRule ^ - [F,L]
# Inyecciones y rutas que buscan los atacantes
RewriteCond %{{QUERY_STRING}} (union[^a-z]*select|<script|%3Cscript|base64_(en|de)code|\.\./|etc/passwd|proc/self|concat\(|information_schema|sleep\() [NC]
RewriteRule ^ - [F,L]
RewriteRule (^|/)\.(env|git|svn|hg|htpasswd|DS_Store|idea|vscode)(/|$) - [F,L]
RewriteRule (^|/)(phpmyadmin|adminer|pma|myadmin|cgi-bin)(/|$) - [F,NC,L]
RewriteRule \\.(sql|bak|old|orig|swp|log|ini|sh|zip|tar|gz|7z|rar)$ - [F,NC,L]
RewriteCond %{{REQUEST_METHOD}} !^(GET|HEAD|POST|OPTIONS)$
RewriteRule ^ - [F,L]
</IfModule>

# Blog: URL de la web anterior → nuevas
{r}

# Resto de la web anterior (páginas, fichas, idiomas y proyectos) → equivalentes nuevas
{redirecciones_htaccess()}

# Caché del navegador: fuentes, imágenes, modelos 3D y scripts muchos días; HTML siempre fresco
<IfModule mod_headers.c>
<FilesMatch "\\.(woff2|avif|webp|jpg|jpeg|png|svg|ico|glb)$">
Header set Cache-Control "public, max-age=2592000"
</FilesMatch>
<FilesMatch "\\.(js|css|json)$">
Header set Cache-Control "public, max-age=604800"
</FilesMatch>
<FilesMatch "\\.(html|php|xml|txt)$">
Header set Cache-Control "no-cache"
</FilesMatch>
Header always set X-Content-Type-Options "nosniff"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
Header always set Strict-Transport-Security "max-age=31536000; includeSubDomains"
Header always set X-Frame-Options "SAMEORIGIN"
Header always set Permissions-Policy "camera=(), microphone=(), geolocation=(), payment=(), usb=()"
Header always set Cross-Origin-Opener-Policy "same-origin"
Header always set Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' https://www.googletagmanager.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' data: https://fonts.gstatic.com; img-src 'self' data: blob: https:; media-src 'self' blob:; connect-src 'self' data: blob: https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com; worker-src 'self' blob:; frame-src https://www.youtube-nocookie.com https://www.youtube.com; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'self'; upgrade-insecure-requests"
Header always set X-Permitted-Cross-Domain-Policies "none"
Header always unset X-Powered-By
Header unset X-Powered-By
</IfModule>
# No mostrar listados de carpetas ni archivos sensibles
Options -Indexes
<FilesMatch "(^\\.|\\.(md|py|sh|bak|sample\\.php|tsv|log)$)">
Require all denied
</FilesMatch>
"""

def blog_llms():
    return '\n'.join(f'- [{a["titulo"]}]({SITE}/{BLOG}{a["slug"]}/): {a["desc"]}' for a in ARTICULOS)
