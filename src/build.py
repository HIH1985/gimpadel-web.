#!/usr/bin/env python3
"""
Generador de la web de Gimpadel (HTML estático, sin dependencias).

    python3 src/build.py            -> web/          (producción, URLs limpias /pistas/berilio-pro/)
    python3 src/build.py --preview  -> web-preview/  (abre con doble clic, enlaces a index.html)

Todo el contenido está en este archivo: cambia un texto aquí y vuelve a generar.
CSS crítico en línea, imágenes AVIF/WebP responsive, fuentes propias, 3D bajo demanda,
datos estructurados schema.org en cada página. Cero peticiones a terceros.
"""
import json, hashlib, os, re, shutil, sys, html
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEW = '--preview' in sys.argv
OUT = os.path.join(ROOT, 'web-preview' if PREVIEW else 'web')
SRC_ASSETS = os.path.join(ROOT, 'web', 'assets')
SITE = 'https://www.gimpadel.com'
GA_ID = 'G-YDD6137NQ5'   # Google Analytics 4 (el mismo de la web actual); solo se carga si el usuario acepta
TODAY = date.today().isoformat()
LOGO_RED = 'data:image/svg+xml;base64,' + __import__('base64').b64encode(open(os.path.join(SRC_ASSETS, 'brand', 'gimpadel-logo-horizontal-blanco.svg'), 'rb').read()).decode()
IMG = {m[0]: m for m in json.load(open(os.path.join(SRC_ASSETS, 'img', 'manifest.json')))}
def _webp_w(p):
    b = open(p, 'rb').read(64)
    if b[12:16] == b'VP8X': return int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1
    if b[12:16] == b'VP8 ': return int.from_bytes(b[26:28], 'little') & 0x3fff, int.from_bytes(b[28:30], 'little') & 0x3fff
    return 300, 60
CW, CH = _webp_w(os.path.join(SRC_ASSETS, 'img', 'cluster-internacional-padel.webp'))

# ------------------------------------------------------------------ DATOS DE EMPRESA (dossier comercial)
EMPRESA = {
    'nombre': 'GIMPADEL',
    'nombre_certificado': 'GIMPADEL',  # ← poner la razón social EXACTA tal como figura en el certificado ADOK
    'eslogan': 'Top padel courts for top padel clubs',
    'direccion': 'C/ Hospicio 4 Bajo', 'cp': '24003', 'ciudad': 'León', 'pais': 'España',
    'email': 'sales@gimpadel.com', 'tel': '+34 747 74 94 60', 'tel_link': '34747749460',
    'instagram': 'https://www.instagram.com/gim.padel/', 'linkedin': 'https://www.linkedin.com/company/gimpadel/',
    'youtube': 'https://www.youtube.com/@gimpadel8142', 'facebook': 'https://www.facebook.com/gimpadel/',
}
CIFRAS = [('+30', 'años de experiencia en el sector'), ('26', 'países'), ('+1.800', 'proyectos e intervenciones'),
          ('+1.000', 'clientes'), ('+350', 'profesionales'), ('6.000 m²', 'de producción propia')]
# detalle que aparece al pasar el ratón / enfocar cada cifra, y a dónde lleva
CIFRAS_DET = [('Tres décadas de oficio industrial detrás de cada pista.', '#empresa'),
              ('Europa, Oriente Medio y América. Preparadas para exportar.', 'blog-pistas-de-padel/exportacion-pistas-de-padel/'),
              ('Pistas nuevas, cubiertas, reformas y mantenimiento.', '#proyectos'),
              ('Clubes, ayuntamientos, hoteles y particulares.', '#proyectos'),
              ('Ingeniería, fabricación, montaje y postventa.', '#empresa'),
              ('Fabricación propia: control total de plazos y calidad.', 'blog-pistas-de-padel/como-se-fabrica-una-pista-de-padel/')]

MODELOS = {
    'pro': dict(slug='berilio-pro', nombre='Berilio Pro', tag='La mejor relación calidad-precio', img='berilio-pro', img2='berilio-pro-negro',
        corto='Diseñada para economizar tu inversión con una calidad y un diseño excelentes. Versátil, personalizable y perfecta para la exportación.',
        largo='El modelo GIMPADEL Berilio Pro es un innovador tipo de pista diseñado para economizar tu inversión sin renunciar a una calidad y un diseño excelentes. Con diseño personalizable y una gran versatilidad, está dirigido a todo tipo de instalaciones y es perfecto para la exportación.',
        notas={'Solidez': 7, 'Estética': 9, 'Rebotes': 9, 'Ritmo de juego': 7},
        rasgos=['Acero galvanizado, montantes cada 2 m', 'Focos LED dobles sobre báculo recto', 'Cualquier color de la carta RAL', 'Interior y exterior'],
        ideal='Clubes que amplían pistas, polideportivos municipales, urbanizaciones, hoteles y proyectos de exportación.',
        estructura='Montantes cada 2 m en todo el perímetro', vis='Buena, con montantes entre cristales', uso='Clubes, polideportivos, hoteles y exportación',
        meta='Pista de pádel Berilio Pro de GIMPADEL: acero galvanizado con montantes cada 2 m, vidrio templado de 10 o 12 mm y cualquier color RAL. Ficha y presupuesto.', ilum='LED tipo proyector de 200 W sobre báculo recto, o LED lineal de 240 W'),
    'panoramic': dict(slug='berilio-panoramic', nombre='Berilio Panoramic', tag='Precisión milimétrica', img='berilio-panoramic', img2='berilio-panoramic-negro',
        corto='Una pista de pádel única, diseñada con precisión milimétrica. Perfecta para jugadores y organizaciones que buscan una pista premium.',
        largo='El modelo GIMPADEL Berilio Panoramic es un tipo de pista de pádel único, diseñado con precisión milimétrica. Sus cristales sin montantes, enmarcados por una viga perimetral, ofrecen una visión panorámica limpia para jugadores y público. Perfecta para jugadores y organizaciones que buscan una pista premium.',
        notas={'Solidez': 9, 'Estética': 10, 'Rebotes': 9, 'Ritmo de juego': 8},
        rasgos=['Cristal panorámico sin montantes', 'Viga perimetral y 4 pilares de esquina', 'Báculos curvos con proyector LED', 'Interior y exterior'],
        ideal='Clubes premium, pistas de exhibición y organizaciones que buscan la mejor experiencia de juego y de público.',
        estructura='Cristal sin montantes, viga perimetral y pilares en las 4 esquinas', vis='Panorámica, sin montantes en los cristales', uso='Clubes premium y pistas de exhibición',
        meta='Pista de pádel panorámica Berilio Panoramic de GIMPADEL: cristal sin montantes, viga perimetral y LED. Interior o exterior, cualquier color RAL. Ficha técnica.', ilum='LED tipo proyector de 200 W sobre báculo curvo, o LED lineal de 240 W'),
    'full': dict(slug='berilio-full-panoramic', nombre='Berilio Full Panoramic', tag='La mejor pista del mercado', img='berilio-full-panoramic', img2='berilio-full-panoramic-frontal',
        corto='Diseño minimalista que elimina por completo los pilares de las esquinas: visión panorámica de 360° sin obstáculos. Perfecta para torneos y exhibiciones.',
        largo='El modelo GIMPADEL Berilio Full Panoramic (antes Super Panoramic) es nuestra pista de referencia. Su diseño minimalista elimina por completo los pilares de las esquinas, proporcionando una visión panorámica de 360 grados sin obstáculos visuales. Es la pista elegida para torneos, exhibiciones y pistas centrales, como las de Padel Arena Perugia o Padelprix León.',
        notas={'Solidez': 10, 'Estética': 10, 'Rebotes': 10, 'Ritmo de juego': 10},
        rasgos=['Sin pilares en esquinas: visión 360°', 'Aletas de esquina con tu logo', '2 LED lineales de 240 W por báculo', 'Interior y exterior'],
        ideal='Pistas centrales, torneos, exhibiciones, clubes de referencia y eventos con público.',
        estructura='Sin pilares en las esquinas, aletas aerodinámicas superiores', vis='Total 360°, sin pilares en las esquinas', uso='Pistas centrales, torneos y exhibiciones',
        meta='Pista de pádel Berilio Full Panoramic (antes Super Panoramic): sin pilares en las esquinas, visión 360° y LED lineal. La pista para torneos de GIMPADEL.', ilum='LED lineal: 2 luminarias de 240 W asimétricas por báculo en Z, 8 por pista (o proyector de 200 W)'),
}

# Lista de materiales de la estructura, tal cual las fichas técnicas oficiales (PDF en web/api/fichas/)
FICHA_MAT = {
    'pro': [('Pilares de esquina', '4 · doble pilar 100 × 50 × 2 mm'), ('Chapas de unión de esquina con logo', '4 · chapa 4000 × 3 mm'),
            ('Pilares de 4 m', '12 · 120 × 60 × 2 mm'), ('Pilares de 3 m', '14 · 100 × 50 × 2 mm'), ('Báculos rectos de 3 m', '4 · 100 × 50 × 2 mm'),
            ('Refuerzos de chapa en pilar', '14 · 850 × 100 × 2 mm'), ('Paneles de malla de fondo', '14 · 1994 × 995 mm'),
            ('Paneles de malla intermedios', '10 · 1994 × 2995 mm'), ('Paneles de malla de puerta', '2 · 1155 × 2000 mm')],
    'panoramic': [('Fondos panorámicos', '2 · perfil 100 × 100 × 3 mm'), ('Pilares de 3 m', '8 · 80 × 60 × 2 mm'), ('Báculos de 3 m', '4 · 80 × 60 × 2 mm'),
            ('Refuerzos de chapa en pilar', '8 · 850 × 100 × 2 mm'), ('Paneles de malla de fondo', '14 · 1994 × 995 mm'),
            ('Paneles de malla intermedios', '8 · 1994 × 2995 mm'), ('Paneles de malla de puerta', '4 · 1155 × 2000 mm'), ('Paneles de malla sobre puerta', '2 · 1994 × 995 mm')],
    'full': [('Fondos superiores panorámicos', '2 · perfil 200 × 100 × 3 mm'), ('Fondos inferiores panorámicos', '2 · perfil 100 × 100 × 3 mm'),
            ('Pilares de 3 m', '8 · 80 × 60 × 2 mm'), ('Báculos en Z o C de 3 m', '4 · 80 × 60 × 2 mm'), ('Refuerzos de chapa en pilar', '8 · 850 × 100 × 2 mm'),
            ('Paneles de malla de fondo', '14 · 1994 × 995 mm'), ('Paneles de malla intermedios', '8 · 1994 × 2995 mm'),
            ('Paneles de malla de puerta', '4 · 1155 × 2000 mm'), ('Paneles de malla sobre puerta', '2 · 1994 × 995 mm')],
}
FX_DESC = {
    'pro': 'El modelo <b>GIMPADEL Berilio Pro</b> es un <b>innovador</b> tipo de pista diseñado para <b>economizar su inversión</b> con una calidad y un diseño excelentes. Con diseño <b>personalizable</b> y una gran <b>versatilidad</b>, está dirigida a todo tipo de instalaciones y es perfecta para la <b>exportación</b>.',
    'panoramic': 'El modelo <b>GIMPADEL Berilio Panoramic</b> es un tipo de pista de pádel <b>única</b>, diseñada con <b>precisión milimétrica</b>. Perfecta para jugadores y organizaciones que buscan una <b>pista premium</b>.',
    'full': 'El modelo <b>GIMPADEL Berilio Full Panoramic</b> es <b>la mejor pista</b> del mercado. Su diseño minimalista elimina por completo los pilares en las esquinas y proporciona una <b>visión panorámica de 360 grados</b> sin obstáculos visuales. Perfecta para <b>torneos y exhibiciones</b>.',
}
FX_COV = {'pro': 'proyecto-padelta-puls5', 'panoramic': 'proyecto-padel-arena-perugia', 'full': 'proyecto-arosa-lago-flotante'}
FX_COL = ['#4a6fb5', '#9fd3ee', '#3c3d40', '#3c8fc0']
FICHA_LENGUAS = [('es', 'Español'), ('en', 'English'), ('fr', 'Français'), ('de', 'Deutsch'), ('it', 'Italiano'), ('pt', 'Português')]

PROYECTOS = [
    ('proyecto-misano-world-circuit', 'Misano World Circuit', 'Misano, Italia', 'Pista de exhibición en el circuito de MotoGP.'),
    ('proyecto-olama-leon', 'Bamvolea León', 'León, España', 'Club indoor de alto rendimiento de Bamvolea (antes Padelprix).'),
    ('proyecto-roza-rossa-estepona', 'Roza Rossa', 'Estepona, Málaga, España', 'Club con pistas GIMPADEL en gris con detalles en rosa.'),
    ('proyecto-padelino-suiza', 'Padelino', 'Suiza', 'Club indoor con pistas de césped negro y protecciones con la marca del club.'),
    ('proyecto-padel-club-switzerland', 'Padel Club Switzerland', 'Bülach, Zúrich, Suiza', 'Pistas rojas montadas sobre la pista de hielo del Sportzentrum Bülach.'),
    ('proyecto-colors-play-district', 'Colors Play District', 'Montesilvano, Italia', 'Instalación de 8 pistas cubiertas.'),
    ('proyecto-sport-house-baroni', 'Club Sport House Baroni', 'Penne, Pescara, Italia', 'Pistas bajo cubierta de madera laminada.'),
    ('proyecto-padelta-thun', 'Padelta Thun', 'Dierikon, Lucerna, Suiza', 'Centro indoor multipista.'),
    ('proyecto-excelsior-hasselt', 'Excelsior T.C.', 'Hasselt, Bélgica', 'Pistas exteriores en club de tenis.'),
    ('proyecto-la-milla-del-rio', 'La Milla del Río', 'León, España', 'Pista con cubierta Line Club.'),
    ('proyecto-padel-arena-perugia', 'Padel Arena Perugia', 'Perugia, Italia', 'Best Padel Club in Italy (Italian Padel Awards).'),
    ('proyecto-milano-urban-padel', 'Milano Urban Padel', 'Milán, Italia', 'Club indoor con pistas panorámicas.'),
    ('proyecto-padelta-milandia', 'Padelta Milandia', 'Zúrich, Suiza', 'Centro indoor bajo cubierta de madera laminada.'),
    ('proyecto-padelta-puls5', 'Padelta Puls 5', 'Zúrich, Suiza', 'Pistas en una antigua nave industrial.'),
    ('proyecto-padelite-burgos', 'Padelite', 'Burgos, España', 'Club indoor de 11 pistas.'),
    ('proyecto-medina-sport-center', 'Medina Sport Center', 'Medina del Campo, Valladolid, España', 'Club indoor con pistas Berilio Full Panoramic y zona lounge.'),
    ('proyecto-padelta-chur', 'Padelta Chur City', 'Chur, Suiza', 'Centro indoor en una antigua nave industrial, con zona lounge.'),
    ('proyecto-padelcity-alemania', 'Padel City', 'Alemania', 'Pistas panorámicas bajo arcos de madera laminada.'),
    ('proyecto-padelcity-karlsruhe', 'Padel City Karlsruhe', 'Karlsruhe, Alemania', 'Club indoor multipista.'),
    ('proyecto-club-vg-bruselas', 'Club VG', 'Bruselas, Bélgica', 'Club indoor de pistas panorámicas con césped terracota y pasarela elevada.'),
    ('proyecto-arosa-lago-flotante', 'Padelta Arosa', 'Arosa, Suiza', 'Berilio Full Panoramic sobre plataforma flotante GIMPADEL en el lago (2025).'),
    ('proyecto-az-padel-santo-tirso', 'AZ Padel', 'Santo Tirso, Portugal', 'Club indoor con varias pistas GIMPADEL de vidrio y césped azul en una nave diáfana.'),
    ('proyecto-requiao-portugal', 'Portugal Requião', 'Requião, Vila Nova de Famalicão, Portugal', 'Berilio Full Panoramic bajo una cubierta Arena Competition, entre viñedos.'),
]
PROY_HOME = ['proyecto-arosa-lago-flotante', 'proyecto-club-vg-bruselas', 'mundo-254-racquet-kenia', 'proyecto-padelta-chur']   # el 5.º azulejo es el botón «Ver todos los proyectos»   # destacados en la portada
MUNDO = [   # fotos de la sección «GIMPADEL en el mundo» (de la carpeta de proyectos por países)
    ('mundo-baden-suiza', 'Padelta Baden City', 'Baden, Suiza', 'Centro indoor en una antigua nave industrial'),
    ('mundo-requiao-portugal', 'Portugal Requião', 'Vila Nova de Famalicão, Portugal', 'Berilio Full Panoramic con cubierta Arena Competition'),
    ('mundo-tonido-paises-bajos', 'Lawn Tennis Club Tonido', 'Baarlo, Países Bajos', 'Pistas panorámicas en club de tenis'),
    ('mundo-passione-italia', 'Passione Padel', 'Italia', 'Pistas con estructura en colores RAL a elegir'),
    ('mundo-254-racquet-kenia', '254 Racquet Club', 'Kenia', 'Pista panorámica con césped violeta'),
    ('mundo-red-reino-unido', 'Bill Dixon Racquet Club', 'Workington, Reino Unido', 'Red y césped de competición'),
]
MAPA_PTS = {"España":[237,522],"Portugal":[149,520],"Francia":[366,375],"Italia":[546,469],"Suiza":[465,372],"Alemania":[496,263],"Austria":[571,346],"Bélgica":[406,276],"Países Bajos":[423,236],"Hungría":[655,345],"Reino Unido":[311,208],"Irlanda":[218,189],"Isla de Man":[275,172],"Luxemburgo":[430,299],"Grecia":[738,531],"Rumanía":[755,358]}   # posición de cada país en assets/mapa/europa.svg (viewBox 1000 × 640)
MAPA_INFO = {'España': 'Bamvolea y La Milla del Río (León), Padelite (Burgos, 11 pistas) y Medina Sport Center (Medina del Campo), entre otros proyectos', 'Portugal': 'Requião (Vila Nova de Famalicão) y AZ Padel (Santo Tirso)',
    'Italia': 'Padel Arena Perugia, Misano World Circuit, Colors Play District, Milano Urban Padel, Passione Padel…',
    'Suiza': 'Padelta Baden City, Padelta Thun y Padelta Arosa (pista flotante en el lago)', 'Países Bajos': 'Lawn Tennis Club Tonido, Baarlo',
    'Bélgica': 'Excelsior T.C., Hasselt', 'Reino Unido': 'Bill Dixon Racquet Club, Workington', 'Kenia': '254 Racquet Club'}
PAISES = ['España', 'Portugal', 'Francia', 'Italia', 'Suiza', 'Alemania', 'Austria', 'Bélgica', 'Países Bajos', 'Luxemburgo', 'Irlanda', 'Reino Unido', 'Isla de Man', 'Hungría', 'Rumanía', 'Grecia', 'Estados Unidos', 'Canadá', 'República Dominicana', 'Venezuela', 'Kuwait', 'Arabia Saudí', 'Catar', 'Kenia', 'Indonesia', 'Australia']
BANDERA = {'España': 'es', 'Portugal': 'pt', 'Francia': 'fr', 'Italia': 'it', 'Suiza': 'ch', 'Alemania': 'de', 'Austria': 'at', 'Bélgica': 'be', 'Países Bajos': 'nl', 'Luxemburgo': 'lu', 'Irlanda': 'ie', 'Reino Unido': 'gb', 'Isla de Man': 'im', 'Hungría': 'hu', 'Rumanía': 'ro', 'Grecia': 'gr', 'Estados Unidos': 'us', 'Kenia': 'ke', 'Australia': 'au', 'Canadá': 'ca', 'República Dominicana': 'do', 'Venezuela': 've', 'Kuwait': 'kw', 'Arabia Saudí': 'sa', 'Catar': 'qa', 'Indonesia': 'id'}
BANDERAS_SVG = ''.join(l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'banderas.svg'), encoding='utf-8').read().splitlines() if l.startswith('<symbol'))   # circle-flags (MIT)
CESPED = ['Mondo', 'Realturf', 'ACT Sport']
TECNO = ['Smartpadel', 'Playtomic']
ALTO_LOGO = {'mondo': 0.72, 'smartpadel': 1.0, 'act-sport': 0.9, 'playtomic': 0.9}  # tamaño óptico: equilibra logos muy anchos o compactos
def partner(pg, name, h=30):
    # Logo oficial si existe en web/assets/partners/<slug>.svg|.webp|.png; si no, el nombre en texto
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
    for ext in ('svg', 'webp', 'png'):
        f = os.path.join(SRC_ASSETS, 'partners', f'{slug}.{ext}')
        if os.path.exists(f):
            w = h * 4
            if ext == 'svg':
                vb = re.search(r'viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"', open(f, encoding='utf-8').read(2000))
                if vb: w = round(h * float(vb.group(1)) / float(vb.group(2)))
            if ext != 'svg':
                b = open(f, 'rb').read(32)
                if ext == 'png': w = round(h * int.from_bytes(b[16:20], 'big') / int.from_bytes(b[20:24], 'big'))
                else: w = round(h * _webp_w(f)[0] / _webp_w(f)[1])
            k = ALTO_LOGO.get(slug, 1)
            return f'<span class="b lg"><img src="{pg.a(f"partners/{slug}.{ext}")}" alt="{esc(name)}" width="{round(w * k)}" height="{round(h * k)}"{f' style="height:{round(h * k)}px"' if k != 1 else ''} loading="lazy"></span>'
    return f'<span class="b">{esc(name)}</span>'
# Logos de clientes (de la web anterior), en monocromo transparente: (slug, nombre, ancho, alto)
LOGOS_HOME = ['bamvolea', 'padelta', 'padel-city', 'gofit', 'ac-padel', 'momento', 'tennispark-de-oude-eik', 'padel-prix', 'nexus-padel', 'az-padel']   # logos fijos de la portada; si faltan, el cliente indicará más
CLIENTES_LOGO = [('bamvolea', 'Bamvolea León', 133, 72), ('padelta', 'Padelta', 458, 72), ('padel-city', 'Padel City', 190, 72), ('padel-club-switzerland', 'Padel Club Switzerland', 72, 72), ('gofit', 'GO fit', 239, 72), ('momento', 'Momento', 368, 72), ('padel-arena-perugia', 'Padel Arena Perugia', 58, 72), ('el-soho', 'El Soho', 247, 72), ('getfit', 'GetFit Lifestyle', 191, 72),
                 ('tennispark-de-oude-eik', 'Tennispark de Oude Eik', 251, 72), ('magister-colors-village', 'Magister Colors Village', 194, 72),
                 ('5-stelle-montesilvano', 'Centro Sportivo 5 Stelle Montesilvano', 156, 72), ('hawaii-pescara', 'Club Hawaii Pescara', 128, 72),
                 ('enjoy-oviedo', 'Enjoy Oviedo', 319, 72), ('pala-padel-terni', 'Pala Padel Terni', 72, 72), ('union-sport', 'Union Sport', 379, 144), ('club-vg', 'Club VG', 285, 48), ('padelino', 'Padelino', 264, 43)]
CLUBES = ['Padel Arena Perugia', 'Padel Club Village Napoli', 'ABD Padel', 'Anxa Sport Sintra', 'Roca Llisa',
          'Treseizero Indoor Padel Club', 'Fabs Padel Center', 'Quadrifoglio Padel Center', 'Passione Paddle', 'Bamvolea León']

# Normativa de referencia (VALIDAR con el departamento técnico antes de publicar)
NORMAS = [
    ('Reglamento de Juego FIP / FEP', 'Medidas, cerramientos, red y accesos de la pista'),
    ('UNE-EN 12150-1', 'Vidrio templado térmicamente de seguridad'),
    ('UNE 41958 IN', 'Pavimentos deportivos: planeidad, pendientes y comportamiento'),
    ('UNE-EN 15330-1', 'Superficies deportivas de césped artificial'),
    ('UNE-EN 12193', 'Iluminación de instalaciones deportivas'),
    ('UNE-EN 1090-1/-2', 'Ejecución de estructuras de acero y marcado CE'),
]

FAQ_HOME = [
    ('¿Cuánto cuesta una pista de pádel?', 'Precios orientativos: Berilio Pro desde 18.900 € + IVA, Berilio Panoramic desde 20.900 € + IVA y Berilio Full Panoramic desde 22.500 € + IVA. El precio final depende del modelo, del vidrio de 10 o 12 mm, del tipo de césped, de la iluminación y de si necesita cubierta u obra civil. Diseña tu pista en el configurador 3D y te enviamos un presupuesto cerrado en 24 horas.'),
    ('¿Qué diferencia hay entre una pista panorámica y una full panorámica?', 'La Berilio Panoramic elimina los montantes de los cristales y los enmarca con una viga perimetral. La Berilio Full Panoramic elimina además por completo los pilares de las esquinas, ofreciendo una visión de 360 grados sin obstáculos, ideal para torneos y exhibiciones.'),
    ('¿Qué normativa debe cumplir una pista de pádel?', 'Las medidas y cerramientos los fija el Reglamento de Juego de la FIP. En Europa se toman como referencia la UNE-EN 12150-1 para el vidrio templado, el informe UNE 41958 IN para el pavimento y la UNE-EN 12193 para la iluminación. Consulta nuestra guía de normativa de pistas de pádel.'),
    ('¿Fabricáis vosotros las pistas?', 'Sí. Diseñamos y fabricamos en nuestras propias instalaciones en España, lo que nos permite garantizar plazos de entrega y controlar la calidad de cada elemento. Nuestro sistema de gestión está certificado ISO 9001 e ISO 14001.'),
    ('¿Instaláis pistas fuera de España?', 'Sí. Tenemos pistas en 26 países, como Estados Unidos, Portugal, Francia, Italia, Suiza, Alemania, Austria, Bélgica, Países Bajos, Luxemburgo, Irlanda, Reino Unido, Isla de Man, Hungría, Rumanía, Grecia, Canadá, Indonesia, Kuwait, Arabia Saudí, Catar, República Dominicana, Venezuela, Kenia o Australia. Nuestro equipo de logística e instaladores se desplaza a cualquier parte del mundo.'),
    ('¿Cuánto mide una pista de pádel?', 'Una pista de pádel reglamentaria mide 20 × 10 m de superficie de juego. Los fondos tienen 4 m de altura (3 m de vidrio y 1 m de malla) y los laterales combinan vidrio escalonado de 3 y 2 m con malla metálica de 3 m en la zona central.'),
    ('¿Qué césped instaláis en vuestras pistas de pádel?', 'Somos distribuidores oficiales de césped Mondo, Realturf y ACT Sport. Instalamos césped fibrilado o texturizado (WPT) en azul, verde, negro, gris, rojo, teja, violeta, azul navy o bitono azul claro / azul oscuro (según fabricante), y te recomendamos el más adecuado según el uso y si la pista es interior o exterior.'),
    ('¿Trabajáis con Smartpadel y Playtomic?', 'Sí. GIMPADEL es partner tecnológico oficial de Smartpadel y de Playtomic, así que podemos plantear desde el proyecto la integración de sus soluciones en tu club.'),
    ('¿Qué vidrio es mejor para una pista de pádel, 10 o 12 mm?', 'Ambos son vidrio templado de seguridad conforme a la UNE-EN 12150-1. El de 12 mm aporta más rigidez y un rebote más uniforme, por eso es el habitual en clubes de alto uso y competición; el de 10 mm es una opción válida para proyectos ajustados en presupuesto.'),
    ('¿Qué incluye vuestro servicio?', 'Todo el proceso con un único interlocutor: diseño y conceptualización, fabricación en nuestras propias instalaciones, transporte internacional, instalación con nuestro equipo y mantenimiento posterior.'),
    ('¿Cuánto se tarda en fabricar una pista de pádel?', 'Trabajamos habitualmente con material en stock y, en los pedidos por encargo, el plazo de fabricación es de 6 a 8 semanas, según la carga de trabajo y el número de pistas. Con la base preparada, el montaje lleva aproximadamente 3 días por pista. El plazo exacto de fabricación, transporte y montaje te lo confirmamos en el presupuesto.'),
    ('¿Se puede poner el logo del club en la pista?', 'Sí. Podemos incluir tu logo en la protección de la red, en la entrada de la pista y, en la Berilio Full Panoramic, en las aletas de las esquinas. Además puedes elegir cualquier color RAL para la estructura.'),
]

# ------------------------------------------------------------------ UTILIDADES
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
TODOS = ['es', 'en', 'it', 'fr', 'de', 'pt']   # idiomas de la web (nl y ru descartados: traducciones antiguas conservadas en src/i18n/)
# Mientras se termina la web se trabaja solo en español; con --idiomas se generan los 7 idiomas
# (las traducciones ya hechas se conservan en src/i18n/ y solo faltará traducir lo nuevo).
# Idiomas publicados en la web (se añaden cuando su traducción está completa y revisada)
PUBLICADOS = ['es', 'en', 'it', 'fr', 'de', 'pt']
LANGS = TODOS if '--idiomas' in sys.argv else PUBLICADOS
LANG = 'es'
LNAME = {'es': 'Español', 'en': 'English', 'de': 'Deutsch', 'fr': 'Français', 'it': 'Italiano', 'pt': 'Português', 'nl': 'Nederlands', 'ru': 'Русский'}
LOCALE = {'es': 'es_ES', 'en': 'en_GB', 'de': 'de_DE', 'fr': 'fr_FR', 'it': 'it_IT', 'pt': 'pt_PT', 'nl': 'nl_NL', 'ru': 'ru_RU'}
SLUGS = {  # ruta neutra (español) -> ruta localizada
    'pistas/': {'pt': 'campos-padel/', 'en': 'padel-courts/', 'de': 'padelplaetze/', 'fr': 'terrains-padel/', 'it': 'campi-padel/', 'nl': 'padelbanen/', 'ru': 'korty-padel/'},
    'cubiertas-pistas-padel/': {'pt': 'coberturas-campos-padel/', 'en': 'padel-court-covers/', 'de': 'padel-ueberdachungen/', 'fr': 'couvertures-terrains-padel/', 'it': 'coperture-campi-padel/', 'nl': 'padelbaan-overkappingen/', 'ru': 'navesy-dlya-kortov-padel/'},
    'blog-pistas-de-padel/': {'pt': 'blog-campos-padel/', 'en': 'padel-court-blog/', 'de': 'padelplatz-blog/', 'fr': 'blog-terrains-padel/', 'it': 'blog-campi-padel/', 'nl': 'padelbaan-blog/', 'ru': 'blog-korty-padel/'},
    'aviso-legal/': {'pt': 'aviso-legal/', 'en': 'legal-notice/', 'de': 'impressum/', 'fr': 'mentions-legales/', 'it': 'note-legali/', 'nl': 'juridische-kennisgeving/', 'ru': 'pravovaya-informaciya/'},
    'politica-de-privacidad/': {'pt': 'politica-de-privacidade/', 'en': 'privacy-policy/', 'de': 'datenschutz/', 'fr': 'politique-de-confidentialite/', 'it': 'privacy-policy/', 'nl': 'privacybeleid/', 'ru': 'politika-konfidencialnosti/'},
    'politica-de-cookies/': {'pt': 'politica-de-cookies/', 'en': 'cookie-policy/', 'de': 'cookie-richtlinie/', 'fr': 'politique-de-cookies/', 'it': 'cookie-policy/', 'nl': 'cookiebeleid/', 'ru': 'politika-cookie/'},
    'quienes-somos/': {'pt': 'quem-somos/', 'en': 'about-us/', 'de': 'ueber-uns/', 'fr': 'qui-sommes-nous/', 'it': 'chi-siamo/', 'nl': 'over-ons/', 'ru': 'o-nas/'},
    'contacto/': {'pt': 'contactos/', 'en': 'contact/', 'de': 'kontakt/', 'fr': 'contact/', 'it': 'contatti/', 'nl': 'contact/', 'ru': 'kontakty/'},
    'accesorios-pistas-padel/': {'pt': 'acessorios-campos-padel/', 'en': 'padel-court-accessories/', 'de': 'padelplatz-zubehoer/', 'fr': 'accessoires-terrains-padel/', 'it': 'accessori-campi-padel/', 'nl': 'padelbaan-accessoires/', 'ru': 'aksessuary-dlya-kortov-padel/'},
    'plataforma-portatil-pista-padel/': {'pt': 'plataforma-portatil-campo-padel/', 'en': 'portable-padel-court-platform/', 'de': 'mobile-padel-plattform/', 'fr': 'plateforme-portable-terrain-padel/', 'it': 'piattaforma-portatile-campo-padel/', 'nl': 'draagbaar-padelplatform/', 'ru': 'mobilnaya-platforma-dlya-korta-padel/'},
    'plataformas-pista-padel/': {'pt': 'plataformas-campo-padel/', 'en': 'padel-court-platforms/', 'de': 'padel-plattformen/', 'fr': 'plateformes-terrain-padel/', 'it': 'piattaforme-campo-padel/', 'nl': 'padelbaan-platforms/', 'ru': 'platformy-korty-padel/'},
    'plataforma-flotante-pista-padel/': {'pt': 'plataforma-flutuante-campo-padel/', 'en': 'floating-padel-court-platform/', 'de': 'schwimmende-padel-plattform/', 'fr': 'plateforme-flottante-terrain-padel/', 'it': 'piattaforma-galleggiante-campo-padel/', 'nl': 'drijvend-padelplatform/', 'ru': 'plavuchaya-platforma-dlya-korta-padel/'},
    'proyectos-pistas-padel/': {'pt': 'projetos-campos-padel/', 'en': 'padel-court-projects/', 'de': 'padelplatz-projekte/', 'fr': 'projets-terrains-padel/', 'it': 'progetti-campi-padel/', 'nl': 'padelbaan-projecten/', 'ru': 'proekty-kortov-padel/'},
    'configurador-pista-padel-3d/': {'pt': 'configurador-3d-campo-padel/', 'en': 'padel-court-3d-configurator/', 'de': 'padelplatz-3d-konfigurator/', 'fr': 'configurateur-3d-terrain-padel/', 'it': 'configuratore-3d-campo-padel/', 'nl': 'padelbaan-3d-configurator/', 'ru': 'konfigurator-3d-korta-padel/'},
    'normativa-pistas-padel/': {'pt': 'normas-campos-padel/', 'en': 'padel-court-regulations/', 'de': 'padelplatz-normen/', 'fr': 'normes-terrains-padel/', 'it': 'normativa-campi-padel/', 'nl': 'padelbaan-normen/', 'ru': 'normy-kortov-padel/'},
}
# artículos del blog: ruta localizada por idioma (si falta, se usa la española)
BLOG_SLUGS = {
    'como-montar-un-club-de-padel': {'it': 'come-aprire-un-club-di-padel', 'fr': 'comment-ouvrir-un-club-de-padel', 'de': 'padel-club-gruenden', 'pt': 'como-abrir-um-clube-de-padel', 'en': 'how-to-start-a-padel-club'},
    'como-se-fabrica-una-pista-de-padel': {'it': 'come-si-costruisce-un-campo-da-padel', 'fr': 'fabrication-terrain-de-padel', 'de': 'wie-ein-padelplatz-entsteht', 'pt': 'como-se-fabrica-um-campo-de-padel', 'en': 'how-a-padel-court-is-made'},
    'cubiertas-para-pistas-de-padel': {'it': 'coperture-per-campi-da-padel', 'fr': 'couvertures-terrains-de-padel-guide', 'de': 'padel-ueberdachung-ratgeber', 'pt': 'coberturas-para-campos-de-padel', 'en': 'padel-court-covers-guide'},
    'errores-al-elegir-pista-de-padel': {'it': 'errori-nella-scelta-del-campo-da-padel', 'fr': 'erreurs-choisir-terrain-de-padel', 'de': 'fehler-bei-der-wahl-des-padelplatzes', 'pt': 'erros-ao-escolher-campo-de-padel', 'en': 'mistakes-when-choosing-a-padel-court'},
    'exportacion-pistas-de-padel': {'it': 'esportazione-campi-da-padel', 'fr': 'exportation-terrains-de-padel', 'de': 'export-von-padelplaetzen', 'pt': 'exportacao-campos-de-padel', 'en': 'padel-court-export'},
    'iluminacion-pistas-de-padel': {'it': 'illuminazione-campi-da-padel', 'fr': 'eclairage-terrains-de-padel', 'de': 'padelplatz-beleuchtung', 'pt': 'iluminacao-campos-de-padel', 'en': 'padel-court-lighting'},
    'internacionalizacion-del-padel': {'it': 'internazionalizzazione-del-padel', 'fr': 'internationalisation-du-padel', 'de': 'internationalisierung-des-padel', 'pt': 'internacionalizacao-do-padel', 'en': 'padel-internationalisation-premier-padel'},
    'padelta-campeon-one-point-challenge-tour': {'it': 'padelta-campione-one-point-challenge-tour', 'fr': 'padelta-champion-one-point-challenge-tour', 'de': 'padelta-gewinnt-one-point-challenge-tour', 'pt': 'padelta-campea-one-point-challenge-tour', 'en': 'padelta-wins-one-point-challenge-tour'},
    'pista-panoramica-o-normal': {'it': 'campo-panoramico-o-standard', 'fr': 'terrain-panoramique-ou-classique', 'de': 'panorama-oder-standard-padelplatz', 'pt': 'campo-panoramico-ou-normal', 'en': 'panoramic-vs-standard-padel-court'},
    'premios-gimpadel-padelcyl-fele': {'it': 'premi-gimpadel-padelcyl-fele', 'fr': 'prix-gimpadel-padelcyl-fele', 'de': 'auszeichnungen-gimpadel-padelcyl-fele', 'pt': 'premios-gimpadel-padelcyl-fele', 'en': 'gimpadel-awards-padelcyl-fele'},
}
def loc(key, lang=None):
    lang = lang or LANG
    if lang == 'es' or key.endswith('.html'): return key
    if key.startswith('blog-pistas-de-padel/'):
        parts = key.split('/')
        if len(parts) > 2 and parts[1] in BLOG_SLUGS: parts[1] = BLOG_SLUGS[parts[1]].get(lang, parts[1]); key = '/'.join(parts)
    for k, v in SLUGS.items():
        if key.startswith(k): key = v[lang] + key[len(k):]; break
    return lang + '/' + key
MESES_L = {'es': MESES, 'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
    'de': ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'],
    'fr': ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'],
    'it': ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'],
    'nl': ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december'],
    'pt': ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'],
    'ru': ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']}
def fecha_es(iso):
    y, m, d = iso.split('-'); mm = MESES_L[LANG][int(m) - 1]; d = int(d)
    return {'es': f'{d} de {mm} de {y}', 'en': f'{d} {mm} {y}', 'de': f'{d}. {mm} {y}', 'it': f'{d} {mm} {y}', 'fr': f'{d} {mm} {y}', 'pt': f'{d} de {mm} de {y}', 'ru': f'{d} {mm} {y} г.'}.get(LANG, f'{d} {mm} {y}')
def esc(s): return html.escape(str(s), quote=True)

CFG_KEY = 'configurador-pista-padel-3d/'

class Page:
    def __init__(self, key):  # key (ruta neutra en español): '' (home) | 'pistas/berilio-pro/' | '404.html'
        self.key = key
        self.path = loc(key)
        self.depth = self.path.count('/')
    def alt(self, lang):
        rel = '../' * self.depth + loc(self.key, lang)
        if PREVIEW and (rel == '' or rel.endswith('/')): rel += 'index.html'
        return rel or './'
    def abs(self, lang): return SITE + '/' + loc(self.key, lang)
    def u(self, target=''):
        """Enlace relativo a otra página. '' = home · '#x' = ancla en home · '?q#x' = home con parámetros."""
        anchor = query = ''
        if '#' in target: target, anchor = target.split('#', 1); anchor = '#' + anchor
        if target.startswith('?'): query, target = target, ''
        if target == '' and anchor == '#configurador':   # el configurador tiene su propia página (también desde la portada)
            if self.key == CFG_KEY: return (query or '') + anchor
            target, anchor = CFG_KEY, ''
        if target == '' and not query and anchor and self.key == '': return anchor
        rel = '../' * self.depth + loc(target)
        if PREVIEW and (rel == '' or rel.endswith('/')): rel += 'index.html'
        if rel == '': rel = './'
        return rel + query + anchor
    def a(self, asset): return '../' * self.depth + 'assets/' + asset
    @property
    def canonical(self): return SITE + '/' + self.path

ALT_DEF = {'berilio-full-panoramic-frontal': 'Pista de pádel Berilio Full Panoramic de GIMPADEL, vista frontal sin pilares en las esquinas',
    'card-berilio-pro': 'Pista de pádel Berilio Pro de GIMPADEL',
    'club-indoor': 'Club de pádel indoor con pistas GIMPADEL',
    'cubierta-arena-competition': 'Cubierta Arena Competition sobre pistas de pádel',
    'fabrica-detalle': 'Fabricación de pistas de pádel en la planta de GIMPADEL en León',
    'led-perimetral-detalle': 'Iluminación LED perimetral de una pista de pádel GIMPADEL',
    'noticia-opct-campeones': 'Padelta, partner de GIMPADEL, campeón de la One Point Challenge Tour',
    'premios-gimpadel': 'Premios y menciones especiales de GIMPADEL, fabricante de pistas de pádel',
    'vista-aerea-pistas': 'Vista aérea de un club con pistas de pádel GIMPADEL'}
def alt_def(slug):
    """Texto alternativo por defecto: descriptivo para Google Imágenes y lectores de pantalla."""
    if slug in ALT_DEF: return ALT_DEF[slug]
    for x in PROYECTOS + MUNDO:
        if x[0] == slug: return f'Pistas de pádel GIMPADEL en {x[1]}, {x[2]}'
    return ''

def picture(pg, slug, alt, sizes, eager=False, cls='', ratio=None):
    s, w, h, ws = IMG[slug]
    if not alt: alt = alt_def(slug)
    av = ', '.join(f"{pg.a(f'img/{slug}-{x}.avif')} {x}w" for x in ws)
    wb = ', '.join(f"{pg.a(f'img/{slug}-{x}.webp')} {x}w" for x in ws)
    mid = ws[min(1, len(ws) - 1)]
    hh = round(mid * h / w)
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    bg = f' style="background:#2a3240 url({lqip(slug)}) 50% 45%/cover"' if eager and lqip(slug) else ''
    return (f'<picture class="{cls}"><source type="image/avif" srcset="{av}" sizes="{sizes}">'
            f'<source type="image/webp" srcset="{wb}" sizes="{sizes}">'
            f'<img src="{pg.a(f"img/{slug}-{mid}.webp")}" alt="{esc(alt)}" width="{mid}" height="{hh}" {load}{bg}></picture>')

_LQIP = {}
def lqip(slug):
    """Miniatura borrosa (≈300 bytes) en línea: se ve al instante mientras carga la imagen real, en vez de un hueco negro."""
    if slug not in _LQIP:
        import base64, io
        from PIL import Image, ImageFilter
        f = os.path.join(SRC_ASSETS, 'img', f'{IMG_ALIAS.get(slug, slug)}-{IMG[slug][3][0]}.webp')
        try:
            im = Image.open(f).convert('RGB'); im.thumbnail((24, 24))
            b = io.BytesIO(); im.filter(ImageFilter.GaussianBlur(.6)).save(b, 'WEBP', quality=45)
            _LQIP[slug] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
        except OSError:
            _LQIP[slug] = ''
    return _LQIP[slug]

DSP_GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'despiece.json')))
# Despiece: (grupo, capas, desplazamiento vertical (fracción de la altura), salida hacia fuera (fracción del ancho), principal)
# Todo se mueve en el espacio de la cámara isométrica: en vertical real (dy) o hacia fuera por el eje de su pared (u de despiece.json).
# Césped y vidrios salen primero y se desvanecen al final (DSP_OCULTA), para que solo quede la estructura.
DSP_GRUPOS = [('cesped', ['cesped'], .1, 0, False), ('vidrio', [], -.03, .04, False),
              ('luz', ['luz'], -.08, 0, False), ('baculo', ['baculo'], -.12, 0, True), ('perfil', ['perfil'], -.1, 0, True),
              ('malla', ['malla-xp', 'malla-xn', 'malla-zp', 'malla-zn'], -.04, .06, True), ('pilar', ['pilar'], -.07, 0, True),
              ('red', ['red'], -.09, 0, True), ('poste', ['poste'], -.09, 0, True)]
# Pilares quietos (anclan la estructura); mallas con su marco salen solo hacia fuera; red y postes bajan juntos.
DSP_OCULTA = ('cesped', 'vidrio', 'luz')
# 5 pasos: cada paso agrupa varias piezas (data-g = paso). El primero (acabados) se oculta al final.
DSP_PASOS = [('acabado', ['cesped', 'vidrio', 'luz'], False), ('alto', ['baculo', 'perfil'], True), ('malla', ['malla'], True),
             ('red', ['red', 'poste'], True), ('pilar', ['pilar'], True)]
DSP_PASO_DE = {g: i for i, (_, gs, _m) in enumerate(DSP_PASOS) for g in gs}
DSP_Z = ['cesped', 'red', 'poste', 'vidrio-xp', 'vidrio-zn', 'malla-xp', 'malla-zn', 'pilar', 'perfil', 'baculo', 'vidrio-xn', 'vidrio-zp', 'malla-xn', 'malla-zp', 'luz']
def _mat(key, *pref):
    """Piezas de FICHA_MAT cuyo nombre empieza por alguno de los prefijos: (nombre, nº, resto)."""
    out = []
    for n, v in FICHA_MAT[key]:
        if n.startswith(pref):
            c, _, r = v.partition(' · ')
            out.append((n, c, r))
    return out
def _dsp_fichas(key):
    m = MODELOS[key]
    bac = _mat(key, 'Báculos')[0]
    tipo = {'pro': 'Báculos rectos', 'panoramic': 'Báculos curvos', 'full': 'Báculos en Z o C'}[key]
    lista = lambda items: '; '.join(f'{c} × {n[0].lower() + n[1:]}: {r}' for n, c, r in items)
    return {
        'luz': ('Iluminación LED', '200, 240 o 320 W (hasta 788 lx) u opción perimetral de 1.000 lx.'),
        'baculo': (tipo, f'{bac[1]} báculos de 3 m, perfil {bac[2]}, montados sobre los pilares. {m["ilum"]}.'),
        'perfil': ('Perfiles y vigas de acero', (lista(_mat(key, 'Fondos', 'Chapas', 'Refuerzos')) + f'. {m["estructura"]}.')),
        'vidrio': ('Vidrio templado', '10 o 12 mm, 6+6 mm o Acoustic, por dentro de la estructura.'),
        'malla': ('Mallas · marco y malla', 'Cada panel es una pieza: marco de acero galvanizado y malla electrosoldada. ' + lista(_mat(key, 'Paneles de malla')) + '.'),
        'pilar': ('Pilares · base y orejetas', 'Cada pilar es una pieza con su placa base y sus orejetas, de acero galvanizado lacado en cualquier color RAL. Se quedan en su sitio: son el esqueleto de la pista.'),
        'red': ('Red de juego', 'Red de alta calidad a 0,88 m en el centro, con protección personalizable con el logo del club.'),
        'poste': ('Postes de tensar la red', '2 postes de acero que tensan la red a 0,92 m en los extremos, como marca el reglamento.'),
        'cesped': ('Césped artificial', 'Mondo, ACT Sport o Realturf.'),
    }
def despiece(pg, key):
    """Despiece de la pista por piezas que se separan al hacer scroll (la estructura, protagonista)."""
    m, g = MODELOS[key], DSP_GEO[key]
    fich = _dsp_fichas(key)
    capas, notas = '', ''
    # En la Pro los báculos y perfiles van con los pilares (una sola estructura): sin paso propio
    pasos = [p for p in DSP_PASOS if not (key == 'pro' and p[0] == 'alto')]
    if key == 'pro': pasos = [(k, gs + ['baculo', 'perfil'] if k == 'pilar' else gs, mn) for k, gs, mn in pasos]
    paso_de = {g_: i for i, (_, gs, _m) in enumerate(pasos) for g_ in gs}
    dy_pilar = next(d for g_, _l, d, _o, _m in DSP_GRUPOS if g_ == 'pilar')
    for grp, lays, dy, out, main in DSP_GRUPOS:
        gi = paso_de[grp]
        if key == 'pro' and grp in ('baculo', 'perfil'): dy, out = dy_pilar, 0
        if grp == 'vidrio':   # un vidrio por capa: cada luna sale por separado, con un pequeño retardo
            lays = sorted((c for c in g['l'] if c.startswith('vidrio-')), key=lambda c: (c.split('-')[1], float(c.split('-')[2].replace('_', '.'))))
        for c in lays:
            if c not in g['l']:
                continue
            l, t, w, h = g['l'][c]
            ux, uy = g['u'][c.split('-')[1]] if '-' in c else (0, 0)
            lado = [x for x in lays if x.split('-')[:2] == c.split('-')[:2]]
            kk = round(lado.index(c) / max(1, len(lado) - 1), 3) if grp == 'vidrio' else 0
            zc = '-'.join(c.split('-')[:2])
            slug = f'despiece-{key}-{c}'
            s_, W_, H_, ws = IMG[slug]
            mid = ws[min(1, len(ws) - 1)]
            sz = f'(max-width:1000px) {max(1, round(w * 100))}vw, {max(24, round(w * 760))}px'
            first = c == 'cesped'
            alt = f'Despiece de la pista de pádel GIMPADEL {m["nombre"]}: estructura, báculos, mallas, red y postes' if first else ''
            load = 'fetchpriority="high" decoding="async"' if first else 'decoding="async"'   # la pista montada se ve al entrar: nada en diferido
            pic = (f'<picture><source type="image/avif" srcset="{", ".join(pg.a(f"img/{slug}-{x}.avif") + f" {x}w" for x in ws)}" sizes="{sz}">'
                   f'<source type="image/webp" srcset="{", ".join(pg.a(f"img/{slug}-{x}.webp") + f" {x}w" for x in ws)}" sizes="{sz}">'
                   f'<img src="{pg.a(f"img/{slug}-{mid}.webp")}" alt="{esc(alt)}"{"" if alt else " aria-hidden=\"true\""} width="{mid}" height="{round(mid * H_ / W_)}" {load}></picture>')
            capas += (f'<div class="dsp-l" data-g="{gi}"{" data-h=\"1\"" if grp in DSP_OCULTA else ""} data-k="{kk}" data-s="{DSP_ESC.get(grp, 1)}" data-dy="{dy}" data-ox="{round(ux * out, 4)}" data-oy="{round(uy * out, 4)}" '
                      f'style="left:{l * 100:.2f}%;top:{t * 100:.2f}%;width:{w * 100:.2f}%;height:{h * 100:.2f}%;z-index:{DSP_Z.index(zc)}">{pic}</div>')
    n = len(pasos)
    for gi, (pk, gs, main) in enumerate(pasos):
        tt = 'Estructura · pilares, báculos y perfiles' if key == 'pro' and pk == 'pilar' else DSP_PASO_TXT[pk]
        tx = {'acabado': 'Salen y se ocultan para dejar la estructura a la vista: vidrio de 10 o 12 mm, 6+6 o Acoustic; césped Mondo, ACT Sport o Realturf; LED de 200 a 320 W o perimetral.',
              'alto': f'{fich["baculo"][0]} de 3 m sobre los pilares, y perfiles y vigas de acero galvanizado. {m["estructura"]}.',
              'red': 'Red a 0,88 m en el centro y 2 postes de acero que la tensan a 0,92 m en los extremos, como marca el reglamento.'}.get(pk) or fich[gs[0]][1]
        if key == 'pro' and pk == 'pilar': tx = f'Pilares con placa base y orejetas, báculos rectos de 3 m y perfiles, todo de acero galvanizado lacado en cualquier color RAL. {m["estructura"]}.'
        hh = ' data-h="1"' if gi == 0 else ''
        notas += f'<p class="dsp-c{"" if main else " dsp-c2"}" data-g="{gi}"{hh}><b>{gi + 1:02d}</b><span><strong>{esc(tt)}</strong>{esc(tx)}</span></p>'
    def _lb(pk): return "Estructura" if key == "pro" and pk == "pilar" else DSP_PASO_CHIP[pk]
    chips = ''.join(f'<button type="button" class="dsp-b" data-g="{gi}"{" data-h=\"1\"" if gi == 0 else ""} aria-pressed="false" aria-label="{esc(_lb(pk))}"><svg class="dsp-i" viewBox="0 0 24 24" aria-hidden="true">{DSP_IC[pk]}</svg><span class="dsp-tl">{esc(_lb(pk))}</span><span class="dsp-ts" aria-hidden="true">{esc(DSP_CORTO[pk])}</span></button>'
                    for gi, (pk, *_r) in enumerate(pasos))
    ui = (f'<div class="dsp-ui"><div class="dsp-r1"><p class="dsp-n" aria-live="polite"><b>00</b>/{n:02d}</p>'
          f'<label class="dsp-sl"><span>Montada</span><input type="range" min="0" max="100" value="0" step="1" aria-label="Grado de despiece de la pista, de montada a despiece completo"><span>Despiece</span>'
          f'<i class="dsp-hi" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22"><path d="M9 11V5.5a1.5 1.5 0 0 1 3 0V10m0-1.5a1.5 1.5 0 0 1 3 0V11m0-1a1.5 1.5 0 0 1 3 0v4.5a6 6 0 0 1-6 6h-.6a6 6 0 0 1-4.6-2.2L4.3 14.3a1.6 1.6 0 0 1 2.4-2.1L9 14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></i></label></div>'
          f'<div class="dsp-ch" role="group" aria-label="Ver una pieza">{chips}</div></div>')
    js = '<script>' + DSP_JS.replace('__G__', str(n)).replace('__P__', str(paso_de['poste'])) + '</script>'
    return (f'<div class="dsp" aria-label="Despiece de la pista {esc(m["nombre"])}"><div class="dsp-s">'
            f'<div class="dsp-k" style="aspect-ratio:{g["ar"][0]}/{g["ar"][1]}">{capas}</div><div class="dsp-cs">{notas}</div>{ui}</div></div>{js}')

DSP_PASO_TXT = {'acabado': 'Césped, vidrio y LED', 'alto': 'Báculos y perfiles', 'malla': 'Mallas · marco y malla', 'red': 'Red y postes', 'pilar': 'Pilares · base y orejetas'}
DSP_PASO_CHIP = {'acabado': 'Césped, vidrio y LED', 'alto': 'Báculos y perfiles', 'malla': 'Mallas', 'red': 'Red y postes', 'pilar': 'Pilares'}
# Botones del despiece en móvil: icono + texto corto, los cuatro o cinco en una sola fila
DSP_CORTO = {'acabado': 'Acabados', 'alto': 'Báculos', 'malla': 'Mallas', 'red': 'Red', 'pilar': 'Estructura'}
DSP_IC = {'acabado': '<path d="M3 17h18M5 17l2-9h10l2 9"/><path d="M12 3v2M7 5l1 1.5M17 5l-1 1.5"/>',
          'alto': '<path d="M8 21V7a3 3 0 0 1 3-3h7"/><path d="M15 4h5v2.5h-5zM5 21h6"/>',
          'malla': '<rect x="3.5" y="4.5" width="17" height="15" rx="1"/><path d="M3.5 9.5h17M3.5 14.5h17M9 4.5v15M15 4.5v15"/>',
          'red': '<path d="M3 8h18M3 8v9M21 8v9"/><path d="M3 11h18M3 14h18M7 8v6M11 8v6M15 8v6M19 8v6"/>',
          'pilar': '<path d="M5 21V4M12 21V4M19 21V4M3 21h18M3 4h18"/>'}
DSP_ESC = {}   # sin escalar piezas: todas en la misma perspectiva
DSP_JS = r"""(function(){var t=document.querySelector(".dsp");if(!t)return;
var S=t.querySelector(".dsp-s"),K=t.querySelector(".dsp-k"),L=[].slice.call(t.querySelectorAll(".dsp-l")),C=[].slice.call(t.querySelectorAll(".dsp-c")),
B=[].slice.call(t.querySelectorAll(".dsp-b")),R=t.querySelector(".dsp-sl input"),N=t.querySelector(".dsp-n b"),G=__G__,PO=__P__,P=0,F=-1,man=false,y0=0,k=0,lc=-2,
mob=matchMedia("(max-width:768px)"),rm=matchMedia("(prefers-reduced-motion: reduce)").matches;
function sm(x){x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)}
function ap(){var W=K.offsetWidth,H=K.offsetHeight,p=P,s=1/G,E=[],i,cur=F>=0?F:(p<.02?-1:Math.min(G-1,Math.floor(p/s))),hd=F>=0?(F===0?0:1):sm(p/(s*.85));
for(i=0;i<G;i++){var u=(p-i*s)/s;E.push(F>=0?(i===F?.75:0):(i===0?sm(u):sm(u/.3)*(1-sm((u-.72)/.28))))}
var w=F>=0?1:(cur>=1?E[cur]:0);K.style.transition="none";K.style.transform="none";
L.forEach(function(l){var d=l.dataset,g=+d.g,e=E[g];l.style.transform="translate3d("+(d.ox*W*e).toFixed(1)+"px,"+((d.dy*H+d.oy*W)*e).toFixed(1)+"px,0)";
var o=(g===0&&F!==0?1-hd:1)*((F>=0||cur>=1)&&g!==cur?1-.82*w:1);l.style.opacity=o.toFixed(3)});
var on=cur+1;C.forEach(function(c){var a=+c.dataset.g===cur;c.classList.toggle("on",a);c.classList.toggle("cur",a)});t.classList.toggle("dsp-0",cur<0);
B.forEach(function(b){var a=+b.dataset.g===(F>=0?F:cur);b.classList.toggle("dsp-off",!!b.dataset.h&&hd>.5&&!a);b.setAttribute("aria-pressed",a?"true":"false");if(a&&lc!==F&&mob.matches){var r=b.parentNode;r.scrollTo({left:b.offsetLeft-r.offsetWidth/2+b.offsetWidth/2,behavior:"smooth"})}});lc=F;
if(N)N.textContent=F>=0?(F<9?"0":"")+(F+1):(on<10?"0":"")+on;R.value=F>=0?Math.round((F+1)/G*100):Math.round(P*100);}
function place(){var r=S.getBoundingClientRect(),last=[-1e9,-1e9];C.forEach(function(c,i){if(!c.classList.contains("on"))return;
var g=c.dataset.g,y=0,n=0;L.forEach(function(l){if(l.dataset.g===g){var q=l.getBoundingClientRect();y+=q.top+q.height/2;n++}});
var s=i%2,top=Math.max(y/n-r.top-c.offsetHeight/2,last[s]+8,8);top=Math.min(top,r.height-c.offsetHeight-8);c.style.top=top+"px";last[s]=top+c.offsetHeight})}
function take(){if(!man){man=true;t.classList.add("dsp-u")}y0=scrollY}
R.addEventListener("input",function(){take();F=-1;P=R.value/100;ap()});
B.forEach(function(b){b.addEventListener("click",function(){take();var g=+b.dataset.g;F=F===g?-1:g;if(F>=0)P=1;ap()})});
if(rm){t.classList.add("dsp-rm");P=1;ap();addEventListener("resize",ap);return}
function f(){k=0;if(man){if(Math.abs(scrollY-y0)>innerHeight*.6){man=false;F=-1}else return}
var r=t.getBoundingClientRect(),h=r.height-innerHeight,p=h>0?Math.min(1,Math.max(0,-r.top/h)):0;if(Math.abs(p-P)>.0005||F>=0){P=p;ap()}}
function q(){if(!k)k=requestAnimationFrame(f)}addEventListener("scroll",q,{passive:true});addEventListener("resize",function(){ap();q()});ap();f()})()"""

def hero3d(pg):
    """Hero de la portada: interior de una cubierta y la pista por capas
    (césped con red, estructura de vidrio y malla, báculos de iluminación), que se montan una tras otra al cargar."""
    def ss(slug, ext): return ', '.join(f"{pg.a(f'img/{slug}-{x}.{ext}')} {x}w" for x in IMG[slug][3])
    def capa(slug, cls, d, alt='', extra=''):
        return (f'<div class="h3l {cls}" data-d="{d}"{"" if alt else " aria-hidden=\"true\""}><picture>'
                f'<source type="image/avif" srcset="{ss(slug,"avif")}" sizes="108vw"><source type="image/webp" srcset="{ss(slug,"webp")}" sizes="108vw">'
                f'<img src="{pg.a(f"img/{slug}-{IMG[slug][3][1]}.webp")}" alt="{alt}" width="2000" height="896" decoding="async"{extra}></picture></div>')
    alt = 'Pista de pádel panorámica de GIMPADEL con césped azul bajo una cubierta para pistas de pádel'
    return (capa('pista-padel-portada-cubierta-interior', 'h3b', '0.38', alt, ' fetchpriority="high"') + capa('pista-padel-portada-cesped-y-red', 'h3c', '0.4')
            + capa('pista-padel-portada-estructura-vidrio-malla', 'h3v', '0.42') + capa('pista-padel-portada-iluminacion', 'h3n', '0.44'))


def ld(obj): return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '</script>'

ORG = {
    '@type': ['Organization', 'LocalBusiness'], '@id': SITE + '/#org', 'name': 'GIMPADEL', 'url': SITE + '/',
    'logo': SITE + '/assets/brand/icon-512.png', 'image': SITE + '/assets/img/hero-full-panoramic-og.jpg',
    'slogan': EMPRESA['eslogan'], 'email': EMPRESA['email'], 'telephone': EMPRESA['tel'],
    'description': 'Fabricante de pistas de pádel: diseño, fabricación, instalación y mantenimiento en todo el mundo.',
    'address': {'@type': 'PostalAddress', 'streetAddress': EMPRESA['direccion'], 'postalCode': EMPRESA['cp'],
                'addressLocality': EMPRESA['ciudad'], 'addressCountry': 'ES'},
    'areaServed': 'Worldwide', 'alternateName': 'GIMPADEL Pistas de Pádel',
    'contactPoint': {'@type': 'ContactPoint', 'contactType': 'sales', 'email': EMPRESA['email'], 'telephone': EMPRESA['tel'], 'availableLanguage': ['es', 'en', 'de', 'fr', 'it', 'nl', 'ru', 'cs']},
    'award': ['Mención Especial 2025 de la Federación de Pádel de Castilla y León (Gala Padelcyl 2026)', 'Mención Especial Sector Servicios, XXXIV Día de la Empresa de FELE (Empresas de León)', 'Italian Padel Awards – Best Padel Club in Italy (Padel Arena Perugia, pistas GIMPADEL)'], 'knowsAbout': ['Pistas de pádel', 'Pistas de pádel panorámicas', 'Fabricación de pistas de pádel', 'Instalación de pistas de pádel', 'Mantenimiento de pistas de pádel', 'Normativa de pistas de pádel', 'Iluminación LED para pádel', 'Césped artificial para pádel', 'Césped Mondo', 'Césped Realturf', 'Césped ACT Sport', 'Smartpadel', 'Playtomic'],
    'memberOf': {'@type': 'Organization', 'name': 'Clúster Internacional de Pádel', 'url': 'https://www.clusterpadel.com/'},
    'hasCertification': [
        {'@type': 'Certification', 'name': 'ISO 9001 – Sistema de gestión de la calidad', 'issuedBy': {'@type': 'Organization', 'name': 'ADOK Certificación'}},
        {'@type': 'Certification', 'name': 'ISO 14001 – Sistema de gestión ambiental', 'issuedBy': {'@type': 'Organization', 'name': 'ADOK Certificación'}}],
    'sameAs': [EMPRESA['instagram'], EMPRESA['linkedin'], EMPRESA['youtube'], EMPRESA['facebook'], 'https://www.gimpadel.cz/'],
}

# ------------------------------------------------------------------ CSS (en línea en cada página)
CSS = r"""
@font-face{font-family:Montserrat;font-style:normal;font-weight:100 900;font-display:swap;src:url(%(f1)s) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:Montserrat;font-style:normal;font-weight:100 900;font-display:swap;src:url(%(f2)s) format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:Montserrat;font-style:italic;font-weight:100 900;font-display:swap;src:url(%(f3)s) format('woff2');unicode-range:U+0000-00FF,U+2000-206F,U+20AC}
@font-face{font-family:Montserrat;font-style:normal;font-weight:100 900;font-display:swap;src:url(%(f4)s) format('woff2');unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:MontFallback;src:local('Arial');size-adjust:112%%;ascent-override:85%%;descent-override:22%%}
:root{--k:#0a0a0b;--k2:#141518;--k3:#1d1f23;--ink:#17181b;--g:#444242;--mut:#5f6570;--line:#e5e8ec;--bg:#f4f5f7;--steel:#4A72B2;--steel-d:#3a5d96;--cyan:#009BDB;--grad:linear-gradient(100deg,#009BDB 0%%,#4A72B2 100%%);--r:16px;--max:1280px;--f:Montserrat,MontFallback,system-ui,sans-serif}
*{box-sizing:border-box;margin:0;padding:0}html{scroll-behavior:smooth;-webkit-text-size-adjust:100%%}
body{font-family:var(--f);color:var(--ink);background:#fff;line-height:1.6;font-size:16px;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
a{color:inherit;text-decoration:none}img,svg{display:block;max-width:100%%;height:auto}picture{display:block}
button,input,select,textarea{font:inherit;color:inherit}
:focus-visible{outline:3px solid var(--cyan);outline-offset:2px}
.skip{position:absolute;left:-999px;top:8px;background:#fff;color:#000;padding:8px 14px;z-index:999;border-radius:8px}.skip:focus{left:8px}
.w{max-width:var(--max);margin:0 auto;padding:0 24px}
.eb{font-size:.76rem;letter-spacing:.18em;text-transform:uppercase;font-weight:700;color:#3b62a1}
.dark .eb,.ph-hero .eb{color:var(--cyan)}.ph-hero .lead{color:#b6bcc6}
h1,h2,h3{line-height:1.08;letter-spacing:-.025em;font-weight:800}
h2{font-size:clamp(2rem,3.6vw,3.1rem);margin:.5rem 0 1.1rem}
h2 em,h1 em{font-style:italic;font-weight:300;color:var(--steel)}.dark h2 em,.dark h1 em{color:#9fb6dc}
.lead{font-size:1.12rem;color:var(--mut);max-width:680px}.dark .lead{color:#b6bcc6}
section{padding:clamp(48px,5vw,68px) 0}.dark{background:var(--k);color:#fff}.soft{background:var(--bg)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:.55rem;padding:.95rem 1.5rem;border-radius:999px;font-weight:700;font-size:.98rem;border:2px solid transparent;cursor:pointer;transition:background .2s,border-color .2s,transform .2s;white-space:nowrap}
.btn:hover{transform:translateY(-1px)}
.b1{background:var(--steel);color:#fff}.b1:hover{background:var(--steel-d)}
.b2{background:#fff;color:var(--k)}.b2:hover{background:#e9eef6}
.b3{border-color:rgba(255,255,255,.4);color:#fff}.b3:hover{border-color:#fff}
.b4{border-color:var(--line);background:#fff;color:var(--ink)}.b4:hover{border-color:var(--steel)}
.sm{padding:.65rem 1.1rem;font-size:.9rem}
/* header */
.hd{position:fixed;inset:0 0 auto;z-index:50;color:#fff;transition:background .3s,box-shadow .3s}
.hd.solid,.hd.always{background:rgba(10,10,11,.94);backdrop-filter:saturate(1.4) blur(10px);box-shadow:0 1px 0 rgba(255,255,255,.08)}
.hd .w{display:flex;align-items:center;justify-content:space-between;height:76px;gap:24px}
.logo img{height:38px;width:auto}
.nav{display:flex;gap:30px;list-style:none;font-weight:600;font-size:.92rem}.nav a{opacity:.82;transition:opacity .2s}.nav .ncta{display:none}.nav a:hover,.nav a[aria-current]{opacity:1;color:#9fd8f3}
.hr{display:flex;align-items:center;gap:16px}
.lgm{position:relative;font-size:.8rem;font-weight:700;letter-spacing:.05em}.lgm summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:6px;padding:.42rem .7rem;border:1px solid rgba(159,216,243,.35);border-radius:999px;letter-spacing:.08em}.lgm summary::-webkit-details-marker{display:none}.lgm summary .lgc{width:11px;height:11px;color:#9fd8f3;transition:transform .2s}.lgm[open] summary .lgc{transform:rotate(180deg)}.lgm summary:hover{border-color:#9fd8f3}
.lgm ul{position:absolute;right:0;top:calc(100%% + 8px);list-style:none;margin:0;padding:6px;background:#111214;border:1px solid #26282d;border-radius:8px;min-width:170px;z-index:60;box-shadow:0 12px 30px rgba(0,0,0,.4)}.lgm li a{display:flex;gap:10px;padding:.5rem .7rem;border-radius:5px;font-weight:500;letter-spacing:0;color:#e9ebee}.lgm li a b{width:24px;color:#9fd8f3}.lgm li a:hover,.lgm li a[aria-current]{background:#1d1f23}
.mb{display:none;background:none;border:0;color:#fff;cursor:pointer;padding:8px}
@media(max-width:1060px){.nav{display:none}.mb{display:block}.hd .btn{display:none}
 .hd.open{background:var(--k)}.hd.open .nav{display:flex;position:absolute;top:76px;left:0;right:0;flex-direction:column;background:var(--k);padding:12px 24px 28px;gap:0}.hd.open .nav a{display:block;padding:14px 0;border-bottom:1px solid #222;font-size:1.05rem}}
/* hero */
.hero{position:relative;min-height:min(86svh,760px);display:flex;align-items:center;color:#fff;background:var(--k);overflow:hidden}
.hero picture,.hero img{position:absolute;inset:0;width:100%%;height:100%%;object-fit:cover}
.hero:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(10,10,11,.9) 0%%,rgba(10,10,11,.62) 48%%,rgba(10,10,11,.1) 100%%),linear-gradient(0deg,rgba(10,10,11,.85) 0%%,transparent 45%%)}
.hero .w{position:relative;z-index:2;padding-top:104px;padding-bottom:64px;width:100%%}
.hero h1{font-size:clamp(2.5rem,6vw,5.2rem);max-width:900px;margin:.9rem 0 1.3rem}
.hero h1 em{color:#a9c3ea}
.hero p.sub{font-size:clamp(1.05rem,1.4vw,1.25rem);color:#d5dae2;max-width:600px}
.ctas{display:flex;gap:14px;flex-wrap:wrap;margin:2.2rem 0 0}
.hero .cap{position:absolute;right:96px;bottom:20px;z-index:2;font-size:.75rem;color:#aab2bd}
.h3l{position:absolute;inset:-4%%;will-change:transform}.h3m{pointer-events:none}.h3l img{object-position:50%% 55%%}.h3b picture{animation:cin 1.8s cubic-bezier(.2,.7,.2,1) both}.h3c picture{animation:h3s 1s .35s cubic-bezier(.2,.7,.2,1) both}.h3f picture{animation:h3d 1s .8s cubic-bezier(.2,.7,.2,1) both}.h3v picture{animation:h3s 1s 1.15s cubic-bezier(.2,.7,.2,1) both}.h3n picture{animation:h3d 1.1s 1.5s cubic-bezier(.2,.7,.2,1) both}@keyframes h3s{from{opacity:0;transform:scale(1.04)}to{opacity:1;transform:none}}@keyframes h3d{from{opacity:0;transform:translate3d(0,-7%%,0)}to{opacity:1;transform:none}}@media(prefers-reduced-motion:reduce){.h3l picture{animation:none!important}}.h3g{mix-blend-mode:screen;opacity:0;pointer-events:none}.hero.h3:after{background:linear-gradient(90deg,rgba(10,10,11,.8) 0%%,rgba(10,10,11,.45) 42%%,rgba(10,10,11,0) 72%%),linear-gradient(0deg,rgba(10,10,11,.75) 0%%,transparent 40%%)}@media(max-width:768px){.hero.h3{min-height:0;align-items:flex-start;background:#0a0a0b}.hero.h3 .h3l{inset:68px -12%% auto -12%%;height:calc(124vw*.448)}.hero.h3 .h3l img{object-position:50%% 50%%}.hero.h3 .w{padding-top:calc(68px + 124vw*.448 - 26px);padding-bottom:44px}.hero.h3:after{background:linear-gradient(180deg,rgba(10,10,11,.55) 0,rgba(10,10,11,0) 110px,rgba(10,10,11,0) calc(68px + 124vw*.448 - 90px),#0a0a0b calc(68px + 124vw*.448 - 4px),#0a0a0b 100%%)}}
/* cifras */
.cif{display:grid;grid-template-columns:repeat(6,1fr);border-top:1px solid #26282d}
.cif a{position:relative;display:block;padding:34px 18px;border-right:1px solid #26282d;color:inherit;text-decoration:none;overflow:hidden;transition:background .35s}
.cif a:last-child{border-right:0}
.cif a::before{content:"";position:absolute;left:0;top:0;height:2px;width:100%%;background:var(--grad);transform:scaleX(0);transform-origin:left;transition:transform .45s cubic-bezier(.2,.8,.2,1)}
.cif b{display:block;white-space:nowrap;font-size:clamp(1.5rem,2.4vw,2.3rem);font-weight:800;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent;letter-spacing:-.02em;font-variant-numeric:tabular-nums;transition:transform .35s cubic-bezier(.2,.8,.2,1)}
.cif span{display:block;font-size:.86rem;color:#b6bcc6;transition:color .35s}
.cif small{display:block;font-size:.8rem;line-height:1.45;color:#dfe4ea;max-height:0;opacity:0;transform:translateY(6px);transition:max-height .4s,opacity .3s,transform .4s,margin .4s}
.cif small i{font-style:normal;color:var(--cyan)}
.cif a:hover,.cif a:focus-visible{background:#15171b}
.cif a:hover::before,.cif a:focus-visible::before{transform:scaleX(1)}
.cif a:hover b,.cif a:focus-visible b{transform:translateY(-3px)}
.cif a:hover span,.cif a:focus-visible span{color:#fff}
.cif a:hover small,.cif a:focus-visible small{max-height:5em;opacity:1;transform:none;margin-top:8px}
@media(hover:none){.cif small{max-height:none;opacity:.75;transform:none;margin-top:6px;font-size:.76rem}.cif small i{display:none}}
@media(max-width:900px){.cif{grid-template-columns:repeat(3,1fr)}.cif a:nth-child(3){border-right:0}.cif a{border-bottom:1px solid #26282d}}
@media(max-width:520px){.cif{grid-template-columns:repeat(2,1fr)}.cif a{padding:26px 14px;border-right:1px solid #26282d!important}.cif a:nth-child(2n){border-right:0!important}}
.gck{position:fixed;left:16px;bottom:16px;z-index:90;width:min(370px,calc(100vw - 32px));background:#fff;color:var(--k);border:1px solid var(--line);border-radius:14px;box-shadow:0 18px 44px -18px rgba(10,10,11,.4);padding:14px 14px 12px;font-size:.78rem;line-height:1.45;opacity:0;transform:translateY(16px);transition:opacity .3s,transform .3s}
.gck.on{opacity:1;transform:none}.gck .t{display:none}.gck p{margin:0 0 10px;color:var(--mut)}.gck p a{color:var(--k);text-decoration:underline}
.gck .bt{display:flex;align-items:center;gap:6px}.gck .btn{justify-content:center;padding:7px 14px;font-size:.78rem;min-height:0}.gck .bc{order:-1;margin-right:auto;background:none;border:0;color:var(--k);font:inherit;font-weight:600;text-decoration:underline;cursor:pointer;padding:4px 2px}
.gck .cfg{display:none;border-top:1px solid var(--line);margin:0 0 10px;padding-top:2px}.gck.c .cfg{display:block}.gck.c .bc{display:none}
.gck .ct{display:flex;align-items:center;gap:12px;padding:8px 0;border-bottom:1px solid var(--line)}.gck .ct:last-child{border-bottom:0}.gck .ct>span:first-child{flex:1}.gck .ct b{display:block;font-size:.8rem}.gck .ct small{color:var(--mut);font-size:.72rem}
.gck .sw{position:relative;flex:none;width:36px;height:20px}.gck .sw input{position:absolute;opacity:0;inset:0;margin:0;cursor:pointer}.gck .sw i{position:absolute;inset:0;border-radius:22px;background:#cfd5dd;transition:background .2s;pointer-events:none}.gck .sw i:after{content:"";position:absolute;left:3px;top:3px;width:14px;height:14px;border-radius:50%%;background:#fff;transition:transform .2s;box-shadow:0 1px 3px rgba(0,0,0,.25)}
.gck .sw input:checked+i{background:var(--k)}.gck .sw input:checked+i:after{transform:translateX(16px)}.gck .sw input:disabled+i{opacity:.45}.gck .sw input:focus-visible+i{outline:2px solid var(--cyan);outline-offset:2px}
@media(max-width:560px){.gck{left:8px;right:8px;bottom:8px;width:auto;padding:12px}}
/* trust */
.trust{background:#fff;border-bottom:1px solid var(--line)}
.trust .w{display:flex;gap:18px 28px;align-items:center;justify-content:space-between;flex-wrap:wrap;padding-top:22px;padding-bottom:22px;font-size:.86rem;font-weight:600;color:var(--g)}
.trust .ti{display:flex;align-items:center;gap:10px;line-height:1.3}.trust img{height:38px;width:auto}
.trust .tt{display:flex;gap:18px 28px;align-items:center;justify-content:space-between;flex-wrap:wrap;width:100%%}.tdu{display:none}@media(max-width:700px){.trust .w{padding-left:0;padding-right:0;overflow:hidden;-webkit-mask-image:linear-gradient(90deg,transparent,#000 8%%,#000 92%%,transparent);mask-image:linear-gradient(90deg,transparent,#000 8%%,#000 92%%,transparent)}.trust .tt{flex-wrap:nowrap;width:max-content;gap:0;animation:tmq 22s linear infinite}.trust .ti{padding-right:34px;white-space:nowrap;flex:none}.tdu{display:contents}@keyframes tmq{to{transform:translateX(-50%%)}}}@media(max-width:700px){.trust .tt{will-change:transform;-webkit-animation:tmq 22s linear infinite}.trust .w:active .tt{animation-play-state:paused}}@media(max-width:700px) and (prefers-reduced-motion:reduce){.trust .tt{animation:tmq 45s linear infinite!important}}
.trust .dot{width:8px;height:8px;border-radius:50%%;background:var(--grad)}
/* grids */
.g2{display:grid;grid-template-columns:1fr 1fr;gap:64px;align-items:center}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}
@media(max-width:960px){.g2,.g3{grid-template-columns:1fr;gap:32px}}
.pill{display:grid;grid-template-columns:1fr 1fr;gap:12px 12px;margin:22px -14px 0}
.pill>div{position:relative;padding:12px 14px;border-radius:14px;transition:background .35s,box-shadow .35s,transform .35s}
.pill>div:hover{background:#fff;box-shadow:0 18px 40px -22px rgba(10,10,11,.35);transform:translateY(-3px)}
.pill .pi{display:grid;place-items:center;flex:none;width:34px;height:34px;border-radius:10px;border:1px solid var(--line);color:var(--k);background:#fff;transition:background .35s,color .35s,border-color .35s,transform .5s cubic-bezier(.2,.8,.2,1)}
.pill .pi svg{width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.pill .pi svg *{stroke-dasharray:80;stroke-dashoffset:0}
.pill>div:hover .pi{background:var(--grad);color:#fff;border-color:transparent;transform:rotate(-6deg) scale(1.06)}
.pill>div:hover .pi svg *{animation:pdraw .9s ease forwards}
@keyframes pdraw{from{stroke-dashoffset:80}to{stroke-dashoffset:0}}
.pill h3{font-size:.9rem;text-transform:uppercase;letter-spacing:.05em;line-height:1.2;display:flex;align-items:center;gap:12px;margin-bottom:8px;position:relative;padding-bottom:10px}
.pill h3:after{content:"";position:absolute;left:46px;bottom:0;width:28px;height:3px;background:var(--grad);border-radius:2px;transition:width .45s cubic-bezier(.2,.8,.2,1)}
.pill>div:hover h3:after{width:64px}
.js .pill.rv{opacity:1;transform:none}
.js .pill.rv>div{opacity:0;transform:translateY(18px);transition:opacity .6s,transform .6s,background .35s,box-shadow .35s}
.js .pill.rv.in>div{opacity:1;transform:none}
.js .pill.rv.in>div:hover{transform:translateY(-3px)}
.js .pill.rv>div:nth-child(1){transition-delay:0.00s,0.00s,0s,0s}.js .pill.rv>div:nth-child(2){transition-delay:0.09s,0.09s,0s,0s}.js .pill.rv>div:nth-child(3){transition-delay:0.18s,0.18s,0s,0s}.js .pill.rv>div:nth-child(4){transition-delay:0.27s,0.27s,0s,0s}.js .pill.rv>div:nth-child(5){transition-delay:0.36s,0.36s,0s,0s}.js .pill.rv>div:nth-child(6){transition-delay:0.45s,0.45s,0s,0s}
.js .pill.rv.in>div:hover{transition-delay:0s}
@media(min-width:961px){#empresa .g2{align-items:stretch}#empresa .vfab{aspect-ratio:auto!important;min-height:100%%}}
@media(max-width:560px){.pill{grid-template-columns:1fr;gap:4px;margin:22px -12px 0}.pill>div{padding:10px 12px}}
.pill p{font-size:.95rem;color:var(--mut)}.dark .pill p{color:#b6bcc6}
@media(max-width:600px){.pill{grid-template-columns:1fr}}
.ph{border-radius:22px;overflow:hidden;position:relative}.ph img{width:100%%;height:100%%;object-fit:cover}
/* modelos */
.vfab{position:relative}.vmod{position:fixed;inset:0;z-index:200;background:rgba(10,10,11,.88);display:grid;place-items:center;padding:24px;animation:vfi .25s ease}
.vbox{position:relative;width:min(1200px,100%%,calc((100vh - 140px)*16/9))}.vfr{position:relative;aspect-ratio:16/9;background:#000;border-radius:14px;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.5)}.vfr iframe{position:absolute;inset:0;width:100%%;height:100%%;border:0}
.vx{position:absolute;right:0;top:-48px;width:40px;height:40px;border-radius:50%%;border:0;background:#fff;color:var(--k);font-size:1.6rem;line-height:1;cursor:pointer}
.vyt{display:inline-block;margin-top:12px;color:#c3c9d2;font-size:.85rem;text-decoration:underline}@keyframes vfi{from{opacity:0}}
.vplay{all:unset;cursor:pointer;position:absolute;inset:0;display:block}.vplay img{width:100%%;height:100%%;object-fit:cover;transition:transform .6s}.vplay:hover img{transform:scale(1.03)}
.vplay::after{content:"";position:absolute;inset:0;background:linear-gradient(0deg,rgba(10,10,11,.75),rgba(10,10,11,0) 55%%)}
.vpi{position:absolute;left:50%%;top:50%%;z-index:1;width:84px;height:84px;margin:-42px 0 0 -42px;border-radius:50%%;background:#fff;color:var(--k);display:grid;place-items:center;box-shadow:0 0 0 10px rgba(255,255,255,.22);transition:transform .25s,box-shadow .25s}
.vpi svg{width:30px;height:30px;margin-left:4px}.vplay:hover .vpi{transform:scale(1.08);box-shadow:0 0 0 16px rgba(255,255,255,.18)}.vplay:focus-visible .vpi{outline:3px solid var(--cyan);outline-offset:6px}
.vpt{position:absolute;left:24px;bottom:22px;z-index:1;color:#d5d9df;font-size:.85rem}.vpt b{display:block;color:#fff;font-size:1.2rem}
.mc{background:#fff;border:1px solid var(--line);border-radius:22px;overflow:hidden;display:flex;flex-direction:column;transition:box-shadow .3s,transform .3s}
.mc:hover{transform:translateY(-4px);box-shadow:0 24px 60px rgba(10,20,40,.12)}
.mc .im{aspect-ratio:1.72;background:#fff;position:relative;overflow:hidden}.mc .im img{transition:transform .6s cubic-bezier(.2,.7,.2,1)}@media(hover:hover){.mc:hover .im img{transform:scale(1.03)}}.mc .im img{width:100%%;height:100%%;object-fit:contain;padding:6px}
.mc .bd{padding:26px 26px 28px;display:flex;flex-direction:column;flex:1}
.mc h3{font-size:1.55rem}.mc .tg{font-size:.78rem;font-weight:700;text-transform:uppercase;letter-spacing:.12em;color:var(--steel);margin:.2rem 0 .8rem}
.mc p{font-size:.95rem;color:var(--mut)}.mcs{display:grid;grid-template-columns:42%% 1fr;align-items:center;color:inherit}.mcs .im{aspect-ratio:1.72}.mcs .bd{padding:18px 22px}.mcs h3{font-size:1.25rem}.mcs .tg{margin-bottom:.5rem}.mcg{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:40px}@media(max-width:700px){.mcg{grid-template-columns:1fr;gap:14px}.mcs .bd{padding:14px 16px}.mcs h3{font-size:1.1rem}}.mcl{font-size:.85rem;font-weight:700;color:var(--steel)}.mcf{list-style:none;padding:0;margin:0 0 18px;font-size:.88rem;display:grid;gap:5px}.mcf li{list-style:none}.mcf .y{color:var(--ink);font-weight:600}.mcf .n{color:#6b7380}.mcf .u{margin-top:4px;padding-top:9px;border-top:1px solid var(--line);color:var(--mut)}.mcf .u b{color:var(--ink);margin-right:4px}.mcc{margin-top:26px;text-align:center;font-size:.9rem;color:var(--mut)}
.bars{display:grid;gap:9px;margin:20px 0 24px}
.bar{display:grid;grid-template-columns:118px 1fr 40px;align-items:center;gap:10px;font-size:.82rem;font-weight:600}
.bar i{display:block;height:6px;border-radius:6px;background:#e7eaf0;position:relative;overflow:hidden}.bar i:after{content:"";position:absolute;inset:0;width:var(--v);background:var(--grad);border-radius:6px}
.bar span{text-align:right;color:var(--mut)}
.mc .ac{margin-top:auto;display:flex;flex-wrap:wrap;gap:8px}.mc .ac .btn{flex:1 1 auto;padding:.68rem .8rem;font-size:.86rem;white-space:nowrap;gap:.45rem}
.fdt{position:relative;overflow:hidden;isolation:isolate;transition:color .3s,border-color .3s,transform .25s,box-shadow .3s}
.fdt::before{content:"";position:absolute;inset:0;z-index:-1;opacity:0;transition:opacity .35s;background:linear-gradient(rgba(255,255,255,.09) 1px,transparent 1px) 0 0/8px 8px,linear-gradient(90deg,rgba(255,255,255,.09) 1px,transparent 1px) 0 0/8px 8px,linear-gradient(rgba(255,255,255,.16) 1px,transparent 1px) 0 0/32px 32px,linear-gradient(90deg,rgba(255,255,255,.16) 1px,transparent 1px) 0 0/32px 32px,#123a6e}
.fdt::after{content:"";position:absolute;inset:4px;border:1px dashed rgba(255,255,255,.55);border-radius:inherit;opacity:0;transform:scale(1.08);transition:opacity .35s,transform .45s cubic-bezier(.2,.8,.2,1)}
.fdt .pl{width:21px;height:13px;flex:none;fill:none;stroke:currentColor;stroke-width:1.5;stroke-dasharray:90;stroke-dashoffset:0}
.fdt:hover,.fdt:focus-visible{color:#fff;border-color:#123a6e;box-shadow:0 10px 24px -10px rgba(18,58,110,.7)}.fdt:hover::before,.fdt:focus-visible::before{opacity:1;animation:fdg 6s linear infinite}
.fdt:hover::after,.fdt:focus-visible::after{opacity:1;transform:none}.fdt:hover .pl,.fdt:focus-visible .pl{animation:fdd 1.1s ease-out both;stroke:#7fd3ff}
@keyframes fdd{from{stroke-dashoffset:90}to{stroke-dashoffset:0}}@keyframes fdg{to{background-position:16px 16px,16px 16px,32px 32px,32px 32px,0 0}}
.btn.c3d{background:var(--k);color:#fff;border-color:var(--k)}.btn.c3d:hover{background:#000;border-color:#000}
.btn.b2.c3d{background:#fff;color:var(--k);border-color:#fff}.btn.b2.c3d:hover{background:#fff;border-color:#fff}
.c3d{transition:transform .2s,box-shadow .2s}.snd{position:relative;overflow:hidden;background:linear-gradient(100deg,var(--steel),#0a7fd0 55%%,var(--cyan));border:0;box-shadow:0 12px 26px -12px rgba(0,150,255,.7);transition:transform .2s,box-shadow .2s}.snd:before{content:"";position:absolute;inset:0;background:linear-gradient(100deg,transparent 30%%,rgba(255,255,255,.35) 50%%,transparent 70%%);transform:translateX(-120%%);transition:transform .7s}.snd:hover{transform:translateY(-2px);box-shadow:0 16px 30px -12px rgba(0,170,255,.85)}.snd:hover:before{transform:translateX(120%%)}.snd span{position:relative}.snd .pl{position:relative;width:18px;height:18px;flex:none;fill:none;stroke:#fff;stroke-width:1.8;stroke-linejoin:round;transition:transform .35s cubic-bezier(.2,.8,.2,1)}.snd:hover .pl{transform:translate(4px,-4px) rotate(-8deg)}.snd:active{transform:translateY(0)}.c3d .cu{width:17px;height:17px;flex:none;color:var(--cyan);transition:transform .6s cubic-bezier(.2,.8,.2,1)}
.c3d:hover{transform:translateY(-2px);box-shadow:0 10px 22px -10px rgba(10,10,11,.55)}.c3d:hover .cu{transform:perspective(80px) rotateY(180deg)}
@media(max-width:600px){.mc .ac .btn{white-space:nowrap;padding:.66rem .6rem;font-size:.82rem}.mc .fdt .pl{display:none}}
table.cmp{width:100%%;border-collapse:collapse;margin-top:48px;font-size:.93rem;background:#fff;border-radius:16px;overflow:hidden;border:1px solid var(--line)}
.cmp th,.cmp td{padding:15px 18px;text-align:center;border-bottom:1px solid var(--line)}.cmp th{background:var(--k);color:#fff;font-weight:700}
.cmp td:first-child,.cmp th:first-child{text-align:left;font-weight:600}.cmp .y{color:var(--steel);font-weight:800}.cmp .n{color:#b9bec6}
.sx{overflow-x:auto}
/* configurador */
.cfg{display:grid;grid-template-columns:1.6fr 1fr;gap:28px;margin-top:44px;align-items:start}
@media(max-width:1060px){.cfg{grid-template-columns:1fr}}
.vw{position:relative;border-radius:22px;overflow:hidden;background:#eef1f5;aspect-ratio:16/10}
.vw canvas{display:block;cursor:grab;touch-action:none}@media(max-width:1060px){.cfg.pin .vw{position:sticky;top:76px;z-index:6;box-shadow:0 14px 30px rgba(0,0,0,.35)}}.vw canvas:active{cursor:grabbing}
.vw .vs{position:absolute;top:14px;left:14px;display:flex;gap:6px;flex-wrap:wrap;z-index:2}
.vw .vs button{background:rgba(255,255,255,.94);border:1px solid #dfe3e9;color:var(--k);font-weight:700;font-size:.78rem;padding:.42rem .8rem;border-radius:999px;cursor:pointer}
.vw .vs button:hover{background:var(--k);color:#fff}
.vw .mn{position:absolute;top:14px;right:14px;background:var(--k);color:#fff;font-weight:800;padding:.42rem .85rem;border-radius:10px;font-size:.84rem;z-index:2}
.vw .ht{position:absolute;bottom:12px;left:14px;font-size:.76rem;color:#5f6570;background:rgba(255,255,255,.9);padding:.25rem .6rem;border-radius:6px}
.vw .ld{position:absolute;inset:0;display:grid;place-items:center;color:#5f6570;font-weight:600}
.vw .ld picture,.vw .ld img{position:absolute;inset:0;width:100%%;height:100%%;object-fit:contain;opacity:.35}
@media(max-width:700px){.vw{aspect-ratio:4/3}.vw .mn{top:auto;bottom:12px;right:12px;font-size:.74rem}.vpw{right:auto;left:12px;bottom:12px;font-size:.74rem;padding:.42rem .8rem .42rem .62rem}.vw .ht{display:none}.vw .vs button{font-size:.72rem;padding:.35rem .6rem}}
.st{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:16px}@media(max-width:700px){.st{grid-template-columns:1fr}}
.sp{background:var(--k2);border:1px solid #26282d;border-radius:16px;padding:18px 18px 20px}.sp.f{grid-column:1/-1}
.s1x{display:flex;flex-wrap:wrap;gap:12px;align-items:stretch;margin-top:14px}.s1x .tz{margin-top:0;flex:1 1 260px}.bacs{display:flex;align-items:center;gap:6px;padding:6px 10px;border:1px solid #2c2f35;border-radius:14px;background:#121417}.vdl{display:block;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:#9aa1ab;margin-bottom:6px}.bac{display:flex;flex-direction:column;align-items:center;gap:2px;background:none;border:1px solid transparent;border-radius:10px;padding:4px 8px;color:#9aa1ab;cursor:pointer;font:inherit;font-size:.7rem;transition:all .2s}.bac svg{width:26px;height:32px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}.bac .lp{stroke-width:3.4}.bac:hover{color:#fff;background:#1b1e23}.bac[aria-pressed=true]{color:#fff;border-color:var(--cyan);background:#0f1f2c;box-shadow:0 0 0 1px var(--cyan)}.bac[aria-pressed=true] .lp{stroke:var(--cyan)}.vd{margin-top:4px}.ilh{font-style:normal;font-weight:400;text-transform:none;letter-spacing:0;color:#9aa1ab;font-size:.78rem;margin-left:6px}.ilt{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}.ilt .o{position:relative}.ilt input{position:absolute;opacity:0;width:1px;height:1px}.ilt .o label{position:relative;display:flex;flex-direction:column;align-items:center;gap:2px;height:100%%;padding:14px 4px 9px;border:1px solid #2c2f35;border-radius:12px;background:#121417;color:#9aa1ab;cursor:pointer;text-align:center;transition:all .2s}.ilt svg{width:34px;height:34px;fill:none;stroke:#c7ccd4;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;transition:transform .35s cubic-bezier(.3,1.4,.5,1)}.ilt .ac{stroke:#9fd4ff}.ilt .ry{stroke:#ffd84d;opacity:.35;transition:opacity .3s}.ilt .no{stroke:#e5484d}.ilt b{font-size:.8rem;color:#fff;white-space:nowrap}.ilt small{font-size:.66rem;line-height:1.25;color:#9aa1ab}.ilt .ud{position:absolute;top:5px;right:6px;font-size:.6rem;font-weight:700;color:#9fd4ff;letter-spacing:.04em}.ilt .o label:hover{border-color:#4a5260}.ilt .o label:hover svg{transform:translateY(-2px)}.ilt .o input:checked+label{border-color:var(--cyan);background:#0f1f2c;box-shadow:0 0 0 1px var(--cyan)}.ilt input:checked+label .ry{opacity:1;filter:drop-shadow(0 0 3px rgba(255,216,77,.8))}.ilt input:checked+label .ac{stroke:var(--cyan)}.ilt input:focus-visible+label{outline:2px solid var(--cyan)}@media(max-width:700px){.ilt{grid-template-columns:repeat(3,1fr)}}.cfg>*{min-width:0}.vpw{position:absolute;right:14px;bottom:14px;z-index:2;width:auto;display:flex;align-items:center;gap:8px;background:rgba(255,255,255,.94);border:1px solid #dfe3e9;color:var(--k);font-weight:700;font-size:.8rem;padding:.5rem .95rem .5rem .75rem;border-radius:999px;cursor:pointer;box-shadow:0 6px 18px -8px rgba(0,0,0,.4);transition:all .25s}.vpw svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round}.vpw:hover{transform:translateY(-1px)}@media(max-width:700px){.vpw{right:auto;left:12px;bottom:12px;font-size:.74rem;padding:.42rem .8rem .42rem .62rem}.gh{white-space:normal}}.vpw[aria-pressed=true]{background:#ffd84d;border-color:#ffd84d;color:#0b0c0e;box-shadow:0 0 22px rgba(255,216,77,.7)}.fab{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:12px}.fab input{position:absolute;opacity:0;width:1px;height:1px}.fab .o{position:relative}.fab .o label{display:flex;align-items:center;justify-content:center;height:100%%;padding:8px 4px;border:1px solid #2c2f35;border-radius:10px;background:#121417;color:#9aa1ab;cursor:pointer;font-size:.76rem;font-weight:700;letter-spacing:.01em;white-space:nowrap;transition:all .2s}.fab .o label:hover{color:#fff;border-color:#4a5260}.fab .o input:checked+label{color:#fff;font-weight:700;border-color:var(--cyan);background:#0f1f2c;box-shadow:0 0 0 1px var(--cyan)}.fab input:focus-visible+label{outline:2px solid var(--cyan)}.cvl{margin-top:2px}.sp .op.cl .o[hidden]{display:none}.ilr{display:flex;gap:8px;align-items:stretch}.ilr select{flex:1;min-width:0;font-size:.88rem}.pwr{display:flex;align-items:center;justify-content:center;gap:6px;flex:none;width:46px;padding:0;border:1px solid #2c2f35;border-radius:12px;background:#121417;color:#d5d9df;font:inherit;font-size:.8rem;font-weight:700;cursor:pointer;transition:all .25s}.pwr svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round}.pwr:hover{border-color:#4a5260;color:#fff}.pwr[aria-pressed=true]{color:#0b0c0e;background:#ffd84d;border-color:#ffd84d;box-shadow:0 0 18px rgba(255,216,77,.55)}.vdi{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;flex:1;min-width:0}.vdi input{position:absolute;opacity:0;width:1px;height:1px}.vdi .o label{display:flex;flex-direction:column;align-items:center;gap:2px;padding:6px 2px 7px;border:1px solid #2c2f35;border-radius:10px;background:#121417;color:#9aa1ab;cursor:pointer;font-size:.72rem;font-weight:600;white-space:nowrap;transition:all .2s}.vdi svg{width:30px;height:32px;flex:none}.vdi rect{fill:rgba(159,212,255,.22);stroke:#9fd4ff;stroke-width:1.4}.vdi .il{stroke:#9fd4ff;stroke-width:1;stroke-dasharray:2 2}.vdi .sw{fill:none;stroke:#9fd4ff;stroke-width:1.6;stroke-linecap:round}.vdi label:hover{color:#fff;border-color:#4a5260}.vdi .o input:checked+label{color:#fff;font-weight:600;border-color:var(--cyan);background:#0f1f2c;box-shadow:0 0 0 1px var(--cyan)}.vdi input:checked+label rect{fill:rgba(0,170,255,.35)}.vdi input:focus-visible+label{outline:2px solid var(--cyan)}.tz{position:relative;display:flex;align-items:center;gap:14px;margin-top:14px;padding:10px 14px;border:1px solid #2c2f35;border-radius:14px;background:#121417;cursor:pointer;max-width:380px;transition:border-color .2s,background .2s}.tz:hover{border-color:#4a5260}.tz input{position:absolute;opacity:0;width:1px;height:1px}.tzi{width:48px;height:30px;flex:none}.tzr{fill:#1b2d45;stroke:#9fd4ff;stroke-width:1.6;transform-origin:24px 15px;transition:transform .35s cubic-bezier(.3,1.4,.5,1)}.tzl{stroke:#9fd4ff;stroke-width:1;fill:none;opacity:.7;transform-origin:24px 15px;transition:transform .35s cubic-bezier(.3,1.4,.5,1)}.tzt{flex:1;line-height:1.25}.tzt b{display:block;font-size:.88rem;color:#fff}.tzt small{font-size:.75rem;color:#9aa1ab}.tzs{flex:none;width:42px;height:24px;border-radius:99px;background:#2c2f35;position:relative;transition:background .25s}.tzs:after{content:"";position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%%;background:#fff;transition:transform .25s;box-shadow:0 1px 3px rgba(0,0,0,.4)}.tz:has(input:checked){border-color:var(--cyan);background:#0f1f2c;box-shadow:0 0 0 1px var(--cyan)}.tz input:checked~.tzs{background:var(--cyan)}.tz input:checked~.tzs:after{transform:translateX(18px)}.tz input:checked~.tzi .tzr,.tz input:checked~.tzi .tzl{transform:scaleY(.62)}.tz input:focus-visible~.tzs{outline:2px solid var(--cyan);outline-offset:2px}.sp .op.cl{background:none;padding:0;margin:0;border-radius:0;display:flex}.bic{margin-top:12px}.bic .tz{margin-top:0}.tzb{fill:#9fd4ff;opacity:0;transition:opacity .3s}.tz input:checked~.tzi .tzb{opacity:.85}.bc2 .rxp b{color:#fff;font-weight:600}.bic[hidden]{display:none}.bk{display:flex;gap:8px;align-items:center;font-size:.84rem;color:#d5d9df;cursor:pointer}.bk input{accent-color:var(--cyan);width:16px;height:16px}.bc2{display:none;margin-top:10px;padding-left:4px}.bic.on .bc2{display:block}.cl .rx{background:conic-gradient(#e53935,#fdd835,#43a047,#1e88e5,#8e24aa,#e53935)!important}.rxr{display:flex;gap:10px;align-items:center;margin-top:10px;flex-wrap:wrap}.rxr[hidden]{display:none}.rxp{display:flex;gap:8px;align-items:center;font-size:.82rem;color:#d5d9df;cursor:pointer}.rxp input{width:44px;height:34px;border:1px solid #2c2f35;border-radius:8px;background:none;padding:2px;cursor:pointer}.rxr input[type=text]{flex:1;min-width:160px}.lgu{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:center;margin:0}.lgb{display:inline-flex;gap:7px;align-items:center;padding:6px 0;font-weight:600;font-size:.8rem;color:var(--b,#3f6fbf);cursor:pointer}.lgb svg{width:16px;height:16px}.lgb:hover span{text-decoration:underline}.lgb:hover{text-decoration:underline}.lgu small{display:none}.lgx{background:none;border:0;color:var(--mut);text-decoration:underline;cursor:pointer;font:inherit;font-size:.8rem}.grp{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}.gt{display:flex;align-items:center;gap:10px;background:var(--k2);border:1px solid #2c2f35;color:#fff;border-radius:12px;padding:8px 10px 8px 14px;cursor:pointer;text-align:left;font:inherit}.gt b{display:block;font-size:.82rem}.gt small{display:block;font-size:.74rem;color:#9aa1ab}.gt[aria-pressed=true]{border-color:var(--cyan);box-shadow:0 0 0 1px var(--cyan);background:#14202c}.gt .gx{width:22px;height:22px;border-radius:50%%;display:grid;place-items:center;color:#9aa1ab;font-size:1rem;line-height:1}.gt .gx:hover{background:#2c2f35;color:#fff}.ga{background:transparent;border:1px dashed #4a72b2;color:#9fd4ff;border-radius:12px;padding:10px 16px;font:inherit;font-weight:700;font-size:.85rem;cursor:pointer}.ga:hover{background:#101a26;border-style:solid}.gh{font-size:.82rem;color:#9aa1ab;margin-top:10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.gh b{color:#d5d9df}.adv>summary:after{display:none!important}.adv summary{cursor:pointer;list-style:none;display:flex;flex-direction:column;gap:4px}.adv summary::-webkit-details-marker{display:none}.adv summary span{font-weight:700;color:#fff}.adv summary span:after{content:" +";color:var(--cyan)}.adv[open] summary span:after{content:" −"}.adv summary i{font-weight:400;color:#9aa1ab;font-style:normal}.adv summary small{color:#9aa1ab;font-size:.8rem}.adv h3 i{font-weight:400;color:#9aa1ab;font-style:normal;text-transform:none;letter-spacing:0}.advg{display:grid;grid-template-columns:2fr 3fr;gap:10px 16px;margin-top:4px}.advg .f .oti .o label{flex-direction:row;justify-content:center;gap:8px;padding:9px 26px 9px 10px}.advg .f{grid-column:1/-1}@media(max-width:700px){.advg{grid-template-columns:1fr}.advg .f .oti .o label{flex-direction:column;padding:8px 6px 9px}}.oti{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:6px}.oti .o{position:relative}.oti input{position:absolute;opacity:0;width:1px;height:1px}.oti .o label{display:flex;flex-direction:column;align-items:center;justify-content:flex-start;gap:3px;height:100%%;padding:6px 4px 7px;border:1px solid #2c2f35;border-radius:12px;background:#121417;color:#9aa1ab;cursor:pointer;font-size:.72rem;font-weight:600;line-height:1.2;text-align:center;transition:all .2s}.oti svg{width:26px;height:26px;flex:none;fill:none;stroke:#c7ccd4;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;transition:transform .35s cubic-bezier(.3,1.4,.5,1)}.oti .ac{stroke:#9fd4ff}.oti .o label:hover{color:#fff;border-color:#4a5260}.oti .o label:hover svg{transform:translateY(-2px)}.oti .o input:checked+label{color:#fff;font-weight:600;border-color:var(--cyan);background:#0f1f2c;box-shadow:0 0 0 1px var(--cyan)}.oti input:checked+label svg{stroke:#fff}.oti input:checked+label .ac{stroke:var(--cyan)}.oti input[type=checkbox]+label:after{content:"";position:absolute;top:6px;right:6px;width:14px;height:14px;border-radius:4px;border:1.5px solid #4a5260}.oti input[type=checkbox]:checked+label:after{background:var(--cyan) url("data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%%3E%%3Cpath d='M4 8.5l2.5 2.5L12 5.5' fill='none' stroke='%%23fff' stroke-width='2'/%%3E%%3C/svg%%3E") center/12px no-repeat;border-color:var(--cyan)}.oti input:focus-visible+label{outline:2px solid var(--cyan)}.sum li.gs{display:block;border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin:10px 0;font-size:.86rem;cursor:pointer}.sum .gs.on{border-color:var(--steel);box-shadow:0 0 0 1px var(--steel)}.sum .gs b{display:flex;justify-content:space-between;font-size:.9rem}.sum .gs p{color:var(--mut);margin-top:4px;line-height:1.45}.sum .tot{display:flex;justify-content:space-between;font-weight:800;padding:10px 2px 14px;font-size:1rem}
.sp h3{font-size:.76rem;text-transform:uppercase;letter-spacing:.14em;color:var(--cyan);margin-bottom:12px;font-weight:700}
.op{display:flex;flex-wrap:wrap;gap:8px}.o{position:relative}.o input{position:absolute;opacity:0;width:1px;height:1px}
.o label{display:block;padding:.55rem .95rem;border-radius:10px;border:1px solid #3a3d44;cursor:pointer;font-size:.88rem;transition:.15s;color:#e6e9ee}
.o input:checked+label{background:#fff;color:var(--k);border-color:#fff;font-weight:700}.o input:focus-visible+label{outline:3px solid var(--cyan);outline-offset:2px}
.cl .o label{position:relative;width:38px;height:38px;padding:0;border-radius:50%%;border:0;box-shadow:inset 0 0 0 1px rgba(255,255,255,.22),0 4px 10px -4px rgba(0,0,0,.7);transition:transform .25s cubic-bezier(.3,1.4,.5,1),box-shadow .25s}.cl .o label:before{content:"";position:absolute;inset:0;border-radius:50%%;background:radial-gradient(circle at 32%% 28%%,rgba(255,255,255,.45),rgba(255,255,255,0) 45%%),radial-gradient(circle at 70%% 80%%,rgba(0,0,0,.28),rgba(0,0,0,0) 55%%);pointer-events:none}.cl .o label:hover{transform:translateY(-2px) scale(1.06)}
.cl .o input:checked+label{transform:scale(1.04);box-shadow:0 0 0 3px #121417,0 0 0 5px var(--cyan),0 0 16px rgba(0,170,255,.45)}.cl .o input:checked+label:after{content:"";position:absolute;inset:0;margin:auto;width:14px;height:14px;border-radius:50%%;background:rgba(255,255,255,.92) url("data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%%3E%%3Cpath d='M4 8.5l2.5 2.5L12 5.5' fill='none' stroke='%%23111' stroke-width='2.2'/%%3E%%3C/svg%%3E") center/12px no-repeat;box-shadow:0 1px 4px rgba(0,0,0,.4)}.cl .o input:focus-visible+label{outline:2px solid var(--cyan);outline-offset:4px}.sp .op.cl{flex-wrap:nowrap;gap:10px;padding:6px 6px 4px}.sp .op.cl .o{flex:1 1 0;min-width:0;max-width:38px}.sp .op.cl .o label{width:100%%;height:auto;aspect-ratio:1}
.cn{font-size:.8rem;color:#9aa1ab;margin-top:8px}
.sp select,.sp input[type=text]{width:100%%;background:#0f1012;border:1px solid #3a3d44;border-radius:10px;padding:.65rem .8rem;color:#fff}
.qt{display:flex;align-items:center;gap:14px}.qt button{width:42px;height:42px;border-radius:10px;border:1px solid #3a3d44;background:transparent;color:#fff;font-size:1.3rem;cursor:pointer}.qt output{font-size:1.7rem;font-weight:800;min-width:2ch;text-align:center}
.sum{background:#fff;color:var(--ink);border-radius:22px;padding:26px;position:sticky;top:96px}
.sum h3{font-size:1.3rem}.sme{display:inline-flex;align-items:center;gap:8px;font-size:.7rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--steel)}.sme:before{content:"";width:18px;height:2px;border-radius:2px;background:var(--grad)}.sum #sum-t{font-size:1.55rem;font-weight:800;letter-spacing:-.02em;line-height:1.15;margin-top:6px}.sum #sum-t em{font-style:normal;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}.sum ul{list-style:none;font-size:.9rem;margin:14px 0 18px}
.sum li{display:flex;justify-content:space-between;gap:12px;padding:7px 0;border-bottom:1px dashed var(--line)}.sum li span{color:var(--mut)}.cfl{display:inline-flex;align-items:center;gap:7px;text-align:left;margin:4px 0 12px;padding:6px 0;background:none;border:0;font:inherit;font-size:.8rem;font-weight:600;color:var(--b,#3f6fbf);cursor:pointer}.cfl svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round}.cfl:hover span{text-decoration:underline}.sum.sc .cfl,.sum.sc .cfp,.sum.sc .cfrow{display:none}.cfrow{display:flex;flex-wrap:wrap;gap:0 18px;align-items:center;margin:0 0 12px}.cfrow .cfl{margin:0}.cfp{width:100%%;justify-content:center;gap:10px;margin:8px 0 6px;background:linear-gradient(90deg,#3f66a5,#1f8fd6);color:#fff;border:0}.cfp svg{width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}.cfp:hover{filter:brightness(1.08)}
#pdfs{position:absolute;left:-10000px;top:0;width:210mm;visibility:hidden;pointer-events:none}#pdfs .pd-in{display:flex;flex-direction:column;overflow:hidden;background:#fff;font-family:Montserrat,Arial,sans-serif;color:#0a0a0b;-webkit-print-color-adjust:exact;print-color-adjust:exact}#pdfs *{box-sizing:border-box}#pdfs .pd-top{background:radial-gradient(120%% 140%% at 85%% 0%%,#173a6b 0%%,#0d1a2c 38%%,#0a0a0b 75%%);color:#fff;padding:10mm 14mm 34mm}#pdfs .pd-h{display:flex;justify-content:space-between;align-items:center}#pdfs .pd-h img{height:11mm;width:auto}#pdfs .pd-h span{font-size:8.5pt;color:#9aa3ad;letter-spacing:.06em}#pdfs .pd-eb{display:block;margin-top:7mm;font-size:7.5pt;font-weight:700;letter-spacing:.22em;text-transform:uppercase;color:#9fd8f3}#pdfs h1{margin:2mm 0 0;font-size:27pt;line-height:1;font-weight:800;text-transform:uppercase;letter-spacing:-.01em}#pdfs .pd-sub{margin:2.5mm 0 0;font-size:13pt;font-style:italic;font-weight:300;color:#7fb2f0}#pdfs .pd-img{margin:-30mm 14mm 0;background:#fff;border-radius:5mm;padding:3mm;text-align:center;box-shadow:0 5mm 12mm rgba(10,10,11,.12)}#pdfs .pd-img img{display:block;margin:0 auto;max-width:100%%;height:68mm;object-fit:contain;border-radius:3mm}#pdfs .pd-img img{height:60mm}#pdfs .pd-b{padding:3mm 14mm 0}#pdfs h2{margin:4mm 0 2.5mm;font-size:8pt;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:#3f66a5}#pdfs h2 b{color:#0a0a0b}#pdfs .pd-t{width:100%%;border-collapse:collapse}#pdfs .pd-t th,#pdfs .pd-t td{text-align:left;vertical-align:top;padding:1.6mm 0;border-bottom:1px solid #e3e6eb}#pdfs .pd-t th{width:34%%;padding-right:4mm;font-size:6.8pt;font-weight:700;letter-spacing:.15em;text-transform:uppercase;color:#6b7380;line-height:1.9}#pdfs .pd-t td{font-size:9.5pt;font-weight:600;color:#0a0a0b}#pdfs .pd-t tr:first-child th,#pdfs .pd-t tr:first-child td{border-top:2px solid #0a0a0b}#pdfs .pd-m th{width:22%%}#pdfs .pd-m td{padding-right:3mm;font-size:8.5pt}#pdfs .pd-m td.pd-hd{font-size:6.8pt;font-weight:700;letter-spacing:.15em;text-transform:uppercase;color:#3f66a5}#pdfs .pd-c{border:1px solid #e3e6eb;border-left:2px solid #3f66a5;border-radius:2.5mm;padding:2mm 3mm;break-inside:avoid}#pdfs .pd-c.pdw{grid-column:span 2}#pdfs .pd-c.pdx{grid-column:1/-1}#pdfs .pd-c span{display:block;font-size:6.5pt;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#6b7380}#pdfs .pd-c b{display:block;margin-top:.6mm;font-size:8.8pt;font-weight:700;line-height:1.3}#pdfs .pd-u{display:flex;align-items:center;gap:4mm;margin:5mm 0 0;padding:3.5mm 6mm;border-radius:999px;background:linear-gradient(90deg,#3f66a5,#1f8fd6);color:#fff;font-size:8pt}#pdfs .pd-u b{white-space:nowrap;font-size:8.5pt}#pdfs .pd-u a{color:#fff;text-decoration:none;font-size:10pt;font-weight:700;white-space:nowrap;letter-spacing:.02em}#pdfs .pd-f{margin-top:auto;background:#0a0a0b;color:#fff;padding:5mm 14mm 6mm;display:grid;grid-template-columns:1.4fr 1fr;gap:6mm;align-items:center}#pdfs .pd-f .k{font-size:7pt;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:#9fd8f3}#pdfs .pd-f p{margin:1.5mm 0 0;font-size:9pt;line-height:1.55}#pdfs .pd-f p b{font-weight:700}#pdfs .pd-f small{display:block;margin-top:2.5mm;font-size:6.8pt;color:#9aa3ad;line-height:1.45}#pdfs .pd-s{display:flex;gap:3mm;align-items:center;justify-content:flex-end}#pdfs .pd-s img{height:15mm;width:auto;background:#fff;border-radius:2mm;padding:1mm}#pdfs .pd-s span{font-size:7.5pt;font-weight:700;line-height:1.3;color:#fff;max-width:28mm}@media print{@page{size:A4;margin:0}html,body{background:#fff!important}body.pdfm>*{display:none!important}body.pdfm{margin:0!important;padding:0!important}body.pdfm>#pdfs{display:block!important;position:static;visibility:visible;width:100%%}#pdfs .pd-in{break-inside:avoid;page-break-inside:avoid}}.sum li b{text-align:right;font-weight:700}
.sum form{display:grid;gap:10px}.sum input,.sum select,.sum textarea{width:100%%;padding:.8rem 1rem;border:1px solid #d6dae0;border-radius:10px;background:#fff}
.sum textarea{min-height:72px;resize:vertical}.sum .btn{width:100%%}#send{white-space:nowrap;gap:10px}@media(max-width:480px){#send{font-size:clamp(.74rem,3.7vw,.95rem);padding-left:14px;padding-right:14px;gap:8px}}@media(max-width:380px){#send svg{display:none}}
.sum .smd{margin-top:14px}.sum #sum-t em{white-space:nowrap;hyphens:none}.smi{width:18px;height:18px;flex:none;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}.sum .smb{display:none}.sum.sc .sma{display:none}.sum.sc .smb{display:inline-flex}
.sum{scroll-margin-top:84px}.sum .s2b{display:none}.sum.sc .s2a,.sum.sc #sum,.sum.sc .lgu,.sum.sc #f-obra{display:none}.sum.sc .s2b{display:inline}.sum.sc form{margin-top:14px}.nocfg{font-size:.92rem;color:#9aa1ab;margin-top:10px}.nocfg a{color:#9fd4ff;font-weight:700;text-decoration:underline;text-underline-offset:3px}
.sm2{font-size:.8rem;color:var(--mut)}@media(max-width:560px){.sm2{white-space:normal}}.ck{display:flex;gap:10px;align-items:flex-start;font-size:.8rem;color:var(--mut)}.ck input{width:auto;margin-top:3px}.ck a{text-decoration:underline}
.hp{position:absolute;left:-9999px}
.msg{display:none;border-radius:10px;padding:14px;font-weight:600;font-size:.9rem}.msg.ok{display:block;background:#e3f3fb;color:#0b4d6b}.msg.err{display:block;background:#fde8e8;color:#8a1c1c}
/* proyectos */
.pre{background:#0f1012;color:#fff;padding:44px 0}.prg{display:grid;grid-template-columns:auto 1fr;gap:32px;align-items:center}
.prx{width:84px;height:52px;display:grid;place-items:center}.prx img{max-width:84px;max-height:52px;width:auto;height:auto}.prx picture{display:block;width:40px;height:52px;border-radius:8px;overflow:hidden}.prx picture img{width:100%%;height:100%%;max-width:none;max-height:none;object-fit:cover}
.pre .eb{color:#9fd8f3}.pre h2{color:#fff;font-size:clamp(1.3rem,2vw,1.6rem);margin:.3rem 0 0}.prm{margin-top:8px;font-size:.85rem}.prm a{color:#9fd8f3;font-weight:600}
.prl{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.prl li{list-style:none;padding:12px 14px;border:1px solid rgba(255,255,255,.12);border-radius:14px;display:grid;grid-template-columns:84px 1fr;gap:14px;align-items:center}
.prl b{display:block;font-size:.95rem;font-weight:700}.prl span{display:block;margin-top:3px;font-size:.76rem;color:#9aa1ab}
.sinst{display:flex;gap:10px;flex-wrap:wrap;margin:6px 0 10px}.sinst img{height:40px;width:auto;max-width:calc(100%% - 12px);object-fit:contain;background:#fff;border-radius:6px;padding:4px 6px;box-sizing:content-box}.sleg{font-size:.72rem!important;line-height:1.5;color:#8a9099!important}
@media(max-width:1000px){.prg{grid-template-columns:1fr;gap:20px}.prl{grid-template-columns:1fr}}
.fqs{padding:72px 0}.fqg{display:grid;grid-template-columns:.8fr 1.2fr;gap:56px;align-items:start}.fqh{position:sticky;top:100px}.fqh p{margin-top:14px;color:var(--mut);font-size:.95rem}.fqh a{color:var(--steel);font-weight:600}
.fql details{padding:15px 0}.fql summary{font-size:.98rem}.fql .fqm{border:0;padding:0}.fql .fqm>summary{margin-top:16px;padding:10px 18px;border:1px solid var(--line);border-radius:999px;display:inline-flex;font-size:.88rem;font-weight:700;color:var(--steel);cursor:pointer}.fql .fqm>summary:after{display:none}.fql .fqm[open]>summary{display:none}
@media(max-width:900px){.fqg{grid-template-columns:1fr;gap:18px}.fqh{position:static}.fqs{padding:56px 0}}
.pj{display:grid;grid-auto-flow:dense;grid-template-columns:repeat(4,1fr);grid-auto-rows:260px;gap:16px;margin-top:48px}
.pj a{position:relative;border-radius:18px;overflow:hidden;color:#fff;background:#222}
.pj a:first-child{grid-column:span 2;grid-row:span 2}.pj a:nth-child(4){grid-column:span 2}.pj a:nth-child(7){grid-column:span 2;grid-row:span 2}.pj a:nth-child(10),.pj a:nth-child(11){grid-column:span 2}.pj a:nth-child(12),.pj a:nth-child(13){grid-column:span 2;grid-row:span 2}
.pj.pj5 a{grid-column:auto;grid-row:auto}.pj.pj5 a:first-child{grid-column:span 2;grid-row:span 2}.pjm{margin-top:22px}.int{margin-top:56px;background:#f3f4f6;border-radius:24px;padding:44px 40px}@media(max-width:700px){.int{padding:28px 18px;border-radius:18px}}.int .mpd{background:#fff}
.pj picture,.ph picture{height:100%%}.pj img{width:100%%;height:100%%;object-fit:cover;transition:transform .6s}.pj a:hover img{transform:scale(1.05)}
.pj .tx{position:absolute;inset:auto 0 0 0;padding:18px 20px;background:linear-gradient(0deg,rgba(0,0,0,.82),transparent)}
.pj h3{font-size:1.08rem}.pj p{font-size:.8rem;color:#d0d5dc}
/* páginas de modelo (estilo ficha técnica PDF) */
.mh-hero{min-height:min(74svh,680px);background:#04060a}.mh-hero:before,.mh-hero:after{content:'';position:absolute;inset:-10%% -5%%;pointer-events:none}.mh-hero:before{background:radial-gradient(75%% 52%% at 50%% 0,#8ee8ff 0%%,#19b8f0 14%%,#009BDB 30%%,#3f6fbf 52%%,transparent 80%%),radial-gradient(75%% 52%% at 50%% 100%%,#8ee8ff 0%%,#19b8f0 14%%,#009BDB 30%%,#3f6fbf 52%%,transparent 80%%);-webkit-mask:radial-gradient(circle,#000 .9px,transparent 1.3px) 0 0/4px 4px;mask:radial-gradient(circle,#000 .9px,transparent 1.3px) 0 0/4px 4px;animation:tbn 7s ease-in-out infinite alternate}.mh-hero:after{background:radial-gradient(30%% 20%% at 50%% 0,rgba(150,165,255,.9),transparent 70%%),radial-gradient(30%% 20%% at 50%% 100%%,rgba(150,165,255,.9),transparent 70%%),radial-gradient(70%% 40%% at 50%% 0,rgba(0,155,219,.35),transparent 75%%),radial-gradient(70%% 40%% at 50%% 100%%,rgba(0,155,219,.35),transparent 75%%);filter:blur(28px);opacity:.55;animation:tbn 7s ease-in-out infinite alternate-reverse}@media(prefers-reduced-motion:reduce){.mh-hero:before,.mh-hero:after{animation:none}}
.fmc-i img,.pjs-p img,.pjx-r img,.afi img,.pli img,.qs-f img,.cb img,.bgc .im img{background:rgba(127,135,145,.2)}
.mc p.mpr,.mpr{margin:.1rem 0 .55rem;font-weight:700;font-size:.95rem;color:#3f66a5}.mh-pr{margin:.2rem 0 1rem;font-size:1.15rem;font-weight:700;color:#fff}.mh-pr small{margin-left:.6rem;font-size:.72rem;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:#9aa3ad}
.mh-img{position:absolute;right:max(16px,calc((100vw - 1320px)/2));top:50%%;transform:translateY(-44%%);width:min(46vw,640px);z-index:1;pointer-events:none}.mh-img img{width:100%%;height:auto;filter:drop-shadow(0 30px 40px rgba(0,0,0,.45))}.mh-hero>.w{position:relative;z-index:2}@media(max-width:1100px){.mh-img{display:none}}
.mh-hero .crumb{color:#9aa1ab}.mh-hero .crumb a{color:#d5dae2}
.mh-hero h1{font-size:clamp(2.6rem,6.4vw,5.6rem);line-height:.98;text-transform:uppercase;letter-spacing:-.01em;margin:.8rem 0 .6rem}
.mh-tag{font-size:.82rem;letter-spacing:.24em;text-transform:uppercase;color:#a9c3ea;font-weight:600;margin-bottom:1.4rem}
.mh-ik{list-style:none;padding:0;margin:22px 0 30px;display:flex;flex-wrap:wrap;gap:10px 26px}
.mh-ik li{display:flex;align-items:center;gap:10px;color:#fff;font-weight:700;font-size:.95rem}
.mh-ik svg{width:34px;height:34px;padding:7px;border-radius:10px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);fill:none;stroke:#9fd8f3;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;flex:none}
.mh-ik span{display:flex;flex-direction:column;line-height:1.15}.mh-ik small{font-size:.62rem;letter-spacing:.14em;text-transform:uppercase;color:#aab2bd;font-weight:600}
@media(max-width:640px){.mh-ik{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.mh-kv{display:grid;grid-template-columns:repeat(4,auto);justify-content:start;gap:12px;margin-top:44px}
.mh-kv div{padding:14px 18px;border:1px solid rgba(255,255,255,.16);border-radius:14px;background:rgba(255,255,255,.06);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);font-size:.7rem;letter-spacing:.14em;text-transform:uppercase;color:#aab2bd}
.mh-kv b{display:block;margin-top:4px;font-size:1.05rem;letter-spacing:0;text-transform:none;color:#fff}
.mh-mod{background:linear-gradient(180deg,#eef0f3,#fff 70%%);padding:96px 0 80px;overflow:hidden}#descripcion.mh-mod{overflow:clip}@media(min-width:769px){#descripcion.mh-mod{padding-top:48px}}#descripcion .mh-g>*{min-width:0}@media(max-width:768px){.dsp .dsp-ch{padding-right:84px;scroll-padding-right:84px}}#descripcion .mh-g{align-items:start}@media(min-width:1001px){#descripcion .mh-g>div:last-child{position:sticky;top:22vh}}.dsp{position:relative;height:340vh}.dsp-s{position:sticky;top:76px;height:calc(100vh - 76px);display:flex;flex-direction:column;align-items:center;justify-content:flex-start;padding-top:8px;box-sizing:border-box}.dsp-k{position:relative;width:100%%;max-width:calc((100vh - 300px) * 1.64);margin:0 0 min(10%%,9vh);transform-origin:50%% 50%%}.dsp-b.dsp-off{color:var(--g);border-style:dashed;background:transparent}@media(min-width:769px){.dsp-ui{margin-top:auto;padding-bottom:14px}}.dsp-l{position:absolute;will-change:transform;transition:opacity .35s}.dsp-l.dim{opacity:.13}.dsp-l picture,.dsp-l img{display:block;width:100%%;height:100%%}.dsp-cs{position:absolute;inset:0;pointer-events:none;z-index:30}.dsp-c{position:absolute;top:0;right:-3%%;margin:0;display:flex;gap:10px;align-items:flex-start;width:265px;font-size:.78rem;line-height:1.38;color:var(--g);background:rgba(255,255,255,.92);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);border:1px solid var(--line);border-radius:12px;padding:11px 13px;box-shadow:0 8px 24px rgba(10,20,40,.09);opacity:0;transition:opacity .35s,transform .35s}.dsp-c:nth-of-type(even){right:auto;left:-3%%}.dsp-c.on{opacity:1}.dsp-c b{font-size:.72rem;letter-spacing:.08em;color:var(--b,#3f6fbf)}.dsp-c strong{display:block;color:var(--k,#0a0a0b);font-size:.9rem;margin-bottom:3px}.dsp-c2{width:200px;font-size:.7rem;padding:8px 11px;background:rgba(255,255,255,.8)}.dsp-c2 strong{font-size:.78rem}.dsp-ui{position:relative;z-index:31;width:100%%;max-width:560px}.dsp-r1{display:flex;align-items:center;gap:16px}.dsp-n{margin:0;font-size:.8rem;letter-spacing:.1em;color:var(--g);white-space:nowrap;min-width:64px}.dsp-n b{font-size:1.5rem;color:var(--k,#0a0a0b);letter-spacing:0}.dsp-sl{position:relative;flex:1;display:flex;align-items:center;gap:10px;font-size:.68rem;letter-spacing:.1em;text-transform:uppercase;color:var(--g)}.dsp-sl input{flex:1;min-width:0;height:34px;accent-color:var(--b,#3f6fbf);cursor:pointer}.dsp-hi{position:absolute;left:calc(50%% - 11px);top:24px;color:var(--b,#3f6fbf);pointer-events:none;animation:dhi 1.8s ease-in-out infinite}@keyframes dhi{0%%,100%%{transform:translateX(-46px);opacity:0}20%%,80%%{opacity:1}50%%{transform:translateX(46px)}}.dsp-u .dsp-hi{display:none}.dsp-ch{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}.dsp-b{flex:none;font:inherit;font-size:.74rem;font-weight:600;padding:6px 11px;border-radius:999px;border:1px solid var(--line);background:#fff;color:var(--k,#0a0a0b);cursor:pointer;transition:background .2s,color .2s}.dsp-b:hover{border-color:var(--b,#3f6fbf)}.dsp-b[aria-pressed=true]{background:var(--k,#0a0a0b);color:#fff;border-color:var(--k,#0a0a0b)}.dsp-b:focus-visible{outline:2px solid var(--b,#3f6fbf);outline-offset:2px}.dsp-i,.dsp-ts{display:none}.dsp-i{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}@media(max-width:768px){.dsp .dsp-ch{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:5px;overflow:visible;margin:8px 0 0;padding:2px 0 4px;scroll-padding-right:0}.dsp .dsp-b{display:flex;flex-direction:column;align-items:center;gap:3px;min-width:0;padding:8px 1px 7px;border-radius:14px;font-size:.6rem;letter-spacing:-.01em;line-height:1.1}.dsp .dsp-i,.dsp .dsp-ts{display:block}.dsp .dsp-tl{display:none}.dsp .dsp-ts{max-width:100%%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}@media(max-width:380px){.dsp .dsp-b{font-size:.54rem;letter-spacing:-.02em}.dsp .dsp-ch{gap:3px}}.dsp.dsp-rm{height:auto}.dsp-rm .dsp-s{position:relative;top:auto;height:auto;min-height:calc(100vh - 76px)}.dsp-rm .dsp-hi{display:none}@media(min-width:769px){.dsp .dsp-s{display:grid;grid-template-columns:auto minmax(0,1fr);grid-template-rows:auto auto auto auto;column-gap:26px;row-gap:8px;align-content:center;justify-content:stretch;padding:12px 0 16px}.dsp .dsp-ui,.dsp .dsp-r1{display:contents}.dsp .dsp-n{grid-area:1/1;align-self:end;text-align:center;min-width:0}.dsp .dsp-sl{grid-area:2/1;flex-direction:column;justify-self:center;align-self:stretch;flex:none;min-height:200px;max-height:440px;gap:8px}.dsp .dsp-sl input{writing-mode:vertical-lr;direction:ltr;width:34px;height:auto;flex:1;min-height:0}.dsp .dsp-hi{left:44px;top:calc(50%% - 11px)}.dsp .dsp-k{grid-area:1/2/3/3;align-self:center;justify-self:center;margin:11%% 0 3%%;max-width:calc((100vh - 330px) * 1.64)}.dsp .dsp-cs{position:relative;inset:auto;grid-area:3/2;display:grid;pointer-events:auto;max-width:560px;width:100%%;justify-self:center;font-size:.92em}.dsp .dsp-c,.dsp .dsp-c:nth-of-type(even){position:relative;grid-area:1/1;left:auto;right:auto;top:auto!important;width:auto;box-sizing:border-box;padding:9px 14px;box-shadow:none;background:#fff}.dsp .dsp-c.on{opacity:0}.dsp .dsp-c.cur{opacity:1}.dsp-0 .dsp-cs:before{content:"Arrastra la barra o elige una pieza";grid-area:1/1;display:flex;align-items:center;justify-content:center;border:1px dashed var(--line);border-radius:12px;font-size:.76rem;color:var(--g)}.dsp .dsp-ch{grid-area:4/2;margin-top:4px;justify-content:center}}@media(min-width:1001px){#descripcion>.w.mh-g{max-width:1600px;grid-template-columns:minmax(0,1.9fr) minmax(300px,.72fr);gap:36px}#descripcion .mh-g>div:last-child h2{font-size:clamp(2rem,3vw,2.7rem)}#descripcion .mh-d{font-size:.95rem;line-height:1.6}#descripcion .mh-ch{grid-template-columns:1fr}}@media(max-width:768px){.dsp{height:260svh}.dsp-s{top:60px;height:calc(100svh - 60px);justify-content:center;gap:0;padding:0 0 10px}.dsp-k{width:100vw;max-width:none;margin:24%% 0 5%%}.dsp-cs{position:relative;inset:auto;width:100%%;display:grid;pointer-events:auto}.dsp-c,.dsp-c:nth-of-type(even){position:relative;grid-area:1/1;left:auto;right:auto;top:auto!important;width:auto;box-sizing:border-box;font-size:.74rem;padding:12px 14px;background:#fff;box-shadow:0 6px 18px rgba(10,20,40,.07);transform:translate3d(0,10px,0)}.dsp-c.on{opacity:0}.dsp-c.cur{opacity:1;transform:none}.dsp-c2,.dsp-c2 strong{font-size:inherit}.dsp-c2 strong{font-size:.9rem}.dsp-0 .dsp-cs:before{content:"Arrastra la barra o elige una pieza";position:absolute;inset:0;display:flex;align-items:center;justify-content:center;border:1px dashed var(--line);border-radius:12px;font-size:.78rem;color:var(--g)}.dsp-ui{max-width:none;margin-top:10px}.dsp-r1{gap:10px}.dsp-n{min-width:52px}.dsp-n b{font-size:1.25rem}.dsp-sl{gap:6px;font-size:.6rem}.dsp-sl input{height:44px}.dsp-ch{flex-wrap:nowrap;overflow-x:auto;margin:6px -20px 0;padding:2px 20px 4px;scroll-snap-type:x proximity;scrollbar-width:none;-webkit-overflow-scrolling:touch}.dsp-ch::-webkit-scrollbar{display:none}.dsp-b{scroll-snap-align:center;font-size:.76rem;padding:9px 13px}.dsp.dsp-rm{height:auto}.dsp-rm .dsp-s{top:auto;height:auto;min-height:0;padding-bottom:28px}.dsp-rm .dsp-k{margin:6%% 0 5%%}}
.mh-g{display:grid;grid-template-columns:1.25fr .9fr;gap:56px;align-items:center}
.mh-r img{width:100%%;height:auto;mix-blend-mode:multiply;transform:scale(1.08)}
.mh-d{font-size:1.1rem;line-height:1.7;color:#374151;margin:18px 0 26px}.mh-d b{color:var(--k)}
.mh-rt{display:grid;gap:16px;max-width:420px}.mh-rt div{display:grid;grid-template-columns:1fr auto;font-size:.82rem;font-weight:600;color:#374151}
.mh-rt i{grid-column:1/-1;height:6px;margin-top:6px;border-radius:6px;background:#e3e6eb;position:relative;overflow:hidden}.mh-rt i:after{content:"";position:absolute;inset:0;width:var(--v);background:var(--c);border-radius:6px}
.mh-fq{padding:52px 0}.mh-fq .w{max-width:760px}.mh-fq h2{font-size:clamp(1.4rem,2.4vw,1.9rem);margin-bottom:10px}.mh-fq details{padding:13px 0}.mh-fq summary{font-size:.95rem}.mh-fq details p{font-size:.9rem;margin-top:8px}.mh-fq .fqm{border-bottom:0}.mh-fq .fqm>summary{color:var(--steel,#3f6fb0);font-weight:700}
.mh-fx>summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap;padding:26px 30px;border-radius:20px;background:#fff;border:1px solid var(--line);box-shadow:0 10px 30px rgba(10,20,40,.06);transition:border-color .25s,box-shadow .25s}.mh-fx>summary::-webkit-details-marker{display:none}.mh-fx>summary:after,.mh-fx>summary:before{display:none!important}.mh-fx>summary:hover{border-color:#2baae2;box-shadow:0 16px 38px rgba(10,20,40,.1)}.mh-fx>summary h2{margin:4px 0 6px}.mh-fxs{display:block;color:var(--g);font-size:.95rem}.mh-fxb{flex:none;display:inline-flex;align-items:center;gap:10px;padding:.85rem 1.4rem;border-radius:999px;background:var(--k,#0a0a0b);color:#fff;font-weight:700;font-size:.9rem}.mh-fxb:after{content:'';width:8px;height:8px;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:translateY(-2px) rotate(45deg);transition:transform .25s}.mh-fx[open] .mh-fxb:after{transform:translateY(2px) rotate(225deg)}.mh-fx[open]>summary{margin-bottom:28px}.mh-fx[open] .mh-fxb{background:#fff;color:var(--k,#0a0a0b);box-shadow:inset 0 0 0 1px var(--line)}.mh-fx .mh-fd{margin-top:22px}
.mh-ch{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:26px;list-style:none;padding:0}.mh-ch li{list-style:none;display:flex;align-items:center;gap:12px;padding:12px 14px;border-radius:14px;background:#fff;border:1px solid var(--line);color:var(--k,#0a0a0b);font-size:.84rem;font-weight:600;line-height:1.3;box-shadow:0 6px 18px rgba(10,20,40,.05);transition:transform .25s,box-shadow .25s,border-color .25s}.mh-ch li:hover{transform:translateY(-2px);border-color:#2baae2;box-shadow:0 12px 26px rgba(10,20,40,.1)}.mh-ch .ic{flex:none;width:40px;height:40px;border-radius:11px;display:grid;place-items:center;background:linear-gradient(135deg,#0d1b2e,#0a0a0b)}.mh-ch svg{width:23px;height:23px;fill:none;stroke:#fff;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}.mh-ch svg .a{stroke:#2baae2}@media(max-width:560px){.mh-ch{grid-template-columns:1fr}}
.mh-ch h3{font:inherit;margin:0}
.mh-sp{display:grid;grid-template-columns:repeat(4,1fr);margin-top:28px;background:#fff;border:1px solid var(--line);border-radius:18px;overflow:hidden}
.mh-sp div{padding:18px 22px;border-left:1px solid var(--line);white-space:nowrap;min-width:0}.mh-sp div:first-child{border-left:0}
.mh-sp span{display:block;font-size:.7rem;letter-spacing:.14em;text-transform:uppercase;color:var(--mut);font-weight:700;margin-bottom:8px}.mh-sp b{display:block;font-size:.98rem;line-height:1.4;font-weight:600;overflow:hidden;text-overflow:ellipsis}
.mh-fd{margin-top:22px;border:1px solid var(--line);border-radius:18px;background:#fff}.mh-fd>summary{cursor:pointer;padding:18px 22px;font-weight:700;list-style:none;display:flex;justify-content:space-between;align-items:center}.mh-fd>summary::-webkit-details-marker{display:none}
.mh-fd>summary:after{content:"+";font-size:1.4rem;color:var(--steel)}.mh-fd[open]>summary:after{content:"–"}
.mh-fd .in{padding:0 22px 22px;display:grid;grid-template-columns:1.4fr 1fr;gap:40px}
.fx-tab{width:100%%;border-collapse:collapse;font-size:.88rem}.fx-tab th,.fx-tab td{text-align:left;vertical-align:top;padding:9px 0;border-bottom:1px solid var(--line)}.fx-tab th{width:34%%;font-weight:700;padding-right:16px}.fx-tab td{color:#4b5563}
.fx-mat{list-style:none;padding:0;margin:0;font-size:.86rem;color:#4b5563}.fx-mat li{list-style:none;padding:8px 0;border-bottom:1px solid var(--line)}.fx-mat b{color:var(--k);margin-right:6px}
.mh-cert{display:flex;align-items:center;gap:26px;margin-top:28px;flex-wrap:wrap}.mh-cert img{height:52px;width:auto;mix-blend-mode:multiply}.mh-cert span{font-size:.82rem;color:var(--mut);max-width:260px}
.mh-pj{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:16px;margin-top:40px}.mh-pj figure{position:relative;margin:0;border-radius:20px;overflow:hidden;aspect-ratio:4/5}.mh-pj figure:first-child{aspect-ratio:auto}
.mh-pj picture{height:100%%}.mh-pj img{width:100%%;height:100%%;object-fit:cover;transition:transform .7s}.mh-pj figure:hover img{transform:scale(1.05)}
.mh-pj figcaption{position:absolute;inset:auto 0 0 0;padding:40px 20px 18px;background:linear-gradient(0deg,rgba(0,0,0,.8),transparent);font-size:.8rem;color:#d0d5dc}.mh-pj figcaption b{display:block;color:#fff;font-size:1.05rem}
.mh-cta{display:flex;justify-content:space-between;align-items:center;gap:24px;flex-wrap:wrap;padding:44px 48px;border-radius:24px;background:radial-gradient(120%% 140%% at 100%% 0%%,#1d3a66 0%%,var(--k) 60%%);color:#fff}
.mh-cta h2{color:#fff;font-size:clamp(1.6rem,3vw,2.3rem);margin:0}.mh-cta p{color:#b6bcc6;margin-top:6px}.mh-cta .ctas{margin:0}
.mh-cmp{margin-top:22px}.mh-cmp>summary{cursor:pointer;font-weight:700;color:var(--steel);list-style:none}.mh-cmp>summary::-webkit-details-marker{display:none}
@media(max-width:1000px){.mh-g{grid-template-columns:1fr;gap:20px}.mh-sp{grid-template-columns:1fr 1fr}.mh-sp div:nth-child(3){border-left:0}.mh-sp div:nth-child(n+3){border-top:1px solid var(--line)}.mh-fd .in{grid-template-columns:1fr}.mh-pj{grid-template-columns:1fr 1fr}.mh-pj figure:first-child{grid-column:1/-1;aspect-ratio:16/10}}
@media(max-width:640px){.mh-kv{grid-template-columns:1fr 1fr}.mh-mod{padding:56px 0}.mh-sp{grid-template-columns:1fr}.mh-sp div{border-left:0}.mh-sp div+div{border-top:1px solid var(--line)}.mh-pj figure:last-child{display:none}.mh-cta{padding:30px 24px}.mh-hero h1{font-size:2.5rem}}
/* en el mundo */
.mun{display:grid;grid-template-columns:1fr 1.25fr 1.25fr 1fr;grid-auto-rows:250px;gap:14px;margin-top:40px}.mun figure{position:relative;margin:0;border-radius:18px;overflow:hidden;background:var(--sf)}.mun picture{height:100%%}.mun img{width:100%%;height:100%%;object-fit:cover;transition:transform .6s}.mun figure:hover img{transform:scale(1.04)}.mun figcaption{position:absolute;inset:auto 0 0 0;padding:26px 16px 12px;color:#fff;background:linear-gradient(0deg,rgba(0,0,0,.8),transparent);font-size:.78rem;line-height:1.35}.mun figcaption b{display:block;font-size:.98rem}.mun figcaption i{font-style:normal;color:#9fd4ff;font-weight:700;letter-spacing:.06em;text-transform:uppercase;font-size:.68rem}.mun .m1,.mun .m3{grid-row:span 2}.mun .m2,.mun .m4{grid-column:span 2}.mun .m5,.mun .m6{grid-column:span 2}.pai{display:flex;flex-wrap:wrap;gap:8px;margin-top:22px;list-style:none;padding:0}.pai li{list-style:none}.pai button{border:1px solid var(--line);border-radius:999px;padding:.4rem .9rem;font:inherit;font-size:.84rem;font-weight:600;background:#fff;color:var(--ink);cursor:pointer;transition:background .2s,color .2s,border-color .2s}.pai button:hover,.pai button.on{background:var(--k);border-color:var(--k);color:#fff}.mpw{display:grid;grid-template-columns:1.7fr 1fr;gap:32px;margin-top:36px;align-items:center}.mpa{position:relative;background:var(--k);border-radius:24px;overflow:hidden;aspect-ratio:1000/640}.mpe{position:absolute;inset:0;-webkit-mask-image:radial-gradient(ellipse 78%% 85%% at 42%% 48%%,#000 58%%,transparent 100%%);mask-image:radial-gradient(ellipse 78%% 85%% at 42%% 48%%,#000 58%%,transparent 100%%)}.mpa svg{display:block;width:100%%;height:auto}.mb{fill:#23262c;stroke:var(--k);stroke-width:.7}.mh path{fill:#2d5c9a;stroke:var(--k);stroke-width:.7;cursor:pointer;transition:fill .25s}.mh path:hover,.mh path.on{fill:var(--cyan)}.mk{cursor:pointer}.mk2{fill:#fff;transition:fill .25s}.mk.on .mk2{fill:#fff;stroke:var(--cyan);stroke-width:3}.mk1{fill:var(--cyan);transform-box:fill-box;transform-origin:center;animation:mkp 2.6s ease-out infinite}@keyframes mkp{0%%{transform:scale(.35);opacity:.7}100%%{transform:scale(1.7);opacity:0}}@media(prefers-reduced-motion:reduce){.mk1{animation:none;opacity:.3}}.mpi{position:absolute;right:14px;top:14px;display:flex;gap:10px}.mpx{position:relative;width:120px;background:var(--k2);border:1px solid #2a2d33;border-radius:14px;overflow:hidden;cursor:pointer;transition:border-color .25s}.mpx.on{border-color:var(--cyan)}.mpx span{position:absolute;left:10px;top:8px;font-size:.66rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#cfd6df}.mpn{display:flex;align-items:center;gap:14px;margin:0 0 10px}.mpn b{font-size:clamp(3rem,6vw,4.4rem);line-height:1;font-weight:800;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}.mpn span{font-weight:600;color:var(--mut);line-height:1.35}.mpw .pai{margin-top:8px}.pai.fl{gap:8px}.pai.fl button{width:36px;height:36px;padding:0;border-radius:50%%;border:2px solid transparent;background:none;filter:saturate(.75);opacity:.85;transition:transform .2s,filter .2s,opacity .2s,border-color .2s}.pai.fl svg{display:block;width:100%%;height:100%%;border-radius:50%%;box-shadow:0 0 0 1px rgba(0,0,0,.08)}.pai.fl button:hover,.pai.fl button.on{background:none;border-color:var(--k);filter:none;opacity:1;transform:scale(1.1)}.mpd{margin-top:18px;padding:16px 18px;border-radius:14px;background:var(--bg);min-height:80px}.mpd b{display:block;font-size:1.05rem;margin-bottom:2px}.mpd span{color:var(--mut);font-size:.9rem}@media(max-width:900px){.mpw{grid-template-columns:1fr;gap:20px}.mpa{aspect-ratio:auto}.mpe{position:relative}.mpi{position:static;justify-content:flex-end;padding:0 12px 12px}.mpx{flex:1;width:auto;max-width:130px}.mpi{gap:6px}.mpx span{left:6px;top:5px;right:4px;font-size:.5rem;letter-spacing:.02em;line-height:1.2}}@media(max-width:900px){.mun{grid-template-columns:1fr 1fr;grid-auto-rows:210px}.mun .m1,.mun .m3{grid-row:span 2}.mun .m2,.mun .m4,.mun .m5,.mun .m6{grid-column:span 2}}@media(max-width:560px){.mun{grid-template-columns:1fr;grid-auto-rows:200px}.mun .m2,.mun .m4,.mun .m5,.mun .m6{grid-column:auto}}
@media(max-width:900px){.pj{grid-template-columns:1fr 1fr;grid-auto-rows:220px}.pj a:first-child,.pj a:nth-child(7),.pj a:nth-child(12),.pj a:nth-child(13){grid-column:span 2;grid-row:span 1}.pj a:nth-child(10),.pj a:nth-child(11){grid-column:span 1}}
@media(max-width:560px){.pj{grid-template-columns:1fr}.pj a:first-child,.pj a:nth-child(4),.pj a:nth-child(7),.pj a:nth-child(12),.pj a:nth-child(13){grid-column:span 1}}
.mq{position:relative;margin-top:30px;padding-bottom:34px;margin-inline:calc(50%% - 50vw)}.mq .mqp{right:24px}main:has(.mq){overflow-x:clip}.mqv{display:grid;gap:30px;padding:8px 0;overflow:hidden;-webkit-mask:linear-gradient(90deg,transparent,#000 7%%,#000 93%%,transparent);mask:linear-gradient(90deg,transparent,#000 7%%,#000 93%%,transparent)}.mq .tr{display:flex;width:max-content;animation:mq 60s linear infinite}.mq .tr.r{animation-direction:reverse;animation-duration:70s}.mq .it{display:flex;align-items:center;gap:64px;padding-right:64px}.mq:hover .tr,.mq.p .tr{animation-play-state:paused}@keyframes mq{to{transform:translateX(-50%%)}}.mq .wm{white-space:nowrap;color:#8b919a;font-size:1.45rem;line-height:1;transition:color .3s}.mq .wm:hover{color:var(--k)}.mq .w0{font-weight:800;letter-spacing:-.03em}.mq .w1{font-weight:300;font-style:italic}.mq .w2{font-weight:700;text-transform:uppercase;letter-spacing:.18em;font-size:1.05rem}.mq .w3{font-weight:600;letter-spacing:-.01em}.mq .ml .b{background:none;border:0;padding:0}.mq img.cl{height:34px;width:auto;opacity:.62;transition:opacity .3s}.mq img.cl:hover{opacity:1}.mq .ml img{height:30px;width:auto;filter:grayscale(1);opacity:.55;transition:filter .3s,opacity .3s}.mq .ml img:hover{filter:none;opacity:1}.mqp{position:absolute;right:6px;bottom:0;z-index:2;width:30px;height:30px;border-radius:50%%;border:0;background:var(--k);color:#fff;display:grid;place-items:center;cursor:pointer;opacity:.7;transition:opacity .2s}.mqp:hover{opacity:1}.mqp svg{width:14px;height:14px;fill:currentColor}@media(max-width:560px){.mq .wm{font-size:1.15rem}.mq .w2{font-size:.9rem}.mq .it{gap:40px;padding-right:40px}}.tbn{position:relative;overflow:hidden;background:#04060a;color:#fff;text-align:center;padding:64px 0}.tbn:before,.tbn:after{content:'';position:absolute;inset:-10%% -5%%;pointer-events:none}.tbn:before{background:radial-gradient(75%% 52%% at 50%% 0,#8ee8ff 0%%,#19b8f0 14%%,#009BDB 30%%,#3f6fbf 52%%,transparent 80%%),radial-gradient(75%% 52%% at 50%% 100%%,#8ee8ff 0%%,#19b8f0 14%%,#009BDB 30%%,#3f6fbf 52%%,transparent 80%%);-webkit-mask:radial-gradient(circle,#000 .9px,transparent 1.3px) 0 0/4px 4px;mask:radial-gradient(circle,#000 .9px,transparent 1.3px) 0 0/4px 4px;animation:tbn 7s ease-in-out infinite alternate}.tbn:after{background:radial-gradient(30%% 20%% at 50%% 0,rgba(150,165,255,.9),transparent 70%%),radial-gradient(30%% 20%% at 50%% 100%%,rgba(150,165,255,.9),transparent 70%%),radial-gradient(70%% 40%% at 50%% 0,rgba(0,155,219,.35),transparent 75%%),radial-gradient(70%% 40%% at 50%% 100%%,rgba(0,155,219,.35),transparent 75%%);filter:blur(28px);opacity:.55;animation:tbn 7s ease-in-out infinite alternate-reverse}@keyframes tbn{from{transform:scaleX(1) scaleY(.94);opacity:.85}to{transform:scaleX(1.08) scaleY(1.03);opacity:1}}.tbn .w{position:relative;z-index:1;max-width:860px}.tbn .tbs{font-size:.85rem;color:#b9c3d1;letter-spacing:.02em}.tbn h2{color:#fff;font-weight:400;font-size:clamp(1.5rem,2.8vw,2.2rem);margin:8px 0}.tbn h2 em{color:#9fe3ff}.tbn .tbl{color:#c9d1dc;max-width:560px;margin:0 auto 20px}@media(max-width:560px){.tbn{padding:52px 0}}@media(prefers-reduced-motion:reduce){.tbn:before,.tbn:after{animation:none}.mq .tr{animation:mq 90s linear infinite!important}.pmq .tr{animation:mq 70s linear infinite!important}}
.clubs{display:flex;flex-wrap:wrap;gap:10px;margin-top:34px}.clubs span{border:1px solid var(--line);border-radius:999px;padding:.5rem 1rem;font-size:.86rem;font-weight:600;color:var(--g)}
/* premio */
.aw{display:grid;grid-template-columns:1fr 1fr;gap:56px;align-items:center}
.awc{background:var(--k);border-radius:22px;padding:48px;text-align:center;color:#fff}
.awc img{margin:0 auto}.awc small{display:block;letter-spacing:.14em;text-transform:uppercase;font-size:.74rem;color:#b6bcc6;margin:22px 0 4px}.awc strong{display:block;font-size:1.05rem;letter-spacing:.04em;margin-bottom:22px}
@media(max-width:900px){.aw{grid-template-columns:1fr}}
/* faq */
details{border-bottom:1px solid var(--line);padding:22px 0}
summary{font-weight:700;font-size:1.06rem;cursor:pointer;list-style:none;display:flex;justify-content:space-between;gap:24px}summary::-webkit-details-marker{display:none}
summary:after{content:"+";font-size:1.5rem;line-height:1;color:var(--steel);font-weight:400}details[open]>summary:after{content:"–"}
details p{margin-top:12px;color:var(--mut);max-width:820px}
/* cta */
.cta{position:relative;overflow:hidden;background:var(--k);color:#fff;padding:clamp(84px,10vw,140px) 0}.cta .w{position:relative;display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap}
.ctab{position:absolute;inset:0}.ctab picture{display:block;height:100%%}.ctab img{width:100%%;height:100%%;object-fit:cover;object-position:50%% 45%%}.ctab::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(10,10,11,.9) 0%%,rgba(10,10,11,.6) 45%%,rgba(10,10,11,.15) 100%%),linear-gradient(0deg,rgba(10,10,11,.55),transparent 60%%)}
.ctab-r::after{background:linear-gradient(90deg,rgba(10,10,11,.9) 0%%,rgba(10,10,11,.62) 42%%,rgba(10,10,11,.72) 70%%,rgba(10,10,11,.94) 100%%),linear-gradient(0deg,rgba(10,10,11,.55),transparent 60%%)}
@media(max-width:700px){.ctab::after{background:linear-gradient(0deg,rgba(10,10,11,.92) 15%%,rgba(10,10,11,.55) 100%%)}}
.cta .eb{color:var(--cyan)}.cta h2 em{color:var(--cyan)}.cta h2{margin:0;max-width:720px}
/* páginas interiores */
.cfgp #configurador{padding-top:120px}.cfgp #configurador .crumb{margin-bottom:14px}.cfgp #configurador h1{font-size:clamp(1.9rem,4.4vw,3.4rem)}.cfgp #configurador .crumb+.eb{display:none}@media(max-width:768px){.cfgp #configurador{padding-top:92px}.cfgp #configurador .lead{display:none}.cfgp #configurador .nocfg{margin-top:8px}}.ph-hero{padding:150px 0 70px;background:var(--k);color:#fff}
fieldset{min-width:0}@media(max-width:380px){.gh,.gh b{white-space:normal!important;overflow-wrap:anywhere}.fab{grid-template-columns:repeat(2,minmax(0,1fr))!important}.advg{grid-template-columns:minmax(0,1fr)!important}.advg .ag,.oti{min-width:0}.oti{grid-auto-columns:minmax(0,1fr)}.advg .f .oti .o label{flex-direction:column!important;padding:8px 4px!important}}.crumb{font-size:.8rem;color:#9aa1ab;margin-bottom:18px}.crumb a:hover{color:#fff}.crumb a{text-decoration:underline;text-decoration-color:rgba(213,218,226,.45);text-underline-offset:3px}#ficha .fmeta{color:#8f97a3}.fql .fqm>summary,.mh-fq .fqm>summary{color:#3d63a2}.legal table{display:block;overflow-x:auto;max-width:100%%}.crumb span{margin:0 8px}
.ph-hero h1{font-size:clamp(2.3rem,5vw,4.2rem);margin-bottom:1rem}
.spec{width:100%%;border-collapse:collapse;font-size:.95rem}.spec th,.spec td{text-align:left;padding:14px 0;border-bottom:1px solid var(--line);vertical-align:top}.spec th{width:38%%;color:var(--mut);font-weight:600}
.prose{max-width:820px}.prose h2{font-size:clamp(1.6rem,2.6vw,2.2rem);margin-top:2.6rem}.prose h3{font-size:1.2rem;margin:1.8rem 0 .5rem}.prose p,.prose li{color:#3a3d44;margin-bottom:1rem}.prose ul{padding-left:1.2rem}
.scroll{overflow-x:auto}.cmp2{width:100%%;min-width:640px;border-collapse:collapse;font-size:.93rem;margin-top:32px}.cmp2 th,.cmp2 td{text-align:left;padding:14px 12px;border-bottom:1px solid var(--line);vertical-align:top}.cmp2 thead th{font-size:1rem}.cmp2 thead a{color:var(--ink)}.cmp2 tbody th{color:var(--mut);font-weight:600;width:18%%}.cmp2 .cur{background:#eef3fb}.tldr{background:var(--bg);border-left:4px solid var(--cyan);border-radius:12px;padding:20px 22px;margin:22px 0 22px;font-size:1rem;color:var(--g)}.tldr b{color:var(--ink)}.upd{font-size:.8rem;color:var(--mut);margin-top:14px}.note{background:var(--bg);border-left:4px solid var(--steel);padding:16px 20px;border-radius:8px;font-size:.92rem;color:var(--g);margin:24px 0}
/* footer */
.ft{background:var(--k);color:#b6bcc6;font-size:.9rem;padding:80px 0 28px}
.fg{display:grid;grid-template-columns:1.4fr 1fr 1fr 1fr;gap:40px}@media(max-width:900px){.fg{grid-template-columns:1fr 1fr}}@media(max-width:520px){.fg{grid-template-columns:1fr}}
.ft .fh{color:#fff;font-size:.82rem;letter-spacing:.14em;text-transform:uppercase;margin:0 0 16px;font-weight:700}
.ft li{list-style:none;margin:8px 0}.ft a:hover{color:#fff}.ft .lo img{height:40px;width:auto;margin-bottom:18px}
.soc{display:flex;gap:10px;margin-top:18px}.soc a{width:40px;height:40px;border-radius:50%%;border:1px solid #33363c;display:grid;place-items:center}.soc a:hover{border-color:#fff}.soc svg{width:18px;height:18px;fill:currentColor}
.tb{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin-top:56px}@media(max-width:1100px){.tb{grid-template-columns:1fr 1fr}}@media(max-width:640px){.tb{grid-template-columns:1fr}}
.tc{border:1px solid #26282d;border-radius:18px;padding:24px;background:var(--k2)}
.tc .fh{margin-bottom:14px}.tc p{font-size:.8rem;line-height:1.5}
.isos{display:flex;gap:12px;align-items:center;margin:4px 0 14px;flex-wrap:wrap}
.isos .gl{background:#fff;border-radius:12px;padding:10px 12px;display:flex;gap:10px;align-items:center;max-width:100%%;box-sizing:border-box}
.isos .gl img.gp{height:22px;width:auto;min-width:0;flex:0 1 auto;max-width:34%%}.isos .gl img.mk{height:54px;width:auto;min-width:0}
.tc .awl{background:#000;border-radius:12px;padding:14px;margin-bottom:12px}.tc .mis{margin-top:12px;display:flex;align-items:center;gap:12px;background:#fff;border-radius:12px;padding:10px 14px;margin-bottom:12px;color:#0a0a0b;font-size:.78rem;font-weight:600;line-height:1.3}.tc .mis img{height:40px;width:auto}
.tc .cl{background:#fff;border-radius:12px;padding:10px 14px;display:inline-block;margin-bottom:12px}.tc .cl img{height:60px;width:auto}
.pt{background:#fff;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}.pt .w{display:flex;flex-wrap:wrap;gap:16px 48px;align-items:center;justify-content:center;padding-top:30px;padding-bottom:30px}
.pmq .mqv{padding:26px 0}.pmq .tr{display:flex;width:max-content;animation:mq 45s linear infinite}.pmq:hover .tr{animation-play-state:paused}.pmq .it{display:flex;align-items:center;gap:20px 44px;padding-right:44px}.pmq .l{white-space:nowrap}.pt.pmq .b{border:0;background:none;padding:0}.pmq .lg{padding:0}.pmq .lg img{filter:grayscale(1);opacity:.6;transition:filter .3s,opacity .3s}.pmq .lg img:hover{filter:none;opacity:1}

.pt .g{display:flex;flex-wrap:wrap;align-items:center;gap:8px 10px}.pt .l{font-size:.74rem;letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:var(--mut);margin-right:4px}
.pt .b{background:#fff;border:1px solid var(--line);border-radius:999px;padding:.42rem .95rem;font-weight:800;font-size:.9rem;color:var(--k)}
.pt .lg{padding:.35rem .9rem;display:inline-flex;align-items:center}.pt .lg img{height:30px;width:auto}
.plg{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;margin-bottom:12px}.plg .b{background:none;border:0;padding:0;color:#fff;font-size:.85rem;font-weight:800}.plg .lg{padding:0}.plg img{height:22px;width:auto;filter:brightness(0) invert(1)}
.tc .pl{font-size:.8rem;margin-bottom:6px}.tc .pl b{color:#fff}
.une{list-style:none;display:grid;gap:6px;font-size:.8rem}.une b{color:#fff;font-weight:700}
.lgl{border-top:1px solid #26282d;margin-top:44px;padding-top:22px;font-size:.8rem;display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px}@media(max-width:768px){.lgl{font-size:.7rem;gap:6px 12px;padding-bottom:18px}.lgl>span:first-child{white-space:nowrap}}@media(max-width:359px){.lgl{font-size:.62rem}}
.iab{position:fixed;right:86px;bottom:22px;z-index:60;height:48px;display:flex;align-items:center;gap:8px;padding:0 18px 0 14px;border-radius:999px;border:1px solid rgba(255,255,255,.14);background:linear-gradient(135deg,#0d1b2e,#0a0a0b 60%%);color:#fff;font:700 .9rem/1 inherit;cursor:pointer;box-shadow:0 10px 30px rgba(0,0,0,.28),inset 0 0 0 1px rgba(43,170,226,.25);transition:transform .2s,box-shadow .2s}.iab:hover{transform:translateY(-2px);box-shadow:0 14px 36px rgba(0,0,0,.32),inset 0 0 0 1px rgba(43,170,226,.6)}.iab svg{width:20px;height:20px;fill:#2baae2;animation:iag 3s ease-in-out infinite}@keyframes iag{50%%{filter:drop-shadow(0 0 6px rgba(43,170,226,.9));transform:rotate(8deg)}}
.iap{position:fixed;right:18px;bottom:84px;z-index:70;width:min(400px,calc(100vw - 36px));height:min(600px,calc(100vh - 120px));display:flex;flex-direction:column;background:#fff;border-radius:20px;overflow:hidden;box-shadow:0 30px 80px rgba(10,10,11,.35);animation:iai .28s cubic-bezier(.2,.7,.2,1)}.iap[hidden]{display:none}@keyframes iai{from{opacity:0;transform:translateY(14px) scale(.98)}}
.iah{display:flex;align-items:center;gap:12px;padding:16px 16px 16px 18px;background:linear-gradient(135deg,#0d1b2e,#0a0a0b);color:#fff}.iah b{display:block;font-size:1rem}.iah span{display:block;font-size:.75rem;line-height:1.35;opacity:.7}.iao{flex:none;width:38px;height:38px;border-radius:50%%;display:grid;place-items:center;background:rgba(43,170,226,.15);box-shadow:inset 0 0 0 1px rgba(43,170,226,.5)}.iao svg{width:20px;height:20px;fill:#2baae2}.iah .iax{margin-left:auto;background:none;border:0;color:#fff;font-size:1.7rem;line-height:1;cursor:pointer;opacity:.75;padding:4px 6px}.iah .iax:hover{opacity:1}
.ial{flex:1;overflow-y:auto;padding:18px 16px;display:flex;flex-direction:column;gap:10px;background:#f5f6f8;overscroll-behavior:contain}.iam{max-width:88%%;padding:10px 14px;border-radius:16px;font-size:.92rem;line-height:1.5;white-space:pre-wrap;overflow-wrap:anywhere}.iam.a{align-self:flex-start;background:#fff;color:#0a0a0b;border-bottom-left-radius:6px;box-shadow:0 1px 2px rgba(10,10,11,.06)}.iam.u{align-self:flex-end;background:#0a0a0b;color:#fff;border-bottom-right-radius:6px}.iam a{color:#1677b8;font-weight:700;text-decoration:underline}.iam.w:after{content:'';display:inline-block;width:6px;height:14px;margin-left:3px;background:#2baae2;vertical-align:-2px;animation:iak .8s steps(2) infinite}@keyframes iak{50%%{opacity:0}}
.ias{display:flex;flex-direction:column;align-items:flex-start;gap:6px}.ias button{border:1px solid #d7dbe2;background:#fff;border-radius:999px;padding:.5rem .9rem;font:600 .82rem/1.3 inherit;color:#0a0a0b;cursor:pointer;text-align:left}.ias button:hover{border-color:#2baae2;color:#1677b8}
.iaf{display:flex;gap:8px;padding:12px;border-top:1px solid #e6e8ec;background:#fff}.iaf textarea{flex:1;resize:none;border:1px solid #d7dbe2;border-radius:14px;padding:.65rem .85rem;font:inherit;font-size:.92rem;max-height:120px}.iaf textarea:focus{outline:2px solid #2baae2;border-color:transparent}.iaf button{flex:none;width:44px;border:0;border-radius:14px;background:#0a0a0b;cursor:pointer}.iaf button svg{width:20px;height:20px;fill:none;stroke:#fff;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}.iaf button:disabled{opacity:.4}
.iar{margin:4px 0 0;font-size:.75rem;color:#6b7280}.iad{margin:0;padding:0 14px 10px;background:#fff;font-size:.7rem;color:#5b6270}.iaw{display:flex;align-items:center;justify-content:center;gap:8px;margin:0;padding:9px 14px;background:#fff;color:#0a0a0b;font-size:.82rem;font-weight:600;text-decoration:none;border-top:1px solid #eef0f3}.iaw svg{width:18px;height:18px;fill:#25d366}.iaw:hover span{text-decoration:underline}.iad a{color:inherit;text-decoration:underline}
@media(max-width:768px){.iab{right:82px;bottom:22px;height:46px;padding:0 15px 0 12px}.iap{inset:0;width:auto;height:auto;border-radius:0;bottom:0;right:0}}
@media(max-width:768px){.iab,.wa{transition:opacity .3s,transform .3s}body.nofab .iab,body.nofab .wa,body.finpie .iab,body.finpie .wa{opacity:0;transform:translateY(20px);pointer-events:none}}@media(max-width:380px){.iab span{display:none}.iab{padding:0 13px}}
.wa{position:fixed;right:18px;bottom:18px;z-index:60;background:#25d366;color:#fff;border-radius:999px;width:56px;height:56px;display:grid;place-items:center;box-shadow:0 10px 30px rgba(0,0,0,.25)}.wa svg{width:28px;height:28px;fill:#fff}
.rv{opacity:1}.js .rv{opacity:0;transform:translateY(22px);transition:opacity .7s,transform .7s}.js .rv.in{opacity:1;transform:none}
.hd .w{position:relative}.dd{position:static}
.ddb{background:none;border:0;color:inherit;font:inherit;cursor:pointer;display:flex;align-items:center;gap:6px;opacity:.82;padding:0;white-space:nowrap}.ddb svg{width:11px;height:11px;transition:transform .2s}
.ddb:hover,.dd.on .ddb,.dd.op .ddb{opacity:1;color:#9fd8f3}.dd.op .ddb svg{transform:rotate(180deg)}
.mega{display:none;position:absolute;top:76px;left:50%%;transform:translateX(-50%%);width:min(940px,calc(100%% - 48px));background:#111214;border:1px solid #26282d;border-radius:16px;box-shadow:0 24px 60px rgba(0,0,0,.5);padding:22px}
.mega:before{content:"";position:absolute;left:0;right:0;top:-24px;height:24px}.dd.op .mega{display:block}
.mg{display:grid;grid-template-columns:1fr 1fr 1.05fr;gap:18px}.mh{display:block;font-size:.68rem;letter-spacing:.14em;text-transform:uppercase;color:#7d838d;font-weight:700;margin:4px 12px 8px}
.mega a{display:block;padding:10px 12px;border-radius:10px;opacity:1}.mega a:hover,.mega a[aria-current]{background:#1b1d21;color:#fff}
.mega a b{display:block;font-size:.95rem;color:#fff}.mega a span{display:block;font-size:.8rem;font-weight:500;color:#9aa1ab;white-space:normal;margin-top:2px}
.mega .mcta{background:var(--grad);display:flex;flex-direction:column;justify-content:flex-end;gap:6px;padding:20px;min-height:100%%}.mega .mcta .mh{color:rgba(255,255,255,.8);margin:0 0 auto}.mega .mcta b{font-size:1.25rem}
.mega .mcta span{color:rgba(255,255,255,.88)}.mega .mcta i{font-style:normal;font-weight:700;margin-top:8px}.mega .mcta:hover{background:var(--grad);filter:brightness(1.08)}
@media(hover:hover) and (min-width:1061px){.mega{display:block;visibility:hidden;opacity:0;transition:opacity .15s,visibility 0s .35s}.dd:hover .mega,.dd.op .mega{visibility:visible;opacity:1;transition:opacity .15s,visibility 0s 0s}.dd:hover .ddb svg{transform:rotate(180deg)}}
@media(max-width:1060px){.hd.open .nav{max-height:calc(100vh - 76px);overflow:auto}.hd.open .ddb{width:100%%;justify-content:space-between;padding:14px 0;border-bottom:1px solid #222;font-size:1.05rem;opacity:1}
 .mega{position:static;transform:none;width:auto;background:none;border:0;box-shadow:none;padding:4px 0 10px}.mg{grid-template-columns:1fr;gap:4px}.mega .mcta,.mega a span{display:none}
 .hd.open .mega a{padding:9px 12px;border:0;font-size:.98rem}.hd.open .mega .mcta{display:flex;flex-direction:column;gap:4px;margin:14px 0 6px;padding:18px 20px!important;border-radius:16px;min-height:0;border:0}.hd.open .mega .mcta b{font-size:1.15rem}.hd.open .nav .ncta{display:grid;gap:10px;margin-top:22px}.hd.open .nav .ncta a{border:0;opacity:1;color:#fff;padding:15px 20px;font-size:1rem;text-align:center;justify-content:center}.hd.open .nav .ncta a.b1{background:var(--grad)}.hd.open .nav .ncta a.b2{background:transparent;border:1px solid rgba(255,255,255,.3)}.mega a b{font-weight:600}.mh{margin:10px 12px 4px}}
.dsw{position:relative;overflow:hidden;color:#fff;padding:clamp(52px,5.5vw,76px) 0;background:radial-gradient(90%% 120%% at 100%% 0%%,#1d4f9a 0%%,rgba(29,79,154,0) 60%%),radial-gradient(70%% 90%% at 0%% 100%%,#0a3a7a 0%%,rgba(10,58,122,0) 55%%),#0a0a0b}
.dsw:before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.09) 1px,transparent 1px);background-size:22px 22px;mask-image:linear-gradient(90deg,transparent,#000 60%%);-webkit-mask-image:linear-gradient(90deg,transparent,#000 60%%);pointer-events:none}
.dsg{position:relative;display:grid;grid-template-columns:.95fr 1.05fr;gap:64px;align-items:center}.dsw h2{color:#fff}.dsw .lead{color:#c3c9d2}.dsw .eb{color:#7fd3f7}
.dsl{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:16px}
.dsc{position:relative;padding:28px 26px;border-radius:20px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);backdrop-filter:blur(6px);transition:transform .35s,background .35s,border-color .35s}
.dsc:hover{transform:translateY(-4px);background:rgba(255,255,255,.1);border-color:rgba(127,211,247,.5)}
.dsc svg{width:40px;height:40px;color:#7fd3f7;display:block;margin-bottom:16px}.dsc h3{font-size:1.12rem;color:#fff;margin:0 0 6px}.dsc p{color:#aeb4bd;font-size:.92rem;margin:0}
.dsn{position:absolute;top:22px;right:24px;font-size:.8rem;font-weight:800;letter-spacing:.1em;color:rgba(255,255,255,.3)}
@media(max-width:960px){.dsg{grid-template-columns:1fr;gap:40px}.dsw{padding:60px 0}}@media(max-width:560px){.dsl{grid-template-columns:1fr}}
@media(max-width:1240px){.nav{gap:18px;font-size:.86rem}}
.lgm{border:0!important;padding:0!important}.lgm summary:after{content:none!important}.nav a{white-space:nowrap}
@media(max-width:600px){.btn{white-space:normal;text-align:center;max-width:100%%}h1,h2,h3{overflow-wrap:break-word;hyphens:manual;-webkit-hyphens:manual;text-wrap:balance}.g2>*,.g3>*{min-width:0}}
.hero>picture{animation:cin 1.8s cubic-bezier(.2,.7,.2,1) both}@keyframes cin{from{transform:scale(1.08)}to{transform:none}}@supports (animation-timeline:view()){@media(prefers-reduced-motion:no-preference){.hero>picture img{animation:cz linear both;animation-timeline:scroll(root);animation-range:0 100vh}@keyframes cz{to{transform:scale(1.16) translateY(5%%)}}.hero .w{animation:cw linear both;animation-timeline:scroll(root);animation-range:0 85vh}@keyframes cw{to{opacity:0;transform:translateY(-10vh)}}.mh-r{perspective:1400px}.mh-r picture{display:block;transform-origin:50%% 100%%;animation:c3 linear both;animation-timeline:view();animation-range:entry 0%% cover 42%%}@keyframes c3{from{transform:rotateX(30deg) scale(.84);opacity:.35}to{transform:none;opacity:1}}.pj a{animation:cp linear both;animation-timeline:view();animation-range:entry 0%% entry 95%%}@keyframes cp{from{transform:translateY(70px) scale(.94);clip-path:inset(14%% 6%% 0 6%% round 18px)}to{transform:none;clip-path:inset(0 round 18px)}}.pj a img{animation:cpi linear both;animation-timeline:view();animation-range:cover}@keyframes cpi{from{transform:scale(1.14) translateY(-5%%)}to{transform:scale(1.14) translateY(5%%)}}main section h2{animation:ch linear both;animation-timeline:view();animation-range:entry 0%% entry 100%%}@keyframes ch{from{clip-path:inset(0 0 100%% 0);transform:translateY(.45em)}to{clip-path:inset(-10%% -5%% -25%% -5%%);transform:none}}}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important;scroll-behavior:auto!important}.js .rv{opacity:1;transform:none}}
"""

ICONS = {
 'ig': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.2c3.2 0 3.6 0 4.8.1 3.3.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-3.3-.1-4.8-1.7-4.9-4.9C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8C2.4 3.9 3.9 2.4 7.2 2.3 8.4 2.2 8.8 2.2 12 2.2zm0 4.8a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 8.2a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zm5.2-9.6a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4z"/></svg>',
 'in': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21H9z"/></svg>',
 'yt': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.3 3.6z"/></svg>',
 'fb': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 22v-8h2.7l.4-3.2h-3.1v-2c0-.9.3-1.5 1.6-1.5h1.7V4.4c-.3 0-1.3-.1-2.5-.1-2.5 0-4.1 1.5-4.1 4.2v2.3H7.4V14h2.8v8z"/></svg>',
 'wa': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 3.5A11.8 11.8 0 0 0 1.9 17.7L.2 24l6.4-1.7A11.8 11.8 0 0 0 24 12a11.7 11.7 0 0 0-3.5-8.5zM12 21.6c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.8 1 1-3.7-.2-.4A9.7 9.7 0 1 1 12 21.6zm5.3-7.2c-.3-.1-1.7-.9-2-1s-.5-.1-.7.2-.8 1-.9 1.1-.3.2-.6.1a8 8 0 0 1-4-3.5c-.3-.5.3-.5.9-1.6.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6a1.1 1.1 0 0 0-.8.4 3.4 3.4 0 0 0-1 2.5 5.9 5.9 0 0 0 1.2 3.1c.2.2 2.1 3.2 5 4.4 1.9.8 2.6.9 3.5.7.6-.1 1.7-.7 2-1.4s.2-1.2.2-1.4-.3-.2-.6-.3z"/></svg>',
 'globe': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 0c2.6 2.7 4 6.2 4 10s-1.4 7.3-4 10m0-20C9.4 4.7 8 8.2 8 12s1.4 7.3 4 10M2.5 9h19M2.5 15h19" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>',
 'menu': '<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
}

_DK_CACHE = {}
DK_BASE = ("html.dk{--ink:#e7edf6;--mut:#9fb0c8;--g:#b9c5d6;--line:#223250;--bg:#0f1a2e;--sf:#132037;--sf2:#18294a;color-scheme:dark}"
           "html.dk body{background:#0a1222;color:var(--ink)}html.dk .soft,html.dk [class~=soft]{background:var(--bg)}"
           "html.dk h1,html.dk h2,html.dk h3,html.dk h4{color:inherit}html.dk h2 em,html.dk h1 em{color:#7fc8f0}"
           "html.dk img:not([src$='.svg']){filter:brightness(.94)}"
           "html.dk input,html.dk select,html.dk textarea{background:var(--sf2);color:var(--ink);border-color:var(--line)}"
           "html.dk .mh-mod{--ink:#17181b;--mut:#5f6570;--g:#444242;--line:#e5e8ec;--sf:#fff;--sf2:#fff;color:var(--ink);background:linear-gradient(180deg,#dfe4ec,#f4f6f9 70%)}html.dk .mh-mod img{filter:none}"
           "html.dk .mh-fx>summary{background:var(--sf);color:var(--ink)}html.dk .mh-fx[open] .mh-fxb{background:var(--sf2);color:#fff}html.dk .dsp-b[aria-pressed=true],html.dk .pjf button[aria-pressed=true],html.dk .pai button.on,html.dk .flg a.cur{background:var(--grad);border-color:transparent;color:#fff}"
           ".hd{transition:background .4s}body,main section,.soft{transition:background-color .45s ease,color .45s ease}")
_DK_SKIP = ('.hd', '.ft', '.b2', '.gmt', '.mqp', '.skip', '.cta', '.hbg', '.ph-hero', '.hero', '.tbn', '.ia', '.wa', 'footer', '.lng', '.mega', '.nav', '#hd', '.cif', '.pjd', 'dialog', '.vm', '.lb')
def dark_css(css):
    if css in _DK_CACHE: return _DK_CACHE[css]
    out = []
    def rules(block, wrap):
        for m in re.finditer(r'([^{}@]+)\{([^{}]*)\}', block):
            sel, body = m.group(1).strip(), m.group(2)
            if not sel or sel.startswith(('from', 'to', '0%', '100%')) or 'html.dk' in sel: continue
            sels = [x.strip() for x in sel.split(',') if x.strip() and not any(k in x for k in _DK_SKIP) and not x.strip()[0].isdigit()]
            if not sels: continue
            decl = []
            if re.search(r'background(?:-color)?:(var\(--soft[^)]*\)|#fff\b|#ffffff|#fafafa|#f[4-9a-f][4-9a-f][4-9a-f][4-9a-f][4-9a-f]\b|white)', body): decl.append('background-color:var(--sf)')
            elif re.search(r'background(?:-color)?:var\(--bg\)', body): decl.append('background-color:var(--bg)')
            if re.search(r'(?<![-\w])color:(var\(--k\)|#0a0a0b|#17181b|#111|#000|#1d1f23|#374151|#4b5563|#444242)', body) and not re.search(r'background(?:-color)?:(var\(--(k|grad|steel|cyan)\)|#0)', body): decl.append('color:var(--ink)')
            if re.search(r'border[^:;]*:[^;]*(#e[0-9a-f]{5}|#d[0-9a-f]{5}|#eee|#ddd)', body): decl.append('border-color:var(--line)')
            if decl:
                r = ','.join('html.dk ' + x for x in sels) + '{' + ';'.join(decl) + '}'
                out.append(wrap % r if wrap else r)
    i = 0; top = []
    while i < len(css):
        j = css.find('@media', i)
        if j < 0: top.append(css[i:]); break
        top.append(css[i:j]); k = css.index('{', j); depth = 1; q = k + 1
        while depth: 
            depth += {'{': 1, '}': -1}.get(css[q], 0); q += 1
        rules(css[k+1:q-1], css[j:k] + '{%s}'); i = q
    rules(''.join(top), None)
    res = DK_BASE + ''.join(out)
    _DK_CACHE[css] = res
    return res

# ------------------------------------------------------------------ PLANTILLA
def head(pg, title, desc, schema, og_img='hero-full-panoramic', robots='index,follow', extra=''):
    css = CSS % {'f1': pg.a('fonts/montserrat-latin-var.woff2'), 'f2': pg.a('fonts/montserrat-latin-ext-var.woff2'), 'f3': pg.a('fonts/montserrat-latin-italic-var.woff2'), 'f4': pg.a('fonts/montserrat-cyrillic-var.woff2')}
    hl = '' if pg.key.endswith('.html') or len(LANGS) == 1 else ''.join(f'<link rel="alternate" hreflang="{l}" href="{pg.abs(l)}">' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{pg.abs("es")}">'
    ogalt = ''.join(f'<meta property="og:locale:alternate" content="{LOCALE[l]}">' for l in LANGS if l != LANG)
    pre = f'<link rel="preload" href="{pg.a("fonts/montserrat-cyrillic-var.woff2")}" as="font" type="font/woff2" crossorigin>' if LANG == 'ru' else ''
    css = re.sub(r'\s*\n\s*', '', css)
    css += dark_css(css)
    return f'''<!DOCTYPE html>
<html lang="{LANG}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{pg.canonical}">{hl}
<meta property="og:type" content="website"><meta property="og:site_name" content="GIMPADEL"><meta property="og:locale" content="{LOCALE[LANG]}">{ogalt}
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{pg.canonical}"><meta property="og:image" content="{SITE}/assets/img/{og_img}-og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0a0a0b">{GM_HEAD}
<link rel="icon" href="{'../' * pg.depth}favicon.ico" sizes="32x32"><link rel="icon" href="{pg.a('brand/favicon.svg')}" type="image/svg+xml">
<link rel="apple-touch-icon" href="{'../' * pg.depth}apple-touch-icon.png"><link rel="manifest" href="{'../' * pg.depth}site.webmanifest">
{'' if PREVIEW else f'<link rel="preload" href="{pg.a("fonts/montserrat-latin-var.woff2")}" as="font" type="font/woff2" crossorigin><link rel="preload" href="{pg.a("fonts/montserrat-latin-italic-var.woff2")}" as="font" type="font/woff2" crossorigin>' + pre}
{extra}
<style>{css}</style>
<script>document.documentElement.classList.add('js')</script>
{''.join(ld(s) for s in schema)}
</head>
<body>
<a class="skip" href="#main">Saltar al contenido</a>
'''

# Menú principal: «Productos» abre un panel con toda la gama; el resto, enlaces directos
NAV = [('proyectos', 'Proyectos', 'proyectos-pistas-padel/'), ('empresa', 'Quiénes somos', 'quienes-somos/'), ('blog', 'Noticias', 'blog-pistas-de-padel/')]
SOLUCIONES_NAV = [('cubiertas', 'Cubiertas', 'Juega todo el año, con lluvia o sol', 'cubiertas-pistas-padel/'),
                  ('plataforma', 'Plataforma portátil', 'Tu pista sin obra civil', 'plataforma-portatil-pista-padel/'),
                  ('flotante', 'Plataforma flotante', 'Tu pista sobre el agua', 'plataforma-flotante-pista-padel/'),
                  ('accesorios', 'Accesorios personalizados', 'Protecciones con logo, bancos y papeleras', 'accesorios-pistas-padel/')]
PRODUCTOS = {'pistas', 'cubiertas', 'plataforma', 'flotante', 'accesorios'}

def mega(pg, active):
    cur = lambda c: ' aria-current="page"' if c else ''
    here = pg.path
    pistas = ''.join(f'<a href="{pg.u("pistas/" + m["slug"] + "/")}"{cur(here == "pistas/" + m["slug"] + "/")}><b>{m["nombre"]}</b><span>{esc(m["tag"])}</span></a>' for m in MODELOS.values())
    def _sol(k, t, d, h):
        if k == 'flotante': return ''
        if k == 'plataforma':
            return f'<a href="{pg.u("plataformas-pista-padel/")}"{cur(active in ("plataforma", "flotante"))}><b>Plataformas</b><span>Portátil sin obra o flotante sobre el agua</span></a>'
        return f'<a href="{pg.u(h)}"{cur(k == active)}><b>{t}</b><span>{d}</span></a>'
    sol = ''.join(_sol(*x) for x in SOLUCIONES_NAV)
    return (f'<li class="dd{" on" if active in PRODUCTOS else ""}"><button class="ddb" type="button" aria-expanded="false" aria-controls="mega">Productos'
            f'<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></button>'
            f'<div class="mega" id="mega"><div class="mg"><div><p class="mh">Pistas de pádel</p>{pistas}</div><div><p class="mh">Soluciones</p>{sol}</div>'
            f'<a class="mcta" href="{pg.u("#configurador")}"><span class="mh">Configurador 3D</span><b>Diseña tu pista en 3D</b><span>Elige modelo, color e iluminación y recibe tu presupuesto en 24 h.</span><i>Empezar →</i></a></div></div></li>')

def lang_menu(pg):
    if pg.key.endswith('.html') or len(LANGS) == 1: return ''
    li = ''.join(f'<li><a href="{pg.alt(l)}" hreflang="{l}" lang="{l}"{" aria-current=\"true\"" if l == LANG else ""}><b>{l.upper()}</b> {LNAME[l]}</a></li>' for l in LANGS)
    return f'<details class="lgm"><summary aria-label="Idioma / Language"><span>{LANG.upper()}</span><svg class="lgc" viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></summary><ul>{li}</ul></details>'

MODO_NOCHE = False   # interruptor día/noche desactivado por ahora (decisión del cliente); True lo vuelve a activar
GM_HEAD = '<script>try{if(localStorage.gm==="d")document.documentElement.classList.add("dk")}catch(e){}</script>' if MODO_NOCHE else ''
GM_TOG = ('<button class="gmt" type="button" aria-label="Modo oscuro" aria-pressed="false" title="Modo claro / oscuro"><i>'
           '<svg class="su" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
           '<svg class="mo" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg></i></button>')

def header(pg, active='', solid=False):
    items = mega(pg, active) + ''.join(f'<li><a href="{pg.u(href)}"{" aria-current=\"page\"" if k == active else ""}>{t}</a></li>' for k, t, href in NAV)
    items += f'<li class="ncta"><a class="btn b1" href="{pg.u("#configurador")}">Diseña tu pista en 3D →</a><a class="btn b2" href="{pg.u("#configurador")}">Pedir presupuesto</a></li>'
    return f'''<header class="hd{' always' if solid else ''}" id="hd">
<div class="w">
<a class="logo" href="{pg.u('')}" aria-label="GIMPADEL, inicio"><img src="{pg.a('brand/gimpadel-logo-horizontal-blanco.svg')}" alt="GIMPADEL" width="142" height="40"></a>
<nav aria-label="Principal"><ul class="nav" id="nav">{items}</ul></nav>
<div class="hr">{lang_menu(pg)}{GM_TOG}
<a class="btn b2 sm" href="{pg.u('#configurador')}">Pedir presupuesto</a>
<button class="mb" id="mb" aria-label="Abrir menú" aria-expanded="false" aria-controls="nav">{ICONS['menu']}</button></div>
</div></header>
'''

def footer(pg):
    une = ''.join(f'<li title="{esc(d)}"><b>{esc(n)}</b></li>' for n, d in NORMAS)
    pistas = ''.join(f'<li><a href="{pg.u("pistas/" + m["slug"] + "/")}">{m["nombre"]}</a></li>' for m in MODELOS.values())
    return f'''<footer class="ft">
<div class="w">
<div class="fg">
<div class="lo"><img src="{pg.a('brand/gimpadel-logo-horizontal-blanco.svg')}" alt="GIMPADEL" width="142" height="40" loading="lazy">
<p>Diseño, fabricación, instalación y mantenimiento de pistas de pádel en todo el mundo.</p>
<p style="margin-top:14px"><a href="mailto:{EMPRESA['email']}">{EMPRESA['email']}</a><br>
<a href="https://wa.me/{EMPRESA['tel_link']}">{EMPRESA['tel']}</a><br>
{EMPRESA['direccion']}, {EMPRESA['cp']} {EMPRESA['ciudad']} ({EMPRESA['pais']})</p>
<div class="soc"><a href="{EMPRESA['instagram']}" aria-label="Instagram" rel="noopener">{ICONS['ig']}</a><a href="{EMPRESA['linkedin']}" aria-label="LinkedIn" rel="noopener">{ICONS['in']}</a><a href="{EMPRESA['youtube']}" aria-label="YouTube" rel="noopener">{ICONS['yt']}</a><a href="{EMPRESA['facebook']}" aria-label="Facebook" rel="noopener">{ICONS['fb']}</a></div>
</div>
<div><p class="fh">Pistas de pádel</p><ul>{pistas}<li><a href="{pg.u('#configurador')}">Configurador 3D</a></li><li><a href="{pg.u('cubiertas-pistas-padel/')}">Cubiertas para pistas</a></li><li><a href="{pg.u('plataformas-pista-padel/')}">Plataformas</a></li><li><a href="{pg.u('plataforma-portatil-pista-padel/')}">Plataforma portátil</a></li><li><a href="{pg.u('plataforma-flotante-pista-padel/')}">Plataforma flotante</a></li><li><a href="{pg.u('accesorios-pistas-padel/')}">Accesorios personalizados</a></li><li><a href="{pg.u('normativa-pistas-padel/')}">Normativa de pistas de pádel</a></li></ul></div>
<div><p class="fh">Empresa</p><ul><li><a href="{pg.u('quienes-somos/')}">Quiénes somos</a></li><li><a href="{pg.u('proyectos-pistas-padel/')}">Proyectos</a></li><li><a href="{pg.u('#internacional')}">Internacional</a></li><li><a href="{pg.u('quienes-somos/#calidad')}">Compromiso sostenible</a></li><li><a href="{pg.u('#distribuidores')}">Distribuidores</a></li><li><a href="{pg.u('blog-pistas-de-padel/')}">Blog</a></li></ul></div>
<div><p class="fh">Contacto</p><ul><li><a href="{pg.u('contacto/')}">Contacto</a></li><li><a href="{pg.u('#configurador')}">Pedir presupuesto</a></li><li><a href="https://wa.me/{EMPRESA['tel_link']}">WhatsApp</a></li><li><a href="mailto:{EMPRESA['email']}">Email</a></li></ul></div>
</div>

<div class="tb">
<div class="tc"><p class="fh">Calidad y sostenibilidad</p>
<div class="flg"><img src="{pg.a('img/pie/adok-iso-9001.webp')}" alt="Certificado ISO 9001 ADOK Calidad" width="63" height="56" loading="lazy" style="height:56px"><img src="{pg.a('img/pie/adok-iso-14001.webp')}" alt="Certificado ISO 14001 ADOK Medio Ambiente" width="63" height="56" loading="lazy" style="height:56px"><img src="{pg.a('img/pie/made-in-spain.webp')}" alt="Made in Spain: pistas de pádel de fabricación propia en España" width="60" height="44" loading="lazy" style="height:44px"></div>
<p>{EMPRESA['nombre_certificado']} tiene la gestión de calidad (ISO 9001) y ambiental (ISO 14001) certificada por ADOK. Trabajamos con proveedores españoles para reducir nuestra huella de carbono.</p>
<p class="fh" style="margin-top:20px">Miembro de</p>
<a class="flk" href="https://www.clusterpadel.com/" rel="noopener" aria-label="Clúster Internacional de Pádel"><img src="{pg.a('img/pie/cluster.webp')}" alt="Clúster Internacional de Pádel" width="179" height="48" loading="lazy" style="height:48px"></a></div>
<div class="tc"><p class="fh">Premios</p>
<div class="flg"><img src="{pg.a('img/pie/italian-padel-awards.webp')}" alt="Italian Padel Awards" width="169" height="44" loading="lazy" style="height:44px"></div>
<p style="margin-bottom:10px"><b style="color:#fff">Best Padel Club in Italy</b> · Padel Arena Perugia, club equipado con pistas GIMPADEL Berilio Full Panoramic.</p>
<p style="margin-bottom:10px"><b style="color:#fff">Mención Especial 2025</b> · Federación de Pádel de Castilla y León (Gala Padelcyl 2026).</p>
<p><b style="color:#fff">Mención Especial Sector Servicios</b> · FELE Empresas de León, XXXIV Día de la Empresa.</p></div>
<div class="tc"><p class="fh">Partners oficiales</p>
<p class="pl">Distribuidores oficiales de césped</p><div class="flg flp"><img src="{pg.a('img/pie/mondo.webp')}" alt="Mondo" width="144" height="22" loading="lazy" style="height:22px">{partner(pg, "Realturf", 22)}<img src="{pg.a('img/pie/act-sport.webp')}" alt="ACT Sport" width="109" height="22" loading="lazy" style="height:22px"></div>
<p class="pl">Partner tecnológico oficial</p><div class="flg flp"><img src="{pg.a('img/pie/smartpadel.webp')}" alt="Smartpadel" width="121" height="22" loading="lazy" style="height:22px"><img src="{pg.a('img/pie/playtomic.webp')}" alt="Playtomic" width="131" height="22" loading="lazy" style="height:22px"></div>
<p class="fh" style="margin-top:20px">Apoyo institucional</p>
<div class="flg"><img src="{pg.a('img/pie/icecyl-junta.webp')}" alt="Nos impulsa · ICE Castilla y León · Junta de Castilla y León" width="230" height="40" loading="lazy" style="height:40px"><img src="{pg.a('img/pie/pyme-digital.webp')}" alt="Pyme Digital · Fondos Europeos · Cámara de Comercio de León" width="118" height="40" loading="lazy" style="height:40px"></div>
<details class="sleg"><summary>Información sobre financiación</summary><p>Participación en la feria Padel Trend Expo 2024 (Milán) financiada por la Junta de Castilla y León a través del ICE. ARHAM Soluciones y Proyectos S.L. ha sido beneficiaria de Fondos Europeos del Programa Pyme Digital de la Cámara de Comercio de León para mejorar su digitalización y competitividad (2024-2025). #EuropaSeSiente</p></details></div>
<div class="tc"><p class="fh">Normativa de referencia</p><ul class="une">{une}</ul>
<p style="margin-top:12px"><a href="{pg.u('normativa-pistas-padel/')}" style="color:#fff;text-decoration:underline">Guía completa de normativa →</a></p></div>
</div>

<div class="lgl"><span>© {date.today().year} GIMPADEL · {EMPRESA['eslogan']}</span>
<span><a href="{pg.u('aviso-legal/')}">Aviso legal</a> · <a href="{pg.u('politica-de-privacidad/')}">Privacidad</a> · <a href="{pg.u('politica-de-cookies/')}">Cookies</a> · <a href="{pg.u('politica-de-cookies/')}" data-ck>Configurar cookies</a></span></div>
</div></footer>
<a class="wa" href="https://wa.me/{EMPRESA['tel_link']}" aria-label="Escríbenos por WhatsApp" rel="noopener">{ICONS['wa']}</a>
<button class="iab" type="button" aria-haspopup="dialog" aria-controls="iap"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l1.9 5.3 5.3 1.9-5.3 1.9L12 17.2l-1.9-5.3L4.8 10l5.3-1.9z"/><path d="M18.5 15.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z"/></svg><span>Pregúntanos</span></button>
<div class="iap" id="iap" role="dialog" aria-modal="false" aria-labelledby="iat" hidden><div class="iah"><span class="iao"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l1.9 5.3 5.3 1.9-5.3 1.9L12 17.2l-1.9-5.3L4.8 10l5.3-1.9z"/></svg></span><div><b id="iat">Asistente GIMPADEL</b><span>Asistente automático · respuestas de nuestras preguntas frecuentes</span></div><button class="iax" type="button" aria-label="Cerrar asistente">×</button></div>
<div class="ial" aria-live="polite" data-src="{pg.a('asistente.json' if LANG == 'es' else f'asistente-{LANG}.json')}" data-root="{'../' * pg.depth}" data-pv="{1 if PREVIEW else ''}"><div class="iam a">Hola, soy el asistente automático de GIMPADEL: respondo con nuestras preguntas frecuentes sobre modelos, vidrios, iluminación, cubiertas, plazos o cómo montar tu club. Para hablar con una persona, usa WhatsApp.</div><div class="ias"><button type="button">¿Qué diferencia hay entre los 3 modelos Berilio?</button><button type="button">¿Qué vidrio es mejor para una pista de pádel, 10 o 12 mm?</button><button type="button">¿Instaláis fuera de España? ¿Hacéis envíos internacionales?</button></div></div>
<form class="iaf"><label class="hp" for="iai">Tu pregunta</label><textarea id="iai" rows="1" maxlength="1500" placeholder="Escribe tu pregunta…" required></textarea><button type="submit" aria-label="Enviar"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg></button></form>
<a class="iaw" href="https://wa.me/{EMPRESA['tel_link']}" rel="noopener" target="_blank">{ICONS['wa']}<span>Hablar con una persona por WhatsApp</span></a>
<p class="iad">Asistente automático: no es una persona. Para un presupuesto, usa el <a href="{pg.u('#configurador')}">configurador 3D</a>.</p></div>
'''

BASE_JS = r"""<script>
(function(){var h=document.getElementById('hd'),mb=document.getElementById('mb');
function s(){h.classList.toggle('solid',scrollY>40)}addEventListener('scroll',s,{passive:true});s();
mb&&mb.addEventListener('click',function(){var o=h.classList.toggle('open');mb.setAttribute('aria-expanded',o)});
document.addEventListener('click',function(e){document.querySelectorAll('details.lgm[open]').forEach(function(d){if(!d.contains(e.target))d.removeAttribute('open')})});
document.querySelectorAll('#nav a').forEach(function(a){a.addEventListener('click',function(){h.classList.remove('open');mb.setAttribute('aria-expanded','false')})});
var dd=h.querySelector('.dd'),db=dd&&dd.querySelector('.ddb');function dc(o){dd.classList.toggle('op',o);db.setAttribute('aria-expanded',o)}
if(db){db.addEventListener('click',function(e){e.stopPropagation();dc(!dd.classList.contains('op'))});document.addEventListener('click',function(e){if(!dd.contains(e.target))dc(false)});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&dd.classList.contains('op')){dc(false);db.focus()}});dd.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){dc(false)})})}
if('IntersectionObserver'in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12});document.querySelectorAll('.rv').forEach(function(el){io.observe(el)})}else document.querySelectorAll('.rv').forEach(function(el){el.classList.add('in')});
document.querySelectorAll('.vplay').forEach(function(v){v.addEventListener('click',function(){var id=v.dataset.yt,og=location.origin;if(!/^https?:/.test(location.protocol)||!og||og==='null'){window.open('https://www.youtube.com/watch?v='+id,'_blank','noopener');return}var m=document.createElement('div');m.className='vmod';m.setAttribute('role','dialog');m.setAttribute('aria-modal','true');m.setAttribute('aria-label','Vídeo: así fabricamos nuestras pistas de pádel');
m.innerHTML='<div class="vbox"><button class="vx" type="button" aria-label="Cerrar vídeo">×</button><div class="vfr"><iframe src="https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&rel=0&modestbranding=1&playsinline=1&origin='+encodeURIComponent(og)+'" referrerpolicy="strict-origin-when-cross-origin" title="Vídeo: así fabricamos nuestras pistas de pádel" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div><a class="vyt" href="https://www.youtube.com/watch?v='+id+'" target="_blank" rel="noopener">¿No se reproduce? Ver en YouTube ↗</a><p class="vnote">Vídeo de YouTube en modo de privacidad mejorada. Al reproducirlo, YouTube puede guardar datos en tu navegador.</p></div>';
function c(){m.remove();document.removeEventListener('keydown',k);v.focus()}function k(e){if(e.key==='Escape')c()}m.addEventListener('click',function(e){if(e.target===m||e.target.classList.contains('vx'))c()});document.addEventListener('keydown',k);document.body.appendChild(m);m.querySelector('.vx').focus()})});
(function(){var K='gp_ck',GA='G-YDD6137NQ5',d=document,ls;try{ls=localStorage}catch(e){}
function get(){try{var v=JSON.parse(ls.getItem(K));if(v&&Date.now()-v.t<31536e6)return v.a}catch(e){}return null}
function save(a){try{ls.setItem(K,JSON.stringify({a:a,t:Date.now()}))}catch(e){}}
function ga(){if(window.gpGA||!/(^|\.)gimpadel\.com$/.test(location.hostname)||/^pruebas\./.test(location.hostname))return;window.gpGA=1;window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag('js',new Date());gtag('config',GA,{anonymize_ip:true});var sc=d.createElement('script');sc.async=1;sc.src='https://www.googletagmanager.com/gtag/js?id='+GA;d.head.appendChild(sc)}
function wipe(){d.cookie.split(';').forEach(function(c){var n=c.split('=')[0].trim();if(/^_ga/.test(n)){[location.hostname,'.gimpadel.com',''].forEach(function(h){d.cookie=n+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/'+(h?';domain='+h:'')})}})}
var b;function close(){if(b){b.classList.remove('on');setTimeout(function(){b&&b.remove();b=null},300)}}
function open(){if(b)return;var pol=(d.querySelector('a[href*="politica-de-cookies"]')||{}).href||'#',cur=get();b=d.createElement('div');b.className='gck';b.setAttribute('role','dialog');b.setAttribute('aria-label','Preferencias de cookies');
b.innerHTML='<span class="t">Cookies</span><p>Usamos cookies técnicas y, si lo aceptas, de análisis (Google Analytics) para medir visitas. <a href="'+pol+'">Más info</a></p>'+
'<div class="cfg"><label class="ct"><span><b>Técnicas</b><small>Necesarias para el funcionamiento de la web. Siempre activas.</small></span><span class="sw"><input type="checkbox" checked disabled aria-label="Cookies técnicas"><i></i></span></label><label class="ct"><span><b>Análisis</b><small>Google Analytics: estadísticas anónimas de uso.</small></span><span class="sw"><input type="checkbox" id="gck-an"'+(cur===true?' checked':'')+' aria-label="Cookies de análisis"><i></i></span></label></div>'+
'<div class="bt"><button type="button" class="btn b1 sm" data-a="0">Rechazar</button><button type="button" class="btn b1 sm" data-a="1">Aceptar</button><button type="button" class="bc" data-a="c">Configurar</button></div>';
b.addEventListener('click',function(e){var a=e.target.getAttribute('data-a');if(a===null)return;if(a==='c'){b.classList.add('c');a=b.querySelector('[data-a="c"]');var sv=d.createElement('button');sv.type='button';sv.className='btn b4 sm';sv.style.order='-1';sv.style.marginRight='auto';sv.setAttribute('data-a','s');sv.textContent='Guardar selección';b.querySelector('.bt').appendChild(sv);b.querySelector('#gck-an').focus();return}
if(a==='s')a=b.querySelector('#gck-an').checked;else a=a==='1';save(a);if(a)ga();else wipe();close()});d.body.appendChild(b);requestAnimationFrame(function(){b.classList.add('on')})}
var c=get();if(c===true)ga();else if(c===null)setTimeout(open,1200);
d.querySelectorAll('[data-ck]').forEach(function(x){x.addEventListener('click',function(e){e.preventDefault();open()})})})();
var mq=document.getElementById('mq');if(mq){var mb2=mq.querySelector('.mqp');mb2.addEventListener('click',function(){var p=mq.classList.toggle('p');mb2.setAttribute('aria-pressed',p);mb2.setAttribute('aria-label',p?'Reanudar el carrusel':'Pausar el carrusel');mb2.querySelector('path').setAttribute('d',p?'M8 5l11 7-11 7z':'M8 5h3v14H8zM13 5h3v14h-3z')})}
})();
</script>"""

IA_JS = r"""<script>
(function(){var b=document.querySelector('.iab'),P=document.getElementById('iap');if(!b||!P)return;
var L=P.querySelector('.ial'),F=P.querySelector('.iaf'),T=F.querySelector('textarea'),S=F.querySelector('button'),K='gp_ia2',H=[],D=null,R=L.dataset.root||'',PV=!!L.dataset.pv;
var WA='https://wa.me/34747749460',STOP=' the and or of to in on for with is are do does can you your what which how much many there have has it be an de la el los las un una unos unas y o a en con por para que qué se su sus del al es son mi me te lo le como cómo cual cuál cuanto cuánto cuantos cuántos hay tiene tienen teneis tenéis puedo puede podeis podéis quiero sobre más mas muy ya no si sí vuestro vuestra vuestros vuestras os nos ';
try{H=JSON.parse(sessionStorage.getItem(K)||'[]')}catch(e){}
function esc(t){return t.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function url(p){return R+p+(PV&&(p===''||/\/$/.test(p))?'index.html':'')}
function add(r,h){var d=document.createElement('div');d.className='iam '+(r==='user'?'u':'a');d.innerHTML=h;L.appendChild(d);L.scrollTop=L.scrollHeight;return d}
function save(){try{sessionStorage.setItem(K,JSON.stringify(H.slice(-16)))}catch(e){}}
H.forEach(function(m){add(m.r,m.h)});if(H.length){var s0=L.querySelector('.ias');s0&&s0.remove()}
function norm(t){return t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9+ ]/g,' ')}
function toks(t){return norm(t).split(/\s+/).filter(function(w){return w.length>1&&STOP.indexOf(' '+w+' ')<0}).map(function(w){return w.length>5?w.slice(0,5):w})}
function load(){return D?Promise.resolve(D):fetch(L.dataset.src).then(function(r){return r.json()}).then(function(j){D=j.map(function(x){x.tq=toks(x.q);x.ta=toks(x.a);return x});return D})}
function best(q){var qt=toks(q);if(!qt.length)return[];return D.map(function(x){var s=0;qt.forEach(function(w){if(x.tq.indexOf(w)>=0)s+=3;else if(x.ta.indexOf(w)>=0)s+=1});return{x:x,s:s/Math.sqrt(qt.length)}}).filter(function(o){return o.s>=1.7}).sort(function(a,b){return b.s-a.s}).slice(0,3)}
function chips(list){return list.length?'<div class="ias">'+list.map(function(o){return '<button type="button">'+esc(o.x.q)+'</button>'}).join('')+'</div>':''}
function answer(q){var r=best(q),h;
if(r.length){var x=r[0].x;h='<b>'+esc(x.q)+'</b>\n'+esc(x.a)+(x.u!==undefined?'\n<a href="'+url(x.u)+'">Más información →</a>':'');}
else h='No encuentro esa respuesta en nuestras preguntas frecuentes. Una persona del equipo te contesta enseguida por <a href="'+WA+'" rel="noopener" target="_blank">WhatsApp</a> o en <a href="mailto:sales@gimpadel.com">sales@gimpadel.com</a>. Si buscas precio, diseña tu pista en el <a href="'+url('configurador-pista-padel-3d/')+'">configurador 3D</a> y te mandamos presupuesto en 24 h.';
var d=add('assistant',h);H.push({r:'assistant',h:h});save();
if(r.length>1){var c=document.createElement('div');c.innerHTML='<p class="iar">También te puede interesar:</p>'+chips(r.slice(1));L.appendChild(c);L.scrollTop=L.scrollHeight}}
function ask(q){q=q.trim();if(!q)return;L.querySelectorAll('.ias,.iar').forEach(function(e){e.remove()});var h=esc(q);add('user',h);H.push({r:'user',h:h});save();S.disabled=true;
load().then(function(){setTimeout(function(){answer(q);S.disabled=false},250)}).catch(function(){S.disabled=false;answer('')});window.gtag&&gtag('event','asistente_pregunta')}
function show(o){P.hidden=!o;b.setAttribute('aria-expanded',o);if(o){load().catch(function(){});setTimeout(function(){T.focus()},50)}}
b.addEventListener('click',function(){show(P.hidden)});P.querySelector('.iax').addEventListener('click',function(){show(false);b.focus()});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!P.hidden){show(false);b.focus()}});
F.addEventListener('submit',function(e){e.preventDefault();var q=T.value;T.value='';T.style.height='';ask(q)});
T.addEventListener('keydown',function(e){if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();F.requestSubmit()}});
T.addEventListener('input',function(){T.style.height='';T.style.height=Math.min(T.scrollHeight,120)+'px'});
L.addEventListener('click',function(e){var t=e.target.closest('.ias button');if(t)ask(t.textContent)});var X=document.querySelector('.dsp');if(X&&'IntersectionObserver' in window)new IntersectionObserver(function(e){document.body.classList.toggle('nofab',e[0].isIntersecting)},{rootMargin:'-30% 0px -30% 0px'}).observe(X)})();
</script>"""
GM_JS = r"""<script>(function(){var b=document.querySelector('.gmt'),h=document.documentElement;function sy(){var d=h.classList.contains('dk');b.setAttribute('aria-pressed',d);b.setAttribute('aria-label',d?'Modo claro':'Modo oscuro')}sy();b.addEventListener('click',function(){h.classList.toggle('dk');try{localStorage.gm=h.classList.contains('dk')?'d':'c'}catch(e){}sy()})})();</script>"""
if MODO_NOCHE: BASE_JS += GM_JS
else: GM_TOG = ''
BASE_JS += IA_JS
# Móvil: la pista 3D queda fija arriba mientras se eligen opciones; se suelta al llegar al resumen y al formulario
BASE_JS += r"""<script>(function(){var c=document.querySelector('.cfg'),sm=document.getElementById('sum');if(!c||!sm)return;var k=0;function u(){k=0;c.classList.toggle('pin',sm.getBoundingClientRect().top>innerHeight*.55)}addEventListener('scroll',function(){if(!k)k=requestAnimationFrame(u)},{passive:true});u()})()</script>"""
# Móvil: al llegar al pie legal se ocultan los botones flotantes para no tapar el texto (sin reservar hueco negro debajo)
BASE_JS += r"""<script>(function(){var l=document.querySelector('.lgl');if(!l||!('IntersectionObserver'in window))return;var m=matchMedia('(max-width:768px)');new IntersectionObserver(function(e){document.body.classList.toggle('finpie',m.matches&&e[0].isIntersecting)}).observe(l)})()</script>"""
# Texto alternativo del visor 3D (canvas de three.js): remite al resumen de la configuración
BASE_JS += r"""<script>(function(){var v=document.getElementById('viewer');if(!v)return;function f(){var c=v.querySelector('canvas');if(!c)return false;c.setAttribute('role','img');c.setAttribute('aria-label','Vista 3D interactiva de la pista configurada. El resumen de la configuración está en la lista «Tu configuración».');if(document.getElementById('sum'))c.setAttribute('aria-describedby','sum');return true}if(!f())new MutationObserver(function(m,o){if(f())o.disconnect()}).observe(v,{childList:true,subtree:true})})()</script>"""
# Listas de países ordenadas alfabéticamente en el idioma de la página
BASE_JS += r"""<script>document.querySelectorAll('select[name=pais]').forEach(function(s){var L=document.documentElement.lang||'es',o=[].slice.call(s.options),k=o.filter(function(x){return x.value&&x.value!=='XX'});k.sort(function(a,b){return a.text.localeCompare(b.text,L)});var last=o.filter(function(x){return!x.value&&!x.disabled||x.value==='XX'});k.concat(last).forEach(function(x){s.appendChild(x)})})</script>"""
# WhatsApp con el mensaje ya escrito: desde qué página nos escriben (el configurador añade la configuración)
BASE_JS += r"""<script>document.querySelectorAll('a[href^="https://wa.me/"]').forEach(function(a){if(a.href.indexOf('text=')<0)a.href=a.href.split('?')[0]+'?text='+encodeURIComponent('Hola, os escribo desde esta página de GIMPADEL:'+' '+location.origin+location.pathname)})</script>"""
# Formularios: ningún campo sale como inválido (aria-invalid) antes de tocarlo; se valida al salir del campo o al enviar
BASE_JS += r"""<script>document.querySelectorAll('form[novalidate]').forEach(function(f){var r=[].slice.call(f.querySelectorAll('[required]'));
r.forEach(function(e){e.removeAttribute('required');e.setAttribute('aria-required','true');e.addEventListener('blur',function(){e.required=true})});
f.addEventListener('submit',function(){r.forEach(function(e){e.required=true})},true)})</script>"""


def bars(notas):
    return '<div class="bars">' + ''.join(f'<div class="bar"><span style="text-align:left;color:inherit">{k}</span><i style="--v:{v*10}%"></i><span>{v}/10</span></div>' for k, v in notas.items()) + '</div>'

MC_FEAT = {'pro': (False, False, 'Clubes y exportación'), 'panoramic': (True, False, 'Clubes premium'), 'full': (True, True, 'Torneos y pistas centrales')}

RASGO_IC = [   # icono de línea para cada rasgo del modelo (por palabra clave)
    ('aletas', '<path d="M5 20V6l9-3v17"/><path d="M14 8l5 2v10"/><circle class="a" cx="9.5" cy="11" r="2"/>'),
    ('360', '<circle cx="12" cy="12" r="8.5"/><ellipse class="a" cx="12" cy="12" rx="8.5" ry="3.5"/><path d="M12 3.5v17"/>'),
    ('sin montantes', '<rect x="3.5" y="5" width="17" height="14" rx="1"/><path class="a" d="M7 15l4-6M11 16l5-7"/>'),
    ('montantes', '<path d="M3 20h18M5 20V5M12 20V5M19 20V5M3 5h18"/><path class="a" d="M5 12h14"/>'),
    ('viga', '<path d="M3 7h18M3 10h18"/><path d="M5 10v10M19 10v10"/><path class="a" d="M3 20h4M17 20h4"/>'),
    ('led', '<path d="M7 21V7h7"/><rect class="a" x="13" y="4.5" width="7" height="4.5" rx="1"/><path class="a" d="M16.5 12v2.5M13.5 11.5l-1.2 2.2M19.5 11.5l1.2 2.2"/>'),
    ('ral', '<path d="M12 3.5c-4.7 0-8.5 3.6-8.5 8.1 0 4.1 3.3 7.4 7.5 7.4 1.2 0 1.6-.8 1.6-1.5 0-1.3-1-1.5-1-2.6 0-.8.7-1.4 1.5-1.4h2.4c2.8 0 5-2.2 5-4.9 0-2.8-3.6-5.1-8.5-5.1z"/><circle class="a" cx="7.5" cy="11" r="1.2"/><circle class="a" cx="10" cy="7.3" r="1.2"/><circle class="a" cx="14.5" cy="7.3" r="1.2"/>'),
    ('interior', '<circle class="a" cx="17" cy="7" r="2.6"/><path class="a" d="M17 2.5v1M21.5 7h-1M20.2 3.8l-.7.7"/><path d="M3 20V11l6-5 6 5v9z"/><path d="M7.5 20v-4.5h3V20"/>'),
]
def rasgo_ic(t):
    t = t.lower()
    return next((ic for k, ic in RASGO_IC if k in t), RASGO_IC[3][1])

def mc_feat(key):
    a, b, u = MC_FEAT[key]
    f = lambda ok, t: f'<li class="{"y" if ok else "n"}">{"✓" if ok else "—"} {t}</li>'
    return f'<ul class="mcf">{f(a, "Cristal sin montantes")}{f(b, "Sin pilares en las esquinas (360°)")}<li class="u"><b>Ideal para</b> {u}</li></ul>'

# Precios orientativos (los da GIMPADEL; sin IVA). Cambiar aquí cambia fichas, tarjetas, FAQ, datos estructurados y llms.txt
PRECIO = {'pro': 18900, 'panoramic': 20900, 'full': 22500}
def eur(n): return f'{n:,}'.replace(',', '.') + ' €'
def desde(key): return f'Desde {eur(PRECIO[key])} + IVA'

def model_card(pg, key, m, h='h3', compact=False):
    if compact:
        return f'''<a class="mc mcs rv" href="{pg.u('pistas/' + m['slug'] + '/')}"><div class="im">{picture(pg, 'card-' + m['slug'], f'Pista de pádel GIMPADEL {m["nombre"]}', '(max-width:960px) 80vw, 520px')}</div><div class="bd"><{h}>{m['nombre']}</{h}><div class="tg">{m['tag']}</div><p class="mpr">{desde(key)}</p><span class="mcl">Ver ficha →</span></div></a>'''
    return f'''<article class="mc rv">
<div class="im">{picture(pg, 'card-' + m['slug'], f'Pista de pádel GIMPADEL {m["nombre"]}', '(max-width:960px) 100vw, 400px')}</div>
<div class="bd"><{h}>{m['nombre']}</{h}><div class="tg">{m['tag']}</div><p class="mpr">{desde(key)}</p><p>{m['corto']}</p>{bars(m['notas'])}{mc_feat(key)}
<div class="ac"><a class="btn b1 sm c3d" href="{pg.u(CFG_KEY + '?modelo=' + key)}"><svg class="cu" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l8.5 4.8v9.4L12 21.5l-8.5-4.8V7.3z M3.5 7.3L12 12l8.5-4.7M12 12v9.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>Configurar en 3D</a><a class="btn b4 sm fdt" href="{pg.u('pistas/' + m['slug'] + '/')}"><svg class="pl" viewBox="0 0 26 16" aria-hidden="true"><rect x="1" y="1" width="24" height="14" rx=".5"/><path d="M13 1v14M6.2 1v14M19.8 1v14M6.2 8h13.6"/></svg>Ficha técnica<span class="hp"> {m['nombre']}</span></a></div></div>
</article>'''

def compare(pg, cur=None):
    ks = list(MODELOS)
    th = ''.join(f'<th scope="col"{" class=\"cur\"" if k == cur else ""}><a href="{pg.u("pistas/" + MODELOS[k]["slug"] + "/")}">{MODELOS[k]["nombre"]}</a></th>' for k in ks)
    rows = [('Estructura', 'estructura'), ('Visibilidad', 'vis'), ('Iluminación de serie', 'ilum'), ('Uso recomendado', 'uso')]
    body = ''.join(f'<tr><th scope="row">{a}</th>' + ''.join(f'<td{" class=\"cur\"" if k == cur else ""}>{esc(MODELOS[k][b])}</td>' for k in ks) + '</tr>' for a, b in rows)
    for n in ['Solidez', 'Estética', 'Rebotes', 'Ritmo de juego']:
        body += f'<tr><th scope="row">{n}</th>' + ''.join(f'<td{" class=\"cur\"" if k == cur else ""}>{MODELOS[k]["notas"][n]}/10</td>' for k in ks) + '</tr>'
    common = '<tr><th scope="row">Común a los tres</th><td colspan="3">20 × 10 m reglamentaria · vidrio templado de 10 o 12 mm, laminado 6+6 mm o Acoustic · cualquier color RAL · césped fibrilado o texturizado (WPT) · interior y exterior</td></tr>'
    return f'<div class="scroll"><table class="cmp2"><caption class="hp">Comparativa de pistas de pádel Berilio Pro, Berilio Panoramic y Berilio Full Panoramic</caption><thead><tr><td></td>{th}</tr></thead><tbody>{body}{common}</tbody></table></div>'

def faq_html(items):
    return ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in items)

def faq_ld(items):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}

def crumbs_ld(pg, items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + '/' + loc(p)} for i, (n, p) in enumerate(items)]}

# ------------------------------------------------------------------ CONFIGURADOR 3D
COL_EST = [('Negro RAL 9005', '#111111'), ('Azul RAL 5010', '#22488a'), ('Gris RAL 7037', '#7f7f7f'), ('Violeta RAL 4005', '#8c67d8'), ('Naranja RAL 2003', '#ec7a10'), ('Verde RAL 6018', '#4f9a35'), ('Blanco RAL 9016', '#ecece6')]
COL_CES = [('Azul', '#0d43ac'), ('Verde', '#336f1c'), ('Negro', '#393b3d'), ('Gris', '#5b5959'), ('Rojo', '#ce0b1a'), ('Teja', '#a13327'), ('Violeta', '#723680'), ('Azul navy', '#1c2b4f'), ('Bitono', '#0d43ac')]   # Bitono: azul claro en la zona de saque (fondo, tras la línea de saque) y azul oscuro en el centro
CES_FAB = {'ACT Sport': ['Azul', 'Negro', 'Rojo', 'Teja', 'Violeta', 'Verde'], 'Mondo': ['Azul', 'Verde', 'Teja', 'Negro', 'Rojo', 'Bitono'],
           'Realturf': ['Azul', 'Negro', 'Rojo', 'Teja', 'Violeta', 'Azul navy', 'Gris', 'Verde']}   # colores de cada fabricante
CES_TILE = {'Azul': 'azul', 'Verde': 'verde', 'Negro': 'negro', 'Rojo': 'rojo', 'Teja': 'terracota', 'Violeta': 'violeta', 'Gris': 'gris'}   # fotos de muestras reales (src/img-cesped.py)
ILUM = [('200', 'LED 200 W · 579 lx · Clase II'), ('240', 'LED 240 W · 697 lx · Clase II'),
        ('320', 'LED 320 W · 788 lx · Clase I'), ('perimetral', 'LED perimetral · 1000 lx · Clase I'), ('Sin iluminación', 'Sin iluminación')]
ILUM_LUX = {'200': 579, '240': 697, '320': 788, 'perimetral': 1000}
EXTRAS = [('SmartPadel (pista domotizable)', False), ('Protecciones en las entradas de la pista', True), ('Bancos personalizados', True)]

def radios(name, opts, checked=0, cls='op'):
    out = []
    for i, (lab, val) in enumerate(opts):
        idv = f'{name}{i}'
        if cls == 'op cl':
            out.append(f'<div class="o"><input type="radio" name="{name}" id="{idv}" value="{esc(lab)}" data-hex="{val}"{" checked" if i == checked else ""}><label for="{idv}" style="background:{val}" title="{esc(lab)}"><span class="hp">{esc(lab)}</span></label></div>')
        else:
            out.append(f'<div class="o"><input type="radio" name="{name}" id="{idv}" value="{esc(val)}" data-label="{esc(lab)}"{" checked" if i == checked else ""}><label for="{idv}">{esc(lab)}</label></div>')
    return f'<div class="{cls}">' + ''.join(out) + '</div>'

TR_KEYS = ['Modelo', 'Estructura', 'Césped', 'Iluminación', 'Báculo', 'Vidrio', 'Ubicación', 'Extras', 'Nº de pistas', 'Recomendada para el modelo', 'Recomendado para el modelo',
           'También le interesa', 'Equipamiento', 'Entradas', 'Con puertas', 'Entrada de competición (sin puertas)', 'Estado de la obra', 'Tamaño', 'Pádel 20 × 10 m', 'Individual 20 × 6 m', 'Recto', 'Curvo', 'En Z', 'Exterior', 'Interior', 'Exterior con cubierta', 'Vidrio templado 10 mm', 'Vidrio templado 12 mm', 'Vidrio laminado 6+6 mm', 'Vidrio Acoustic System',
           ' (personalizado)', 'Sin iluminación', 'Iluminación lineal', 'Encender luces', 'Apagar luces', 'Recomendada', 'según el modelo', 'Perimetral', 'Sin luz', 'solo estructura', 'Elige un sistema y míralo encendido en el 3D', 'Vidrio', 'Indiferente', 'Fabricante', 'Color'] + [n for n, _ in COL_EST + COL_CES] + [t for t, _ in EXTRAS] + [t for _, t in ILUM]
# textos que viven dentro del JavaScript común (cookies, vídeo, carrusel, asistente): se traducen solo dentro de <script>
JS_TXT = ['Hola, os escribo desde esta página de GIMPADEL:', 'Vista 3D interactiva de la pista configurada. El resumen de la configuración está en la lista «Tu configuración».', 'Pistas GIMPADEL instaladas y en juego.', 'Vídeo: así fabricamos nuestras pistas de pádel', '¿No se reproduce? Ver en YouTube ↗', 'Vídeo de YouTube en modo de privacidad mejorada. Al reproducirlo, YouTube puede guardar datos en tu navegador.', 'Cerrar vídeo',
          'Preferencias de cookies', 'Usamos cookies técnicas y, si lo aceptas, de análisis (Google Analytics) para medir visitas.', 'Más info', 'Técnicas', 'Necesarias para el funcionamiento de la web. Siempre activas.',
          'Cookies técnicas', 'Análisis', 'Google Analytics: estadísticas anónimas de uso.', 'Cookies de análisis', 'Rechazar', 'Aceptar', 'Configurar', 'Guardar selección',
          'Reanudar el carrusel', 'Pausar el carrusel', 'Modo claro', 'Modo oscuro', 'Más información →', 'No encuentro esa respuesta en nuestras preguntas frecuentes. Una persona del equipo te contesta enseguida por',
          'Si buscas precio, diseña tu pista en el', 'y te mandamos presupuesto en 24 h.', 'También te puede interesar:']
JS_STR = ['Hola, vengo del configurador 3D de GIMPADEL:', 'Configurador 3D', 'Tu configuración', 'Abrir mi configuración en gimpadel.com', 'Hablemos de tu proyecto', 'Fabricación propia en España', 'Tu configuración de pista GIMPADEL', 'Recupera esta configuración en:', 'Configuración orientativa: un técnico de GIMPADEL revisa cada proyecto y te envía el presupuesto definitivo.', '4 ud', '8 ud', 'Clase I', 'Clase II', 'Enlace copiado', 'Copiar enlace de esta configuración', 'RAL especial', 'Logo cargado', 'Adjunto', 'Sube tu logo y míralo en la red', 'El archivo es demasiado grande (máx. 8 MB).', 'malla', 'Individual', 'Configuración', 'Añadir otra configuración', 'Eliminar configuración', 'Total', 'pista', 'pistas', 'Tu navegador no admite 3D. Puedes enviar la configuración igualmente.', 'Enviando…', '¡Recibido! Un técnico de GIMPADEL te escribirá en menos de 24 h.',
          'Solicitud enviada', 'Recibir presupuesto en 24 h', 'Modo demo: en el servidor esta solicitud se crea como lead en Odoo CRM con la imagen 3D adjunta.',
          'No hemos podido enviar la solicitud. Escríbenos a ' + EMPRESA['email'] + ' o por WhatsApp.']

def configurador(pg):
    modelos = radios('modelo', [(m['nombre'], k) for k, m in MODELOS.items()])
    ent = radios('entr', [('Entrada de competición (sin puertas)', 'Entrada de competición (sin puertas)'), ('Con puertas', 'Con puertas')])
    est = radios('color', COL_EST, cls='op cl')
    est = est[:-6] + '<div class="o"><input type="radio" name="color" id="colorx" value="RAL especial" data-hex="#2a7f62"><label for="colorx" class="rx" title="RAL especial"><span class="hp">RAL especial</span></label></div></div>'
    ces = radios('turf', COL_CES, cls='op cl')
    for n, h in COL_CES:   # muestra real del césped dentro del círculo
        if n not in CES_TILE: continue
        ces = ces.replace(f'style="background:{h}" title="{esc(n)}"', f'style="background:{h} url({pg.a("img/cesped/" + CES_TILE[n] + ".jpg")}) center/220% " title="{esc(n)}"')
    ces = ces.replace('style="background:#0d43ac" title="Bitono"', f'style="background:linear-gradient(135deg,rgba(43,127,214,.9) 50%,transparent 50%),#0d43ac url({pg.a("img/cesped/azul.jpg")}) center/220%" title="Bitono · azul claro / azul oscuro"')
    ub = radios('ubic', [('Exterior', 'Exterior'), ('Interior', 'Interior'), ('Exterior con cubierta', 'Exterior con cubierta')])
    VID_IC = {   # corte del vidrio visto de canto
        '10': '<rect x="15" y="6" width="5" height="28" rx="1"/>',
        '12': '<rect x="14" y="6" width="8" height="28" rx="1"/>',
        '66': '<rect x="11" y="6" width="5" height="28" rx="1"/><rect x="20" y="6" width="5" height="28" rx="1"/><path class="il" d="M18 6v28"/>',
        'ac': '<rect x="9" y="6" width="6" height="28" rx="1"/><path class="sw" d="M20 14c3 3 3 9 0 12M24 10c5 5 5 15 0 20M28 7c6 7 6 19 0 26"/>'}
    vid = '<div class="vdi">' + ''.join(
        f'<div class="o"><input type="radio" name="vidrio" id="vidrio{i}" value="{esc(v)}" data-label="{esc(t)}"{" checked" if i == 1 else ""}><label for="vidrio{i}"><svg viewBox="0 0 36 40" aria-hidden="true">{VID_IC[k]}</svg><span>{esc(t)}</span></label></div>'
        for i, (k, t, v) in enumerate([('10', '10 mm', 'Vidrio templado 10 mm'), ('12', '12 mm', 'Vidrio templado 12 mm'), ('66', '6+6 mm', 'Vidrio laminado 6+6 mm'), ('ac', 'Acoustic', 'Vidrio Acoustic System')])) + '</div>'
    IL_IC = {
        '200': '<path d="M14 37V9h8"/><rect class="ac" x="21" y="6" width="8" height="6" rx="1"/><path class="ry" d="M25 15v6M21.5 14l-2.5 5M28.5 14l2.5 5"/>',
        '240': '<path d="M20 37V9"/><path d="M9 9h22"/><rect class="ac" x="9" y="7" width="22" height="3" rx="1.5"/><path class="ry" d="M12 14v5M20 14v6M28 14v5"/>',
        '320': '<path d="M20 37V9"/><path d="M8 9h24"/><rect class="ac" x="8" y="7" width="24" height="3" rx="1.5"/><path class="ry" d="M10 14v6M15 14v7M20 14v8M25 14v7M30 14v6"/>',
        'perimetral': '<rect class="ac" x="6" y="9" width="28" height="14" rx="1.5"/><path class="ry" d="M10 27v4M16 27v5M24 27v5M30 27v4"/><path d="M6 36h28"/>',
        'Sin iluminación': '<path d="M14 37V9h8"/><rect x="21" y="6" width="8" height="6" rx="1"/><path class="no" d="M8 8l24 24"/>'}
    IL_TXT = {'200': ('200 W', '579 lx · Clase II'), '240': ('240 W', '697 lx · Clase II'), '320': ('320 W', '788 lx · Clase I'),
              'perimetral': ('Perimetral', '1000 lx · Clase I'), 'Sin iluminación': ('Sin luz', 'solo estructura')}
    ilt = '<div class="ilt">' + ''.join(f'<div class="o"><input type="radio" name="ilt" id="ilt{i}" value="{esc(v)}"{" checked" if v == "240" else ""}><label for="ilt{i}"><span class="ud" data-u="{"1" if v in ILUM_LUX and v != "perimetral" else ""}"></span><svg viewBox="0 0 40 40" aria-hidden="true">{IL_IC[v]}</svg><b>{esc(IL_TXT[v][0])}</b><small data-lx="{esc(IL_TXT[v][1])}">{esc(IL_TXT[v][1])}</small></label></div>' for i, (v, t) in enumerate(ILUM)) + '</div>'
    il = ''.join(f'<option value="{esc(v)}" data-t="{esc(t)}"{" selected" if v == "240" else ""}>{esc(("8 ud · " if v in ILUM_LUX else "") + t)}</option>' for v, t in ILUM)
    OPT_IC = {   # iconos de línea 40 × 40 de «Más opciones»
        'puertas': '<rect x="9" y="5" width="22" height="31" rx="1.5"/><rect x="13" y="9" width="14" height="23" rx="1"/><circle class="ac" cx="24" cy="21" r="1.6"/>',
        'compe': '<path d="M9 36V6M31 36V6M9 6h22"/><path class="ac" d="M14 21h11M21 16l5 5-5 5"/>',
        'ext': '<circle class="ac" cx="20" cy="13" r="5"/><path class="ac" d="M20 3v2.5M20 20.5V23M10 13h2.5M27.5 13H30M13 6l1.8 1.8M25.2 18.2 27 20M27 6l-1.8 1.8M14.8 18.2 13 20"/><path d="M5 34h30M8 34v-5h24v5"/>',
        'int': '<path d="M5 17 20 6l15 11"/><path d="M8 15v20h24V15"/><rect class="ac" x="13" y="24" width="14" height="7" rx="1"/>',
        'cub': '<path d="M4 18c5-9 27-9 32 0"/><path d="M7 16v19M33 16v19"/><path d="M4 35h32"/><rect class="ac" x="12" y="27" width="16" height="5" rx="1"/>',
        'smart': '<rect x="11" y="4" width="18" height="32" rx="3"/><path d="M17 31h6"/><path class="ac" d="M15 14a7 7 0 0 1 10 0M17.5 17a3.5 3.5 0 0 1 5 0"/><circle class="ac" cx="20" cy="20.5" r="1.2"/>',
        'prot': '<path d="M12 35V6"/><rect class="ac" x="16" y="8" width="8" height="25" rx="4"/><path d="M28 35V6"/>',
        'banco': '<path d="M5 18h30M5 22h30"/><path d="M8 22l-2 13h5l2-13M32 22l2 13h-5l-2-13"/><path class="ac" d="M10 29h20"/>'}
    def otile(name, typ, i, ic, lab, val, chk=False):
        return f'<div class="o"><input type="{typ}" name="{name}" id="{name}{i}" value="{esc(val)}" data-label="{esc(lab)}"{" checked" if chk else ""}><label for="{name}{i}"><svg viewBox="0 0 40 40" aria-hidden="true">{OPT_IC[ic]}</svg><span>{esc(lab)}</span></label></div>'
    ent = '<div class="oti">' + otile('entr', 'radio', 1, 'compe', 'Competición (sin puertas)', 'Entrada de competición (sin puertas)', True) + otile('entr', 'radio', 0, 'puertas', 'Con puertas', 'Con puertas') + '</div>'
    cfab = '<div class="fab">' + ''.join(f'<div class="o"><input type="radio" name="cfab" id="cfab{i}" value="{esc(v)}"{" checked" if i == 0 else ""}><label for="cfab{i}">{esc(t)}</label></div>' for i, (t, v) in enumerate([('Indiferente', 'Sin preferencia'), ('Mondo', 'Mondo'), ('ACT Sport', 'ACT Sport'), ('Realturf', 'Realturf')])) + '</div>'
    ub = '<div class="oti">' + ''.join(otile('ubic', 'radio', i, k, t, t, i == 0) for i, (k, t) in enumerate([('ext', 'Exterior'), ('int', 'Interior'), ('cub', 'Exterior con cubierta')])) + '</div>'
    ex = ''.join(otile('extra', 'checkbox', i, k, t, v, c) for i, (k, t, v, c) in enumerate([('smart', 'SmartPadel (domotizable)', EXTRAS[0][0], EXTRAS[0][1]), ('prot', 'Protecciones en las entradas', EXTRAS[1][0], EXTRAS[1][1]), ('banco', 'Bancos personalizados', EXTRAS[2][0], EXTRAS[2][1])]))
    paises = CON_PAISES[:-1] + [('XX', 'Otro')]
    po = '<option value="" disabled selected>País *</option>' + ''.join(f'<option value="{c}">{n}</option>' for c, n in paises)
    return f'''<section id="configurador" class="dark" aria-labelledby="cfg-t">
<div class="w">
<span class="eb">Configurador 3D</span>
<h2 id="cfg-t">Diseña tu pista <em>en 3D</em></h2>
<p class="lead">Elige modelo, colores, iluminación, vidrio y número de pistas, paso a paso. ¿Varias pistas distintas? Añade otra configuración y combínalas en la misma solicitud. Un técnico la revisa y te manda un presupuesto cerrado en 24 h.</p>
<p class="nocfg">¿Prefieres hablar sin configurar nada? <a href="#lead" data-md="ct">Escríbenos directamente</a></p>
<div class="cfg">
<div>
<div class="vw" id="viewer">
<div class="ld" id="loading">{picture(pg, 'card-berilio-pro', '', '(max-width:1060px) 100vw, 760px')}<span style="position:relative">Cargando pista 3D…</span></div>
<div class="vs" role="group" aria-label="Vistas de cámara"><button type="button" data-view="perspectiva">Perspectiva</button><button type="button" data-view="frontal">Fondo</button><button type="button" data-view="cenital">Cenital</button><button type="button" data-view="jugador">Vista jugador</button></div>
<button type="button" class="vpw" id="pwr" aria-pressed="false" title="Encender o apagar la iluminación"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v8"/><path d="M6.4 6.6a8 8 0 1 0 11.2 0"/></svg><span>Encender luces</span></button>
<span class="mn" id="mname">Berilio Pro</span><span class="ht">Arrastra para girar · rueda o pellizca para zoom</span>
</div>
<div class="grp" id="grp" role="group" aria-label="Configuraciones de tu pedido"></div>
<p class="gh" id="gh">¿Pistas distintas? Pulsa <b>«+ Añadir otra configuración»</b> (p. ej. 2 azules y 1 negra).</p>
<div class="st" id="steps">
<fieldset class="sp f"><legend class="hp">Modelo</legend><h3>1 · Modelo y tamaño</h3>{modelos}<div class="s1x"><div class="bacs" role="group" aria-label="Tipo de báculo"><span class="vdl">Báculo</span><select id="baculo" class="hp" aria-label="Tipo de báculo" tabindex="-1"><option value="auto">Recomendado para el modelo</option><option value="recto">Recto</option><option value="curvo">Curvo</option><option value="z">En Z</option></select><button type="button" class="bac" data-b="recto" aria-pressed="false" title="Báculo recto"><svg viewBox="0 0 32 40" aria-hidden="true"><path d="M16 38V7"/><path class="lp" d="M9 6h14"/></svg><span>Recto</span></button><button type="button" class="bac" data-b="curvo" aria-pressed="false" title="Báculo curvo"><svg viewBox="0 0 32 40" aria-hidden="true"><path d="M11 38V20c0-9 4-13 12-13"/><path class="lp" d="M19 7h9"/></svg><span>Curvo</span></button><button type="button" class="bac" data-b="z" aria-pressed="false" title="Báculo en Z"><svg viewBox="0 0 32 40" aria-hidden="true"><path d="M11 38V22l10-8V7"/><path class="lp" d="M15 6h12"/></svg><span>En Z</span></button></div><label class="tz"><input type="checkbox" id="indiv"><svg class="tzi" viewBox="0 0 48 30" aria-hidden="true"><rect class="tzr" x="3" y="4" width="42" height="22" rx="1.5"/><path class="tzl" d="M24 4v22M10 15h28"/></svg><span class="tzt"><b>Pista individual</b><small>20 × 6 m · partidos 1 contra 1</small></span><span class="tzs" aria-hidden="true"></span></label></div></fieldset>
<fieldset class="sp"><legend class="hp">Color de la estructura</legend><h3>2 · Color de la estructura</h3>{est}<div class="cn" id="colname">Negro RAL 9005</div><div class="rxr" id="rxr" hidden><label class="rxp"><input type="color" id="colx" value="#2a7f62" aria-label="Elige el color"> <span>Elige el tono</span></label><input type="text" id="ralx" placeholder="Nº RAL si lo sabes (ej.: RAL 6018)" aria-label="Número RAL"></div><div class="bic" id="bic"><label class="tz"><input type="checkbox" id="bicolor"><svg class="tzi" viewBox="0 0 48 30" aria-hidden="true"><rect x="3" y="4" width="42" height="22" rx="1.5" fill="#1b2d45" stroke="#9fd4ff" stroke-width="1.6"/><path class="tzb" d="M5 6h38v9H5z"/></svg><span class="tzt"><b>Bicolor</b><small>Malla en otro color</small></span><span class="tzs" aria-hidden="true"></span></label><div class="bc2"><label class="rxp"><input type="color" id="col2x" value="#f1f0ea" aria-label="Color de la malla"> <span>Color de la malla: <b id="colname2">≈ RAL 9016 Blanco tráfico</b></span></label></div></div></fieldset>
<fieldset class="sp"><legend class="hp">Color del césped</legend><h3>3 · Césped</h3><span class="vdl">Fabricante</span>{cfab}<span class="vdl cvl">Color</span>{ces}<div class="cn" id="turfname">Azul</div></fieldset>
<fieldset class="sp f"><legend class="hp">Iluminación</legend><h3>4 · Iluminación <i class="ilh">Elige un sistema y míralo encendido en el 3D</i></h3><select id="ilum" class="hp" aria-label="Iluminación" tabindex="-1">{il}</select>{ilt}</fieldset>
<fieldset class="sp"><legend class="hp">Vidrio</legend><h3>5 · Vidrio</h3><div class="vd">{vid}</div></fieldset>
<fieldset class="sp"><legend class="hp">Número de pistas</legend><h3>6 · ¿Cuántas pistas así?</h3><div class="qt"><button type="button" id="qm" aria-label="Menos pistas">−</button><output id="qty" aria-live="polite">1</output><button type="button" id="qp" aria-label="Más pistas">+</button></div></fieldset>
<fieldset class="sp f adv"><legend class="hp">Más opciones</legend><h3>7 · Más opciones <i>(opcional)</i></h3>
<div class="advg">
<div class="ag"><span class="vdl">Entradas a pista</span>{ent}</div>
<div class="ag"><span class="vdl">Ubicación</span>{ub}</div>
<div class="ag f"><span class="vdl">Equipamiento · se ve en el 3D</span><div class="oti">{ex}</div></div>
</div></fieldset>
</div></div>
<aside class="sum" aria-labelledby="sum-t">
<span class="sme">Resumen de tu configuración</span><h3 id="sum-t">Tu proyecto <em>GIMPADEL</em></h3><p class="sm2"><span class="s2a">Un técnico lo revisa y te enviamos presupuesto con imagen 3D.</span><span class="s2b">Sin configurar nada: déjanos tus datos y te contactamos.</span></p>
<button type="button" class="btn b4 sm smd sma" data-md="ct"><svg class="smi" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/></svg>Solo quiero contactar</button><button type="button" class="btn b4 sm smd smb" data-md="cfg"><svg class="smi" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>Volver a mi configuración</button>
<ul id="sum"></ul>
<button type="button" class="btn b1 cfp" id="cfg-pdf"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M12 11v6M9.5 14.5 12 17l2.5-2.5"/></svg><span>Descargar PDF de esta configuración</span></button><div class="cfrow"><button type="button" class="cfl" id="cfg-link" data-base="{pg.u(CFG_KEY)}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></svg><span>Copiar enlace de esta configuración</span></button>
<div class="lgu"><label class="lgb" for="flogo"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M5 20h14v-2H5v2zm7-16-5 5h3v6h4V9h3l-5-5z"/></svg><span id="lgt">Sube tu logo y míralo en la red</span></label><input type="file" id="flogo" accept="image/png,image/jpeg,image/webp,image/svg+xml" hidden><button type="button" id="lgx" class="lgx" hidden>Quitar</button><small>Lo colocamos junto al de GIMPADEL en la protección de la red. PNG o SVG, mejor con fondo transparente.</small></div></div>
<form id="lead" novalidate>
<label class="hp" for="f-obra">Estado de la obra</label><select id="f-obra" name="obra"><option value="">¿Cómo está la obra?</option><option value="Tengo la solera de hormigón hecha">Tengo la solera de hormigón hecha</option><option value="Necesito la solera / obra civil">Necesito la solera / obra civil</option><option value="Aún buscando terreno o nave">Aún buscando terreno o nave</option></select>
<label class="hp" for="f-tipo">Tipo de solicitud</label><select id="f-tipo" name="tipo"><option value="Presupuesto de pistas">Presupuesto de pistas</option><option value="Consulta general">Consulta general</option><option value="Quiero ser distribuidor">Quiero ser distribuidor</option><option value="Mantenimiento / reposición">Mantenimiento / reposición</option></select>
<label class="hp" for="f-n">Nombre</label><input id="f-n" required name="nombre" placeholder="Nombre y apellidos *" autocomplete="name">
<label class="hp" for="f-e">Club o empresa</label><input id="f-e" name="empresa" placeholder="Club / empresa" autocomplete="organization">
<label class="hp" for="f-m">Email</label><input id="f-m" required type="email" name="email" placeholder="Email *" autocomplete="email">
<label class="hp" for="f-t">Teléfono</label><input id="f-t" required name="telefono" type="tel" placeholder="Teléfono / WhatsApp *" pattern="[0-9 +().-]{6,}" title="Introduce un teléfono válido" autocomplete="tel">
<label class="hp" for="f-p">País</label><select id="f-p" name="pais" required>{po}</select>
<label class="hp" for="f-x">Mensaje</label><textarea id="f-x" name="mensaje" placeholder="Cuéntanos tu proyecto (opcional)"></textarea>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<label class="ck"><input type="checkbox" name="rgpd" required><span>Acepto la <a href="{pg.u('politica-de-privacidad/')}">política de privacidad</a> y que GIMPADEL me contacte sobre esta solicitud.</span></label>
<button class="btn b1 snd" type="submit" id="send"><span>Recibir presupuesto en 24 h</span><svg class="pl" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11.5 21 3l-6.5 18-3-7.5z"/><path d="M11.5 13.5 21 3"/></svg></button>
<div class="msg" id="msg" role="status" aria-live="polite"></div>
{rgpd_capa(pg)}
</form></aside>
</div></div></section>'''

CFG_JS = r"""<script>
(function(){
var TILES=%(tiles)s,FAB=%(fab)s,BUNDLE='%(bundle)s',ENDPOINT='%(endpoint)s',CAD={full:'%(cadfull)s',pro:'%(cadpro)s'};
var $=function(s){return document.querySelector(s)},val=function(n){return document.querySelector('input[name='+n+']:checked')};
var TR=/*TR*/{},ES=0,RV=null,T=function(s){if(ES){if(!RV){RV={};for(var k in TR)RV[TR[k]]=k}return RV[s]||s}return TR[s]||s},D=function(v){return String(v).split(', ').map(function(x){return x.split(' · ').map(T).join(' · ')}).join(', ')};
var qty=1,c3=null,loading=null,viewer=$('#viewer'),groups=[],cur=0;
var XIN=[];(new URLSearchParams(location.search).get('extra')||'').split(',').forEach(function(k){var xq={cubierta:'Cubierta',plataforma:'Plataforma portátil',red:'Logo en la protección de la red',perimetral:'Iluminación LED perimetral',entrada:'Logo en la entrada',bancos:'Bancos personalizados',papeleras:'Papeleras',marcadores:'Marcadores de juego',smart:'SmartPadel (pista domotizable)',protecciones:'Protecciones en las entradas de la pista'}[k];if(xq){var xb=document.querySelector('input[name=extra][value="'+xq+'"]');if(xb)xb.checked=true;else if(XIN.indexOf(xq)<0)XIN.push(xq)}});
var q=new URLSearchParams(location.search).get('modelo');if(q){var r=document.querySelector('input[name=modelo][value="'+q+'"]');if(r)r.checked=true}
var LUX={'200':579,'240':697,'320':788,perimetral:1000};
function tzn(){return val('turf').value==='Bitono'?'#2b7fd6':null}
function light(){var v=$('#ilum').value;if(v==='Sin iluminación')return{lights:false};return{lights:true,lux:LUX[v]||650,lightStyle:(v==='200'?'proyector':v==='perimetral'?'perimetral':'lineal')}}
function brand(){return true}   // la red siempre lleva GIMPADEL + hueco para el logo del cliente
function load(){return loading||(loading=new Promise(function(ok,ko){var s=document.createElement('script');s.src=BUNDLE;s.onload=ok;s.onerror=ko;document.head.appendChild(s)}))}
function start(){if(c3)return Promise.resolve();return load().then(function(){if(c3)return;var o=light();
 c3=GimpadelCourt3D.createConfigurator(viewer,{frame2:f2(),turfTiles:TILES,clientLogo:logoData,cad:CAD,model:val('modelo').value,size:sz(),frame:val('color').dataset.hex,turf:val('turf').dataset.hex,turfZone:tzn(),lights:o.lights,lux:o.lux||650,lightStyle:o.lightStyle||'auto',baculo:$('#baculo').value,branding:brand(),logo:'%(logo)s',benches:eqp().benches,protections:eqp().protections});
 var l=$('#loading');l&&l.remove()}).catch(function(e){$('#loading span').textContent='Tu navegador no admite 3D. Puedes enviar la configuración igualmente.'})}
if('IntersectionObserver'in window)new IntersectionObserver(function(es,o){if(es[0].isIntersecting){start();o.disconnect()}},{rootMargin:'300px'}).observe(viewer);else start();
document.querySelectorAll('[data-view]').forEach(function(b){b.addEventListener('click',function(){c3&&c3.view(b.dataset.view)})});
$('#qm').onclick=function(){qty=Math.max(1,qty-1);upd()};$('#qp').onclick=function(){qty=Math.min(60,qty+1);upd()};
var L='ABCDEFGHIJ';
function read(){return{m:val('modelo').value,z:sz(),c:val('color').value,cx:$('#colx').value,bi:$('#bicolor').checked&&val('modelo').value!=='pro',c2:$('#col2x').value,r:$('#ralx').value.trim(),t:val('turf').value,f:val('cfab').value,il:$('#ilum').value,b:$('#baculo').value,v:val('vidrio').value,u:val('ubic').value,e:val('entr').value,
 x:[].map.call(document.querySelectorAll('input[name=extra]:checked'),function(e){return e.value}),q:qty}}
function setR(n,v){var r=document.querySelector('input[name='+n+'][value="'+v+'"]');if(r)r.checked=true}
function write(g){setR('modelo',g.m);$('#indiv').checked=g.z==='individual';ilSync();$('#col2x').value=g.c2||'#f1f0ea';$('#bicolor').checked=g.bi;setR('color',g.c);$('#colx').value=g.cx||'#2a7f62';$('#colorx').dataset.hex=$('#colx').value;setR('turf',g.t);setR('cfab',g.f||'Sin preferencia');fabSync();setR('vidrio',g.v);setR('entr',g.e);setR('ubic',g.u);$('#ilum').value=g.il;$('#baculo').value=g.b;$('#ralx').value=g.r;
 document.querySelectorAll('input[name=extra]').forEach(function(e){e.checked=g.x.indexOf(e.value)>=0});qty=g.q}
function lab(n,v){var r=document.querySelector('input[name='+n+'][value="'+v+'"]');return r?(r.dataset.label||r.value):v}
function ilT(v,z){var o=document.querySelector('#ilum option[value="'+v+'"]');if(!o)return v;var t=T(o.dataset.t);if(!/W/.test(o.dataset.t))return t;return z==='individual'?(ES?'4 '+'ud':T('4 ud'))+' · '+t.replace(/ · [0-9]+ lx/,''):(ES?'8 '+'ud':T('8 ud'))+' · '+t}
function ilSync(){var ind=sz()==='individual';[].forEach.call(document.querySelectorAll('#ilum option'),function(o){o.textContent=ilT(o.value,sz())});[].forEach.call(document.querySelectorAll('.ilt .ud'),function(u){u.textContent=u.dataset.u?T(ind?'4 ud':'8 ud'):''});[].forEach.call(document.querySelectorAll('.ilt small[data-lx]'),function(m){var t0=m.dataset.t0||(m.dataset.t0=m.textContent);m.textContent=ind&&/lx/.test(m.dataset.lx)?t0.replace(/^[0-9]+ lx · /,''):t0});setR('ilt',$('#ilum').value)}
function night(on){var b=$('#pwr');b.setAttribute('aria-pressed',on);b.querySelector('span').textContent=T(on?'Apagar luces':'Encender luces');start().then(function(){c3&&c3.set(Object.assign({night:on},light()))})}
function ilu(g){return ilT(g.il,g.z)}
function line(g){return [lab('modelo',g.m)+(g.z==='individual'?' '+T('Individual 20 × 6 m'):''),est(g)+(g.bi?' + '+T('malla')+' '+ralOf(g.c2)+' ('+g.c2+')':''),g.t+(g.f&&g.f!=='Sin preferencia'?' · '+g.f:''),ilu(g),g.v,g.u,g.e].concat(g.x.length?[g.x.join(', ')]:[]).join(' · ')}
function est(g){return g.c==='RAL especial'?T('RAL especial')+' '+(g.r||g.cx):g.c}
function bacOf(g){return g.b==='auto'?{pro:'recto',panoramic:'curvo',full:'z'}[g.m]:g.b}
function bacSync(){var v=bacOf({b:$('#baculo').value,m:val('modelo').value});document.querySelectorAll('.bac').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.b===v)})}
function sz(){return $('#indiv').checked?'individual':'doble'}
function f2(){return $('#bicolor').checked&&val('modelo').value!=='pro'?$('#col2x').value:null}
var RAL=[['9016','Blanco tráfico','f1f0ea'],['9010','Blanco puro','f1ece1'],['9005','Negro intenso','0a0a0a'],['9006','Aluminio blanco','a5a8a6'],['9007','Aluminio gris','8f8f8c'],['7016','Gris antracita','383e42'],['7035','Gris luminoso','c5c7c4'],['7037','Gris polvo','7a7b7a'],['7040','Gris ventana','9da3a6'],
 ['5010','Azul genciana','13447c'],['5015','Azul celeste','2874b2'],['5002','Azul ultramar','20214f'],['5012','Azul luminoso','0089b6'],['6018','Verde amarillento','57a639'],['6029','Verde menta','006f3d'],['6005','Verde musgo','0f4336'],['6037','Verde puro','008b29'],
 ['3020','Rojo tráfico','c1121c'],['3000','Rojo vivo','a72920'],['3015','Rosa claro','d8a0a6'],['4003','Violeta erica','c63678'],['4005','Lila azulado','6c4675'],['4008','Violeta señales','924e7d'],['2004','Naranja puro','e25303'],['2003','Naranja pastel','f67828'],
 ['1023','Amarillo tráfico','f0ca00'],['1018','Amarillo zinc','f3e03b'],['8017','Marrón chocolate','45302b']];
function ralOf(h){h=h.replace('#','');var r=parseInt(h.slice(0,2),16),g=parseInt(h.slice(2,4),16),b=parseInt(h.slice(4,6),16),best=null,d=1e9;
 RAL.forEach(function(x){var R=parseInt(x[2].slice(0,2),16),G=parseInt(x[2].slice(2,4),16),B=parseInt(x[2].slice(4,6),16),e=(r-R)*(r-R)*.3+(g-G)*(g-G)*.59+(b-B)*(b-B)*.11;if(e<d){d=e;best=x}});
 return '≈ RAL '+best[0]+' '+best[1]}
function eqp(){var h=function(v){var e=document.querySelector('input[name=extra][value="'+v+'"]');return !!(e&&e.checked)};return{benches:h('Bancos personalizados'),protections:h('Protecciones en las entradas de la pista')}}
function apply3d(){c3&&c3.set(Object.assign({frame2:f2(),model:val('modelo').value,size:sz(),frame:val('color').dataset.hex,turf:val('turf').dataset.hex,turfZone:tzn(),baculo:$('#baculo').value,branding:brand()},light(),eqp()))}
function pist(n){return n+' '+(n===1?'pista':'pistas')}
function render(){var h='';groups.forEach(function(g,i){h+='<button type="button" class="gt" aria-pressed="'+(i===cur)+'" data-g="'+i+'"><span><b>'+T('Configuración')+' '+L[i]+'</b><small>'+pist(g.q)+' · '+lab('modelo',g.m)+(g.z==='individual'?' · '+T('Individual'):'')+'</small></span>'+(groups.length>1?'<span class="gx" data-x="'+i+'" role="button" aria-label="'+T('Eliminar configuración')+' '+L[i]+'">×</span>':'')+'</button>'});
 if(groups.length<L.length)h+='<button type="button" class="ga" id="gadd">+ '+T('Añadir otra configuración')+'</button>';$('#grp').innerHTML=h}
function sel(i){groups[cur]=read();cur=i;write(groups[cur]);upd();apply3d()}
$('#grp').addEventListener('click',function(e){var x=e.target.closest('[data-x]');if(x){e.stopPropagation();var k=+x.dataset.x;groups[cur]=read();groups.splice(k,1);cur=Math.min(cur>k?cur-1:cur,groups.length-1);write(groups[cur]);upd();apply3d();return}
 var b=e.target.closest('[data-g]');if(b){sel(+b.dataset.g);return}
 if(e.target.closest('#gadd')){groups[cur]=read();var g=JSON.parse(JSON.stringify(groups[cur]));g.q=1;groups.push(g);cur=groups.length-1;write(g);upd();apply3d();$('#grp').scrollIntoView({block:'nearest',behavior:'smooth'})}});
$('#sum').addEventListener('click',function(e){var b=e.target.closest('[data-s]');if(b&&groups.length>1)sel(+b.dataset.s)});
function total(){return groups.reduce(function(a,g){return a+g.q},0)}
function flat(g){return{'Modelo':lab('modelo',g.m),'Tamaño':g.z==='individual'?'Individual 20 × 6 m':'Pádel 20 × 10 m','Estructura':est(g)+(g.bi?' + '+T('malla')+' '+ralOf(g.c2)+' ('+g.c2+')':''),'Césped':g.t+(g.f&&g.f!=='Sin preferencia'?' · '+g.f:''),'Iluminación':ilu(g),'Báculo':{recto:'Recto',curvo:'Curvo',z:'En Z'}[bacOf(g)]+(g.b==='auto'?' · Recomendado para el modelo':''),'Vidrio':g.v,'Ubicación':g.u,'Entradas':g.e,'Extras':g.x.join(', ')||'—','Nº de pistas':g.q}}
function sc(){return $('#f-tipo').value!=='Presupuesto de pistas'}
function bl(){return sc()?'Enviar consulta':'Recibir presupuesto en 24 h'}
function mode(){var ct=sc();$('.sum').classList.toggle('sc',ct);var cf=$('.cfg');if(cf)cf.classList.toggle('csc',ct);$('#f-x').placeholder=ct?'Cuéntanos qué necesitas':'Cuéntanos tu proyecto (opcional)';var b=$('#send');if(!b.disabled)b.firstChild.textContent=bl()}
function conf(){var c={'Tipo de solicitud':$('#f-tipo').value};if(sc())return c;if(XIN.length)c['También le interesa']=XIN.join(', ');if(logoData)c['Logo del cliente']=T('Adjunto');if($('#f-obra').value)c['Estado de la obra']=$('#f-obra').value;
 if(groups.length===1)return Object.assign(c,flat(groups[0]));
 var ms=[];groups.forEach(function(g){var m=lab('modelo',g.m);if(ms.indexOf(m)<0)ms.push(m)});c['Modelo']=ms.join(' + ');c['Nº de pistas']=total();
 groups.forEach(function(g,i){c[T('Configuración')+' '+L[i]+' ('+pist(g.q)+')']=line(g)});return c}
function esc2(v){return String(v).replace(/</g,'&lt;')}
function upd(e){if(groups.length)groups[cur]=read();$('#qty').textContent=qty;$('#mname').textContent=val('modelo').dataset.label;$('#colname').textContent=T(val('color').value);$('#turfname').textContent=T(val('turf').value);$('#colname2').textContent=ralOf($('#col2x').value);bacSync();$('#rxr').hidden=val('color').value!=='RAL especial';var pr=val('modelo').value==='pro';$('#bic').hidden=pr;$('#bic').classList.toggle('on',$('#bicolor').checked);
 render();keep();
 if(groups.length===1){var c=flat(groups[0]);$('#sum').innerHTML=Object.keys(c).map(function(k){return'<li><span>'+T(k)+'</span><b>'+esc2(D(c[k]))+'</b></li>'}).join('')}
 else{$('#sum').innerHTML=groups.map(function(g,i){return'<li class="gs'+(i===cur?' on':'')+'" data-s="'+i+'"><b><span>'+T('Configuración')+' '+L[i]+'</span><span>'+pist(g.q)+'</span></b><p>'+esc2(D(line(g)))+'</p></li>'}).join('')+'<li class="tot"><span>'+T('Total')+'</span><span>'+pist(total())+'</span></li>'}
 if(!c3||!e)return;var t=e.target;
 if(t.name==='modelo')c3.set({model:t.value});if(t.id==='indiv')c3.set({size:sz()});if(t.name==='color')c3.set({frame:t.dataset.hex});if(t.id==='bicolor'||t.name==='modelo')c3.set({frame2:f2()});if(t.name==='turf')c3.set({turf:t.dataset.hex,turfZone:tzn()});
 if(t.id==='ilum')c3.set(light());if(t.id==='baculo')c3.set({baculo:t.value});if(t.name==='extra'){c3.set(Object.assign({branding:brand()},eqp()));if(t.checked&&/Bancos|Protecciones/.test(t.value))c3.view('perspectiva')}}
document.querySelectorAll('#steps input,#steps select').forEach(function(i){i.addEventListener('change',upd)});$('#ralx').addEventListener('input',function(){upd()});
document.querySelectorAll('.bac').forEach(function(b){b.onclick=function(){var s=$('#baculo');s.value=b.dataset.b;s.dispatchEvent(new Event('change'))}});
$('#bicolor').addEventListener('change',function(){if(this.checked){var c=$('#col2x');setTimeout(function(){try{c.showPicker?c.showPicker():c.click()}catch(e){c.click()}},60)}});
$('#indiv').addEventListener('change',ilSync);ilSync();
function fabSync(){var a=FAB[val('cfab').value],cur=val('turf');[].forEach.call(document.querySelectorAll('input[name=turf]'),function(i){i.parentNode.hidden=!!a&&a.indexOf(i.value)<0});if(cur&&cur.parentNode.hidden){var f=document.querySelector('input[name=turf][value="Azul"]');f.checked=true;f.dispatchEvent(new Event('change',{bubbles:true}))}}
document.querySelectorAll('input[name=cfab]').forEach(function(i){i.addEventListener('change',fabSync)});fabSync();
$('#pwr').addEventListener('click',function(){var on=this.getAttribute('aria-pressed')!=='true';if($('#ilum').value==='Sin iluminación'&&on){$('#ilum').value='240';$('#ilum').dispatchEvent(new Event('change',{bubbles:true}))}night(on)});
document.querySelectorAll('input[name=ilt]').forEach(function(i){i.addEventListener('change',function(){$('#ilum').value=i.value;$('#ilum').dispatchEvent(new Event('change',{bubbles:true}));night(i.value!=='Sin iluminación');var v=$('#viewer'),r=v.getBoundingClientRect();if(r.bottom<80||r.top>innerHeight-120)v.scrollIntoView({behavior:'smooth',block:'center'})})});
$('#col2x').addEventListener('input',function(){upd();c3&&c3.set({frame2:f2()})});
$('#colx').addEventListener('input',function(){var r=$('#colorx');r.dataset.hex=this.value;if(!r.checked){r.checked=true}upd();c3&&c3.set({frame:this.value})});
var logoData=null;
$('#flogo').addEventListener('change',function(){var f=this.files[0];if(!f)return;if(f.size>8e6){alert(T('El archivo es demasiado grande (máx. 8 MB).'));return}
 var rd=new FileReader();rd.onload=function(){var im=new Image();im.onload=function(){var k=Math.min(1,600/im.width,300/im.height),c=document.createElement('canvas');c.width=Math.max(1,Math.round(im.width*k))||600;c.height=Math.max(1,Math.round(im.height*k))||300;
  c.getContext('2d').drawImage(im,0,0,c.width,c.height);logoData=c.toDataURL('image/png');$('#lgt').textContent=T('Logo cargado')+': '+f.name;$('#lgx').hidden=false;
  start().then(function(){c3&&(c3.set({clientLogo:logoData}),c3.view('jugador'))});upd()};im.src=rd.result};rd.readAsDataURL(f)});
$('#lgx').onclick=function(){logoData=null;$('#flogo').value='';$('#lgt').textContent=T('Sube tu logo y míralo en la red');this.hidden=true;c3&&c3.set({clientLogo:null});upd()};
var SHARE=%(share)s,QS=new URLSearchParams(location.search);
function enc(j){return btoa(unescape(encodeURIComponent(j))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')}
function dec(t){return decodeURIComponent(escape(atob(t.replace(/-/g,'+').replace(/_/g,'/'))))}
function okG(a){return Array.isArray(a)&&a.length>0&&a.length<=L.length&&a.every(function(g){return g&&typeof g.m==='string'&&Array.isArray(g.x)&&g.q>0})}
function restore(){var a=null;try{if(QS.get('c'))a=JSON.parse(dec(QS.get('c')));else if(!QS.get('modelo')&&!QS.get('extra'))a=JSON.parse(localStorage.getItem('gp-cfg')||'null')}catch(e){a=null}return okG(a)?a:null}
function keep(){prepShort();var j=JSON.stringify(groups);try{localStorage.setItem('gp-cfg',j)}catch(e){}if(SHARE&&history.replaceState){var u=new URL(location.href);u.searchParams.delete('modelo');u.searchParams.delete('extra');u.searchParams.set('c',enc(j));history.replaceState(history.state,'',u.pathname+u.search+u.hash)}if(SHARE)document.querySelectorAll('a[href^="https://wa.me/"]').forEach(function(a){a.href=a.href.split('?')[0]+'?text='+encodeURIComponent(waTxt())})}
function waTxt(){var g=groups[cur];return T('Hola, vengo del configurador 3D de GIMPADEL:')+' '+pist(g.q)+' · '+D(line(g))+' · '+shareUrl()}
var SU={j:'',u:''},SUt=0;function prepShort(){clearTimeout(SUt);SUt=setTimeout(function(){var u=new URL(shareUrl()),j=u.search;if(SU.j===j&&SU.u)return;fetch('/api/corto.php',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({u:u.pathname+u.search})}).then(function(r){return r.ok?r.json():null}).then(function(x){if(x&&x.ok&&/^[A-Za-z0-9]{7}$/.test(x.k))SU={j:j,u:location.origin+'/c/'+x.k}}).catch(function(){})},600)}
function getShort(){var u=new URL(shareUrl());if(SU.j===u.search&&SU.u)return Promise.resolve(SU.u);var t=new Promise(function(r){setTimeout(function(){r(u.href)},3000)});return Promise.race([t,fetch('/api/corto.php',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({u:u.pathname+u.search})}).then(function(r){return r.ok?r.json():null}).then(function(x){if(x&&x.ok&&/^[A-Za-z0-9]{7}$/.test(x.k)){SU={j:u.search,u:location.origin+'/c/'+x.k};return SU.u}return u.href}).catch(function(){return u.href})])}
function shortNow(){var u=new URL(shareUrl());return SU.j===u.search&&SU.u?SU.u:u.href}
function shareUrl(){var u=new URL($('#cfg-link').dataset.base,location.href);u.searchParams.set('c',enc(JSON.stringify(groups)));return u.href}
var G0=restore();if(G0){groups=G0;cur=0;write(groups[0]);qty=groups[0].q}else groups=[read()];upd();
$('#cfg-link').addEventListener('click',function(){var b=this,u=shortNow(),ok=function(){b.querySelector('span').textContent=T('Enlace copiado');setTimeout(function(){b.querySelector('span').textContent=T('Copiar enlace de esta configuración')},2500)};
 if(navigator.share&&matchMedia('(pointer:coarse)').matches){navigator.share({title:document.title,url:u}).catch(function(){})}else if(navigator.clipboard){navigator.clipboard.writeText(u).then(ok,function(){prompt('',u)})}else prompt('',u)});
document.querySelectorAll('[data-cfg]').forEach(function(a){a.addEventListener('click',function(){var r=document.querySelector('input[name=modelo][value="'+a.dataset.cfg+'"]');r.checked=true;upd();start().then(function(){c3&&c3.set({model:a.dataset.cfg})})})});
document.querySelectorAll('[data-tipo]').forEach(function(a){a.addEventListener('click',function(){$('#f-tipo').value=a.dataset.tipo;upd();mode()})});
$('#f-tipo').addEventListener('change',mode);
document.querySelectorAll('[data-md]').forEach(function(a){a.addEventListener('click',function(e){var ct=a.dataset.md==='ct',t=$('#f-tipo');if(ct!==sc())t.value=ct?'Consulta general':'Presupuesto de pistas';mode();if(a.tagName==='A'){e.preventDefault();$('.sum').scrollIntoView({behavior:'smooth',block:'start'});setTimeout(function(){$('#f-n').focus({preventScroll:true})},500)}})});
$('#lead').addEventListener('submit',function(e){e.preventDefault();var f=e.target,m=$('#msg'),b=$('#send');if(!f.checkValidity()){f.reportValidity();return}
 m.className='msg';b.disabled=true;b.firstChild.textContent='Enviando…';
 var p=Object.fromEntries(new FormData(f));groups[cur]=read();ES=1;try{p.configuracion=conf()}finally{ES=0}p.imagen=c3&&!sc()?c3.snapshot(1200):null;p.logo=sc()?null:logoData;p.origen=location.origin+location.pathname;p.idioma=document.documentElement.lang||'es';p.utm=Object.fromEntries([].slice.call(new URLSearchParams(location.search)).filter(function(a){return /^(utm_|gclid|fbclid)/.test(a[0])}));
 var demo=location.protocol==='file:';
 (demo?Promise.reject({demo:1}):(sc()?Promise.resolve(''):getShort()).then(function(en){p.enlace=en;return fetch(ENDPOINT,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p)}).then(function(r){return r.json().then(function(j){if(!r.ok||!j.ok)throw j})})}))
 .then(function(){m.className='msg ok';m.textContent='¡Recibido! Un técnico de GIMPADEL te escribirá en menos de 24 h.';b.firstChild.textContent='Solicitud enviada';window.gtag&&gtag('event','generate_lead',{model:p.configuracion['Modelo'],courts:total()})})
 .catch(function(err){b.disabled=false;b.firstChild.textContent=bl();m.className=err&&err.demo?'msg ok':'msg err';
  m.textContent=err&&err.demo?'Modo demo: en el servidor esta solicitud se crea como lead en Odoo CRM con la imagen 3D adjunta.':'No hemos podido enviar la solicitud. Escríbenos a %(email)s o por WhatsApp.'})});
function pex(x){return String(x).replace(/[&<>"]/g,function(c){return'&#'+c.charCodeAt(0)+';'})}
$('#cfg-pdf').addEventListener('click',function(){groups[cur]=read();var su=shortNow();pdf(su.indexOf('/c/')>0?su:null)});
function pdf(su){var w=document.getElementById('pdfs');if(!w){w=document.createElement('div');w.id='pdfs';document.body.appendChild(w)}
 var R=%(renders)s,im=null,u=su||shareUrl(),lg=document.documentElement.lang||'es';try{im=c3&&c3.snapshot(1400,true)}catch(e){}
 var M=groups.map(function(g){return lab('modelo',g.m)}).filter(function(x,k,a){return a.indexOf(x)===k}).join(' + ');
 var h='<div class="pd-top"><div class="pd-h"><img src="%(logowhite)s" alt="GIMPADEL"><span>'+new Date().toLocaleDateString(lg,{day:'numeric',month:'long',year:'numeric'})+'</span></div><span class="pd-eb">'+pex(T('Configurador 3D'))+'</span><h1>'+pex(M)+'</h1><p class="pd-sub">'+pex(T('Tu configuración de pista GIMPADEL'))+'</p></div><div class="pd-img"><img alt="" src="'+(im||R[groups[cur].m]||R.pro)+'"></div><div class="pd-b">';
 if(groups.length===1){var f=flat(groups[0]);h+='<h2>'+pex(T('Tu configuración'))+'</h2><table class="pd-t">';Object.keys(f).forEach(function(k){h+='<tr><th>'+pex(T(k))+'</th><td>'+pex(D(f[k]))+'</td></tr>'});h+='</table>'}
 else{var F=groups.map(flat),K=Object.keys(F[0]);h+='<h2>'+pex(T('Tu configuración'))+' · <b>'+total()+' '+pex(T('pistas'))+'</b></h2><table class="pd-t pd-m"><tr><th></th>'+groups.map(function(g,i){return '<td class="pd-hd">'+pex(T('Configuración')+' '+L[i])+'</td>'}).join('')+'</tr>';K.forEach(function(k){h+='<tr><th>'+pex(T(k))+'</th>'+F.map(function(f){return '<td>'+pex(D(f[k]))+'</td>'}).join('')+'</tr>'});h+='</table>'}
 h+='<div class="pd-u"><b>'+pex(T('Recupera esta configuración en:'))+'</b><a href="'+pex(u)+'">'+pex(su?su.replace(/^https?:\/\/(www\.)?/,''):T('Abrir mi configuración en gimpadel.com'))+' →</a></div></div><div class="pd-f"><div><span class="k">'+pex(T('Hablemos de tu proyecto'))+'</span><p><b>WhatsApp</b> +34 747 74 94 60<br><b>Email</b> %(email)s<br><b>Web</b> www.gimpadel.com</p><small>'+pex(T('Configuración orientativa: un técnico de GIMPADEL revisa cada proyecto y te envía el presupuesto definitivo.'))+'</small></div><div class="pd-s"><img src="%(iso9)s" alt="ISO 9001"><img src="%(iso14)s" alt="ISO 14001"><span>'+pex(T('Fabricación propia en España'))+'</span></div></div>';
 w.innerHTML='<div class="pd-in">'+h+'</div>';var t0=document.title;document.title='GIMPADEL - '+T('Tu configuración de pista GIMPADEL');document.body.classList.add('pdfm');
 var go=function(){var q=w.firstChild;q.style.zoom=1;q.style.width='';q.style.height='auto';var H=268*96/25.4,nat=q.offsetHeight,z=Math.min(1,H/nat);q.style.zoom=z;q.style.height=(H/z)+'px';q.style.width=(100/z)+'%%';window.print()},imgs=[].slice.call(w.querySelectorAll('img')),n=imgs.length;
 window.addEventListener('afterprint',function f(){document.body.classList.remove('pdfm');document.title=t0;window.removeEventListener('afterprint',f)});
 imgs.forEach(function(x){if(x.complete){if(!--n)go()}else{x.onload=x.onerror=function(){if(!--n)go()}}})}
})();
</script>"""

# ------------------------------------------------------------------ PÁGINAS
def page_home():
    pg = Page('')
    title = 'Fabricante de pistas de pádel en España | GIMPADEL'
    desc = 'Fabricante español de pistas de pádel panorámicas: Berilio Pro, Panoramic y Full Panoramic. +1.800 proyectos e intervenciones en 26 países. ISO 9001 y 14001.'
    items = [{'@type': 'ListItem', 'position': i + 1, 'url': f'{SITE}/{loc("pistas/" + m["slug"] + "/")}', 'name': m['nombre']} for i, m in enumerate(MODELOS.values())]
    schema = [{'@context': 'https://schema.org', '@graph': [ORG,
               {'@type': 'WebSite', '@id': SITE + '/#web', 'url': SITE + '/', 'name': 'GIMPADEL', 'inLanguage': LANG, 'publisher': {'@id': SITE + '/#org'}},
               {'@type': 'ItemList', 'name': 'Pistas de pádel GIMPADEL', 'itemListElement': items}]}, faq_ld(FAQ_HOME)]
    hero_pre = f'<link rel="preload" as="image" type="image/avif" fetchpriority="high" imagesrcset="{", ".join(f"{pg.a(f'img/pista-padel-portada-cubierta-interior-{x}.avif')} {x}w" for x in IMG["pista-padel-portada-cubierta-interior"][3])}" imagesizes="108vw">'
    def _num(n):
        m = re.match(r'(\+?)([\d.]+)(.*)', n)
        return f'<b data-n="{m.group(2).replace(".", "")}" data-p="{m.group(1)}" data-s="{esc(m.group(3))}">{n}</b>' if m else f'<b>{n}</b>'
    cif = ''.join(f'<a href="{pg.u(h)}">{_num(n)}<span>{t}</span><small>{d} <i>→</i></small></a>' for (n, t), (d, h) in zip(CIFRAS, CIFRAS_DET))
    cards = ''.join(model_card(pg, k, m) for k, m in MODELOS.items())
    _dest = {p[0]: p for p in PROYECTOS + MUNDO}
    proj = ''.join(f'<a href="{pg.u("plataforma-flotante-pista-padel/") if "flotante" in s else pg.u("proyectos-pistas-padel/")}" class="rv" aria-label="{esc(t)}, {esc(l)}">{picture(pg, s, f"Pistas de pádel GIMPADEL en {t}, {l}", "(max-width:560px) 100vw, (max-width:900px) 50vw, " + ("1000px" if i == 0 else "320px"))}<div class="tx"><h3>{esc(t)}</h3><p>{esc(l)} · {esc(d)}</p></div></a>' for i, (s, t, l, d) in enumerate(_dest[k] for k in PROY_HOME))
    clubs = ''.join(f'<span>{esc(c)}</span>' for c in CLUBES)
    pais = ''.join(f'<li><button type="button" data-c="{esc(x)}" aria-pressed="false" title="{esc(x)}"><svg aria-hidden="true"><use href="#f-{BANDERA[x]}"/></svg><span class="hp">{esc(x)}</span></button></li>' for x in PAISES)
    def _mq_row(items, rev=False):
        one = ''.join(items)
        return f'<div class="tr{" r" if rev else ""}"><div class="it">{one}</div><div class="it" aria-hidden="true">{one}</div></div>'
    _wm = lambda i, t: f'<span class="wm w{i % 4}">{esc(t)}</span>'
    _logos = CESPED + TECNO
    fila1 = [f'<img class="cl" src="{pg.a(f"img/clientes/{sl}.webp")}" alt="{esc(n)}" title="{esc(n)}" width="{round(w * 34 / h)}" height="34"{' style="height:44px"' if sl == 'bamvolea' else ''} loading="lazy">' for sl, n, w, h in CLIENTES_LOGO]
    fila1.insert(0, '<span class="mql"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/></svg>Clubes y proyectos que confían en GIMPADEL</span>')
    _conlogo = {n for _, n, _, _ in CLIENTES_LOGO}
    fila2 = [_wm(i, c) for i, c in enumerate(CLUBES) if c not in _conlogo]
    for i, (sl, t, l, d) in enumerate(PROYECTOS):
        fila2.append(_wm(i + len(fila2), t))
    _cl = {x[0]: x for x in CLIENTES_LOGO + [('ac-padel', 'AC Padel', 636, 55), ('padel-prix', 'Padel Prix', 345, 80), ('nexus-padel', 'Nexus Pádel', 320, 100), ('az-padel', 'AZ Padel', 835, 80)]}
    _hl = {'bamvolea': 44, 'padelta': 24, 'ac-padel': 22, 'gofit': 32, 'tennispark-de-oude-eik': 36, 'padel-prix': 30, 'nexus-padel': 40, 'az-padel': 18}   # alto óptico de cada logo
    _lg_home = ''.join(f'<img src="{pg.a(f"img/clientes/{sl}.webp")}" alt="{esc(_cl[sl][1])}" title="{esc(_cl[sl][1])}" width="{round(_cl[sl][2] * _hl.get(sl, 34) / _cl[sl][3])}" height="{_hl.get(sl, 34)}" style="height:{_hl.get(sl, 34)}px" loading="lazy">' for sl in LOGOS_HOME)
    mq = (f'<div class="cls"><p class="mql"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/></svg>Clubes y proyectos que confían en GIMPADEL</p>'
          f'<div class="cls-g">{_lg_home}</div></div>')   # bloque estático con 7 logos fijos (petición del cliente)
    pilares = [('Producción propia', 'Al disponer de nuestras propias instalaciones de fabricación garantizamos los mejores plazos de entrega para cualquier proyecto, por complejo que sea.'),
               ('Envíos internacionales', 'Enviamos pistas a todo el mundo. Nuestro equipo de logística te acompaña durante todo el proceso.'),
               ('Personalización total', 'Elige la estructura, cualquier color RAL, la iluminación, el césped o el tipo de vidrio y nosotros lo hacemos posible.'),
               ('Instalación', 'Nuestro equipo de instaladores experimentados se desplaza a cualquier parte del mundo para montar tus pistas.'),
               ('Innovación', 'Incorporamos los últimos avances tecnológicos en todos nuestros procesos de diseño y fabricación.'),
               ('Mantenimiento', 'Ofrecemos mantenimiento de todas nuestras pistas para que sigan como el primer día.')]
    PIL_IC = ['<path d="M3 21V10l5 3v-3l5 3V6h5v15M2 21h20M15.5 9.5h0"/>',
              '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 3.8 5.5 3.8 9s-1.2 6.5-3.8 9c-2.6-2.5-3.8-5.5-3.8-9S9.4 5.5 12 3z"/>',
              '<path d="M12 3s6 6.5 6 10.5a6 6 0 0 1-12 0C6 9.5 12 3 12 3z"/><path d="M9.5 14a2.5 2.5 0 0 0 2.5 2.5"/>',
              '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18v3h3l6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/>',
              '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0 0 12 3z"/>',
              '<path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>']
    pil = ''.join(f'<div><h3><span class="pi"><svg viewBox="0 0 24 24" aria-hidden="true">{PIL_IC[i]}</svg></span>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(pilares))
    body = f'''{header(pg)}
<script>if(/[?&]modelo=/.test(location.search))location.replace('{pg.u(CFG_KEY)}'+location.search)</script>
<main id="main">
<section class="hero h3" aria-labelledby="h1">
{hero3d(pg)}
<div class="w">
<span class="eb" style="color:#9fd8f3">{EMPRESA['eslogan']}</span>
<h1 id="h1">Fabricante de pistas de pádel <em>para clubes de primera</em></h1>
<p class="sub">Diseñamos, fabricamos e instalamos pistas de pádel extraordinarias en cualquier parte del mundo. Producción propia en España, cualquier color RAL y un único partner desde el proyecto hasta el mantenimiento.</p>
<div class="ctas"><a class="btn b2" href="{pg.u('#configurador')}">Diseña tu pista en 3D →</a><a class="btn b3" href="#modelos">Ver modelos</a></div>
</div>
</section>
<script>(function(){{var h=document.querySelector('.hero.h3');if(!h)return;var v=1,r=0,sy=scrollY;
if(!matchMedia('(min-width:769px) and (pointer:fine)').matches){{var M=[].map.call(h.querySelectorAll('.h3l'),function(e,i){{return [e,[.55,.58,.58,.6,.62][i],[.25,.25,.25,.24,.24][i]]}}),w=h.querySelector('.w'),t0=performance.now(),gx=0,gy=0;
function fm(t){{var s=(t-t0)/1e3,ax=Math.sin(s*.45)*7+gx,ay=Math.cos(s*.33)*5+gy,z=(1.06+Math.sin(s*.21)*.03).toFixed(4),hh=h.offsetHeight,y=Math.min(sy,hh);
for(var i=0;i<M.length;i++){{var m=M[i];m[0].style.transform='translate3d('+(ax*m[1]).toFixed(2)+'px,'+(ay*m[1]+y*m[2]).toFixed(2)+'px,0) scale('+z+')'}}
w.style.transform='translate3d(0,'+(-y*.18).toFixed(1)+'px,0)';w.style.opacity=(1-y/hh*1.1).toFixed(3);r=v?requestAnimationFrame(fm):0}}
addEventListener('scroll',function(){{sy=scrollY}},{{passive:true}});
addEventListener('deviceorientation',function(e){{if(e.gamma==null)return;gx=Math.max(-20,Math.min(20,e.gamma))*.35;gy=Math.max(-20,Math.min(20,e.beta-45))*.25}},{{passive:true}});
new IntersectionObserver(function(e){{v=e[0].isIntersecting;if(v&&!r)r=requestAnimationFrame(fm)}}).observe(h);return}}
var L=[].map.call(h.querySelectorAll('.h3l'),function(e){{return [e,+e.dataset.d]}}),tx=0,ty=0,x=0,y=0,px=-1e5,py=-1e5;
function f(t){{x+=(tx-x)*.07;y+=(ty-y)*.07;for(var i=0;i<L.length;i++){{var d=L[i][1],e=L[i][0];e.style.transform='translate3d('+(-x*28*d).toFixed(2)+'px,'+(-y*16*d-sy*.12*Math.abs(d)).toFixed(2)+'px,0)'}}
r=(v&&(Math.abs(tx-x)>.001||Math.abs(ty-y)>.001))?requestAnimationFrame(f):0}}
function g(){{if(!r&&v)r=requestAnimationFrame(f)}}
h.addEventListener('pointermove',function(e){{var q=h.getBoundingClientRect();px=e.clientX;py=e.clientY;px=e.clientX;py=e.clientY;tx=(e.clientX-q.left)/q.width*2-1;ty=(e.clientY-q.top)/q.height*2-1;g()}},{{passive:true}});
h.addEventListener('pointerleave',function(){{tx=ty=0;px=py=-1e5;px=py=-1e5;g()}},{{passive:true}});
addEventListener('scroll',function(){{sy=scrollY;g()}},{{passive:true}});
new IntersectionObserver(function(e){{v=e[0].isIntersecting;g()}}).observe(h);addEventListener('load',function(){{setTimeout(g,600)}})}})();</script>

<section class="dark" style="padding:0" aria-label="GIMPADEL en cifras"><div class="w"><div class="cif">{cif}</div></div></section>


<section id="modelos" class="soft" aria-labelledby="mod-t">
<div class="w">
<span class="eb">Modelos de pistas GIMPADEL</span>
<h2 id="mod-t">Pistas <em>totalmente</em> configurables</h2>
<p class="lead">Tres modelos sobre la misma ingeniería Berilio. Uno de nuestros mayores puntos fuertes es la flexibilidad para adaptar el catálogo a los requisitos de cada proyecto.</p>
<div class="g3" style="margin-top:36px">{cards}</div>
<p class="mcc">Los tres modelos: medidas reglamentarias 20 × 10 m · vidrio de 10 mm, 12 mm, laminado 6+6 mm o Acoustic · cualquier color RAL</p>
</div></section>

{configurador(pg)}

<section id="empresa" aria-labelledby="emp-t">
<div class="w g2">
<div><span class="eb">Quiénes somos</span>
<h2 id="emp-t">Un único partner <em>en todo el proceso</em></h2>
<p class="lead">Desde la conceptualización, el diseño y la creación de prototipos hasta la fabricación, la instalación y el mantenimiento. Sin intermediarios: tratas con quien diseña, suelda, pinta y monta tu pista.</p>
<div class="pill rv">{pil}</div>
<p style="margin-top:24px"><a class="btn b1" href="{pg.u('quienes-somos/')}">Conoce nuestra historia →</a></p></div>
<div class="ph rv vfab" style="aspect-ratio:3/4"><button class="vplay" type="button" data-yt="DXo9iw3jCbQ" aria-label="Ver el vídeo: así fabricamos nuestras pistas de pádel">{picture(pg, 'fabrica-detalle', 'Detalle de fabricación de una pista de pádel GIMPADEL', '(max-width:960px) 100vw, 600px')}<span class="vpi"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></span><span class="vpt"><b>Así fabricamos tus pistas</b>Vídeo · Fábrica GIMPADEL</span></button></div>
</div></section>

<div class="pt pmq" aria-label="Partners oficiales"><div class="mqv"><div class="tr">{''.join(f'<div class="it"{"" if k == 0 else " aria-hidden=\"true\""}><span class="l"><svg class="pic" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 20h18M5 20c0-4 1-7 2-9M9 20c0-5 .5-9 1.5-12M13 20c0-4 1-8 3-11M17 20c0-3 .7-6 2-8"/></svg>Distribuidores oficiales de césped</span><span class="hc">{"".join(partner(pg, x) for x in CESPED)}</span><span class="l"><svg class="pic" viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="6" width="12" height="12" rx="2"/><path d="M10 10h4v4h-4zM9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/></svg>Partner tecnológico oficial</span><span class="ht">{"".join(partner(pg, x) for x in TECNO)}</span></div>' for k in range(4))}</div></div></div>

{home_soluciones(pg)}
<section id="proyectos" aria-labelledby="pro-t">
<div class="w">
<span class="eb">Proyectos en todo el mundo</span>
<h2 id="pro-t">Clubes que juegan en primera, <em>en 26 países</em></h2>
<p class="lead">Fabricamos en España y enviamos e instalamos en cualquier país: de un circuito de MotoGP a una pista flotante en un lago de los Alpes, de Suiza a Kenia o Australia. Nuestro equipo de logística y montaje se encarga de todo.</p>
<div class="pj pj5">{proj}<a class="pjv rv" href="{pg.u('proyectos-pistas-padel/')}">{picture(pg, 'proyecto-requiao-portugal', '', '320px')}<span class="pjv-k">{len({x[1] for x in PROYECTOS + MUNDO})} proyectos · 26 países</span><strong>Descubre todos nuestros proyectos</strong><span class="pjv-b">Ver proyectos <i aria-hidden="true">→</i></span></a></div>
<div id="internacional" class="int">
<div class="mpw">
<div class="mpa" id="mapa" role="group" aria-label="Mapa interactivo de países con pistas GIMPADEL" data-base="{pg.a('mapa/')}" data-info='{esc(json.dumps(MAPA_INFO, ensure_ascii=False))}' data-names='{esc(json.dumps({k: k for k in MAPA_PTS}, ensure_ascii=False))}'>
<div class="mpe" data-f="europa.svg" data-pts='{esc(json.dumps(MAPA_PTS, ensure_ascii=False))}'></div>
<div class="mpi"><div class="mpx" data-f="america.svg" data-c="Estados Unidos"><span>América</span></div><div class="mpx" data-f="oriente-medio.svg" data-c="Arabia Saudí"><span>Oriente Medio</span></div><div class="mpx" data-f="kenia.svg" data-c="Kenia"><span>Kenia</span></div><div class="mpx" data-f="asia-pacifico.svg" data-c="Australia"><span>Asia-Pacífico</span></div></div>
</div>
<div><p class="mpn"><b>+20</b><span>países con pistas<br>GIMPADEL instaladas</span></p>
<svg width="0" height="0" style="position:absolute;overflow:hidden" aria-hidden="true">{BANDERAS_SVG}</svg><ul class="pai fl" aria-label="Algunos países con pistas GIMPADEL">{pais}</ul>
<div class="mpd" id="mpd" aria-live="polite"></div></div>
</div>
</div>
{mq}
</div></section>


{MAPA_JS}


<section id="distribuidores" class="dsw" aria-labelledby="dis-t">
<div class="w dsg">
<div class="dsh"><span class="eb">Red de distribución</span><h2 id="dis-t">¿Quieres distribuir <em>nuestras pistas?</em></h2>
<p class="lead">Buscamos profesionales para crecer juntos en nuevos mercados. Te damos producto diferencial, formación y apoyo comercial para una relación en la que ganamos todos.</p>
<div class="ctas" style="margin-top:28px"><a class="btn b2" href="#configurador" data-tipo="Quiero ser distribuidor">Quiero ser distribuidor</a><a class="btn b3" href="https://wa.me/{EMPRESA['tel_link']}?text={esc('Hola, me interesa ser distribuidor de GIMPADEL')}" target="_blank" rel="noopener">Hablar por WhatsApp</a></div></div>
<ul class="dsl"><li class="dsc"><span class="dsn">01</span><svg viewBox="0 0 48 48" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 40V18l12-8v8l12-8v8l12-8v30z"/><path d="M14 40v-8h8v8M30 28h6"/></svg><h3>Formación en fábrica</h3><p>Visitas a nuestra planta de León y formación continua de producto e instalación.</p></li><li class="dsc"><span class="dsn">02</span><svg viewBox="0 0 48 48" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="6" width="30" height="36" rx="3"/><path d="M16 16h16M16 23h16M16 30h10"/></svg><h3>Información técnica</h3><p>Fichas, planos, certificados y documentación para presentar cada proyecto.</p></li><li class="dsc"><span class="dsn">03</span><svg viewBox="0 0 48 48" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 36l10-12 8 7 14-17"/><path d="M32 14h8v8"/></svg><h3>Argumentarios de venta</h3><p>Material comercial y apoyo de nuestro equipo para cerrar operaciones.</p></li><li class="dsc"><span class="dsn">04</span><svg viewBox="0 0 48 48" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="24" cy="24" r="17"/><path d="M30 17.5a8 8 0 1 0 0 13M14 21.5h12M14 26.5h12"/></svg><h3>Precios competitivos</h3><p>Productos diferenciales, fabricados en España, con margen para tu red.</p></li></ul>
</div></section>

<section aria-labelledby="faq-t" class="fqs"><div class="w fqg">
<div class="fqh"><span class="eb">Preguntas frecuentes</span><h2 id="faq-t">Antes de construir <em>tu pista</em></h2>
<p>¿Otra duda? <a href="https://wa.me/{EMPRESA['tel_link']}" rel="noopener">Escríbenos por WhatsApp →</a></p></div>
<div class="fql">{faq_html(FAQ_HOME[:5])}<details class="fqm"><summary>Ver {len(FAQ_HOME) - 5} preguntas más</summary>{faq_html(FAQ_HOME[5:])}</details></div>
</div></section>

<div class="cta"><div class="ctab">{picture(pg, 'proyecto-olama-leon', '', '100vw')}</div><div class="w"><div><span class="eb">Bamvolea, León · Pistas GIMPADEL</span><h2>¿Tienes un proyecto de pádel? <em>Hablemos.</em></h2></div><div class="ctas" style="margin:0"><a class="btn b2" href="{pg.u('#configurador')}">Diseña tu pista en 3D →</a><a class="btn b3" href="{pg.u('contacto/')}">Contactar</a></div></div></div>
</main>
{footer(pg)}
{BASE_JS}
{cfg_js(pg)}
</body></html>'''
    return pg, head(pg, title, desc, schema, extra=hero_pre) + body

def cfg_js(pg):
    return CFG_JS % {'share': 'true' if pg.key == CFG_KEY else 'false', 'logo': LOGO_RED, 'bundle': pg.a('js/configurador3d.bundle.js') + '?v=' + __import__('hashlib').md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'assets', 'js', 'configurador3d.bundle.js'), 'rb').read()).hexdigest()[:8], 'endpoint': '/api/odoo-lead.php', 'email': EMPRESA['email'], 'cadfull': pg.a('models/berilio-full-panoramic.glb'), 'cadpro': pg.a('models/berilio-pro.glb'), 'renders': json.dumps({k: pg.a(f'img/card-berilio-{v}-1200.webp') for k, v in [('pro', 'pro'), ('panoramic', 'panoramic'), ('full', 'full-panoramic')]}), 'logodark': pg.a('brand/gimpadel-logo-horizontal.svg'), 'logowhite': pg.a('brand/gimpadel-logo-horizontal-blanco.svg'), 'iso9': pg.a('brand/adok-iso-9001.png'), 'iso14': pg.a('brand/adok-iso-14001.png'), 'lang': LANG, 'tiles': json.dumps({h: pg.a('img/cesped/' + CES_TILE[n] + '.jpg') for n, h in COL_CES if n in CES_TILE}), 'fab': json.dumps(CES_FAB, ensure_ascii=False)}

def page_configurador():
    pg = Page(CFG_KEY)
    title = 'Configurador 3D de pistas de pádel: diseña tu pista | GIMPADEL'
    desc = 'Diseña tu pista de pádel en 3D: modelo Berilio, color RAL de la estructura, césped, vidrio e iluminación. Recibe un presupuesto cerrado del fabricante en 24 horas.'
    cfg = configurador(pg).replace('<h2 id="cfg-t">Diseña tu pista <em>en 3D</em></h2>', '<h1 id="cfg-t">Configurador 3D <em>de pistas de pádel</em></h1>', 1)
    cfg = cfg.replace('<span class="eb">Configurador 3D</span>', f'<nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span>Configurador 3D</nav><span class="eb">Configurador 3D</span>', 1)
    body = f"""{header(pg, 'configurador', solid=True)}
<main id="main" class="cfgp">
{cfg}
</main>
{footer(pg)}
{BASE_JS}
{cfg_js(pg)}
</body></html>"""
    app = {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': 'Configurador 3D de pistas de pádel GIMPADEL', 'url': pg.canonical, 'inLanguage': LANG,
           'applicationCategory': 'DesignApplication', 'operatingSystem': 'Web', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'}, 'publisher': {'@id': SITE + '/#org'}}
    schema = [app, crumbs_ld(pg, [('Inicio', ''), ('Configurador 3D', pg.path)])]
    return pg, head(pg, title, desc, schema) + body

FICHA_CSS = """
.fic{display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:center}
.fic .fpv{position:relative;border-radius:18px;overflow:hidden;box-shadow:0 30px 70px rgba(10,10,11,.16);transform:rotate(-1.5deg);margin:6px 0 26px;background:#fff}
.cfm form[hidden]{display:none}.fic .fpv span{position:absolute;bottom:14px;right:14px;background:var(--k);color:#fff;font-size:.72rem;font-weight:700;letter-spacing:.06em;padding:.35rem .7rem;border-radius:999px}
.fic ul{list-style:none;padding:0;margin:18px 0 0;display:grid;gap:8px}.fic li{display:flex;gap:10px;align-items:baseline}.fic li:before{content:'';flex:none;width:8px;height:8px;border-radius:50%%;background:var(--cyan);transform:translateY(-1px)}
.fic .fmeta{margin-top:16px;font-size:.85rem;color:var(--mut)}
.fdl{display:none}.fdl.on{display:block}.fdl p{margin:0 0 14px}.flg{display:flex;flex-wrap:wrap;gap:8px}
.flg a{display:inline-flex;align-items:center;gap:6px;padding:.55rem 1rem;border:1px solid var(--line);border-radius:999px;font-weight:600;font-size:.88rem;transition:all .2s}
.flg a:hover,.flg a.cur{background:var(--k);border-color:var(--k);color:#fff}
.mat td{font-variant-numeric:tabular-nums}
@media(max-width:900px){.fic{grid-template-columns:1fr;gap:20px}.fic .fpv{transform:none}}
"""
CSS += FICHA_CSS

FICHA_JS = r"""<script>
(function(){var f=document.getElementById('ff');if(!f)return;var m=document.getElementById('fmsg'),b=document.getElementById('fsend'),lb=b.textContent,dl=document.getElementById('fdl'),M=f.dataset.modelo,K='gp_ficha';
var demo=location.protocol==='file:';
var sl=document.getElementById('f2-l'),hl=document.documentElement.lang;if(sl&&sl.querySelector('option[value="'+hl+'"]'))sl.value=hl;
function pase(){try{var p=JSON.parse(localStorage.getItem(K)||'null');return p&&p.exp*1000>Date.now()?p.pase:null}catch(e){return null}}
function url(l,p){return '/api/ficha.php?f='+M+'-'+l+'&p='+p}
function show(p,l){f.hidden=true;dl.classList.add('on');dl.querySelectorAll('a[data-l]').forEach(function(a){a.href=demo?'#ficha':url(a.dataset.l,p);a.classList.toggle('cur',a.dataset.l===l)})}
var p0=pase();if(p0)show(p0,'');
f.addEventListener('submit',function(e){e.preventDefault();if(!f.checkValidity()){f.reportValidity();return}
m.className='msg';b.disabled=true;b.textContent='Preparando la descarga…';
var d=Object.fromEntries(new FormData(f));d.modelo=M;d.origen=location.href;d.utm=Object.fromEntries(new URLSearchParams(location.search));
(demo?Promise.reject({demo:1}):fetch('/api/ficha.php',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(function(r){return r.json().then(function(j){if(!r.ok||!j.ok)throw j;return j})}))
.then(function(j){try{localStorage.setItem(K,JSON.stringify({pase:j.pase,exp:j.exp}))}catch(e){}show(j.pase,d.lengua);location.href=j.url;window.gtag&&gtag('event','generate_lead',{form:'ficha_tecnica',modelo:M})})
.catch(function(err){b.disabled=false;b.textContent=lb;
if(err&&err.demo){m.className='msg ok';m.textContent='Modo demo: en el servidor se crea un lead en Odoo con la etiqueta «Descarga ficha técnica» y se descarga el PDF al momento.';return}
m.className='msg err';m.textContent=(err&&err.error)||'No hemos podido preparar la descarga. Escríbenos a sales@gimpadel.com o por WhatsApp.'})})})();
</script>"""

def ficha_block(pg, key, m, dark=False, li=None, meta='PDF · 5 páginas · menos de 2 MB', cfg=None):
    po = '<option value="" disabled selected>Selecciona tu país</option>' + ''.join(f'<option value="{c}">{n}</option>' for c, n in CON_PAISES if c) + '<option value="XX">Otro país</option>'
    lo = ''.join(f'<option value="{c}">{n}</option>' for c, n in FICHA_LENGUAS)
    lk = ''.join(f'<a data-l="{c}" href="#ficha" download>{c.upper()} · {n}</a>' for c, n in FICHA_LENGUAS)
    return f"""<section id="ficha" class="{'dark' if dark else 'soft'}" aria-labelledby="fic-t"><div class="w fic">
<div><span class="eb">Descarga gratuita</span><h2 id="fic-t">Ficha técnica de la {m['nombre']} <em>en PDF</em></h2>
<div class="fpv">{picture(pg, 'ficha-' + m['slug'], f'Portada de la ficha técnica en PDF de la pista de pádel {m["nombre"]}', '(max-width:900px) 100vw, 560px')}<span>PDF</span></div>
<ul>{''.join(f'<li>{x}</li>' for x in (li or ['Especificaciones y lista de materiales de la estructura', 'Valoración técnica: solidez, estética, rebotes y ritmo de juego', 'Proyectos realizados con este modelo', 'Disponible en español, inglés, francés, alemán, italiano y portugués']))}</ul>
<p class="fmeta">{meta}</p></div>
<div class="cfm"><h3 style="font-size:1.35rem;margin-bottom:6px">Recíbela al momento</h3><p class="sm2" style="margin-bottom:18px;white-space:normal">Déjanos tus datos y la descarga empieza en el acto. Los campos con * son obligatorios.</p>
<form id="ff" data-modelo="{m['slug']}" novalidate>
<div><label class="l" for="f2-n">Nombre *</label><input id="f2-n" name="nombre" required autocomplete="name"></div>
<div><label class="l" for="f2-e">Club o empresa</label><input id="f2-e" name="empresa" autocomplete="organization"></div>
<div><label class="l" for="f2-m">Email *</label><input id="f2-m" name="email" type="email" required autocomplete="email"></div>
<div><label class="l" for="f2-t">Teléfono / WhatsApp</label><input id="f2-t" name="telefono" type="tel" autocomplete="tel"></div>
<div><label class="l" for="f2-p">País *</label><select id="f2-p" name="pais" required>{po}</select></div>
<div><label class="l" for="f2-l">Idioma de la ficha</label><select id="f2-l" name="lengua">{lo}</select></div>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<label class="ck full"><input type="checkbox" name="rgpd" value="1" required><span>He leído y acepto la <a href="{pg.u('politica-de-privacidad/')}">política de privacidad</a>.</span></label>
<label class="ck full"><input type="checkbox" name="contactar" value="1"><span>Quiero que GIMPADEL me contacte sobre mi proyecto (opcional).</span></label>
<button class="btn b1 full" type="submit" id="fsend">Descargar ficha técnica (PDF)</button>
<div class="msg full" id="fmsg" role="status" aria-live="polite"></div>
</form>
<div class="fdl" id="fdl"><p><b>¡Listo! Tu descarga ha comenzado.</b><br>Puedes volver a descargarla en cualquier idioma:</p><div class="flg">{lk}</div>
<p class="sm2" style="margin-top:16px;white-space:normal">{cfg or f'¿Quieres el precio con tu configuración? <a href="{pg.u("?modelo=" + key + "#configurador")}">Diséñala en 3D</a> y te enviamos presupuesto.'}</p></div>
</div>
</div></section>"""

MAPA_JS = r"""<script>
(function(){var m=document.getElementById('mapa');if(!m)return;var B=m.dataset.base,D=document.getElementById('mpd'),E=m.querySelector('.mpe'),P=JSON.parse(E.dataset.pts),I=JSON.parse(m.dataset.info),N=JSON.parse(m.dataset.names||'{}'),ns='http://www.w3.org/2000/svg',cur='';
function marks(svg){Object.keys(P).forEach(function(c){var g=document.createElementNS(ns,'g');g.setAttribute('class','mk'+(c===cur?' on':''));g.setAttribute('data-c',c);g.setAttribute('transform','translate('+P[c][0]+' '+P[c][1]+')');
var a=document.createElementNS(ns,'circle');a.setAttribute('class','mk1');a.setAttribute('r','16');var b=document.createElementNS(ns,'circle');b.setAttribute('class','mk2');b.setAttribute('r','6');g.appendChild(a);g.appendChild(b);svg.appendChild(g)})}
function load(){m.querySelectorAll('[data-f]').forEach(function(el){fetch(B+el.dataset.f).then(function(r){return r.text()}).then(function(t){el.insertAdjacentHTML('afterbegin',t);var s=el.querySelector('svg');if(el===E)marks(s);sel(cur)})})}
function sel(c){cur=c;m.querySelectorAll('[data-c]').forEach(function(e){e.classList.toggle('on',e.getAttribute('data-c')===c)});m.querySelectorAll('.mpx').forEach(function(x){x.classList.toggle('on',x.getAttribute('data-c')===c||!!x.querySelector('[data-c="'+c+'"]'))});
document.querySelectorAll('.pai button').forEach(function(b){var on=b.dataset.c===c;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
D.textContent='';var t=document.createElement('b');t.textContent=N[c]||c;var d=document.createElement('span');d.textContent=I[c]||'Pistas GIMPADEL instaladas y en juego.';D.appendChild(t);D.appendChild(d)}
function pick(e){var t=e.target.closest('[data-c]');if(t)sel(t.getAttribute('data-c'))}
m.addEventListener('mouseover',pick);m.addEventListener('click',pick);
document.querySelectorAll('.pai button').forEach(function(b){b.addEventListener('mouseenter',function(){sel(b.dataset.c)});b.addEventListener('click',function(){sel(b.dataset.c)})});
if('IntersectionObserver' in window){var o=new IntersectionObserver(function(e){if(e[0].isIntersecting){o.disconnect();load()}},{rootMargin:'300px'});o.observe(m)}else load();
sel('España')})();
</script>"""

def premios_section(pg):
    return f'''<section id="premios" class="pre" aria-labelledby="pre-t"><div class="w prg">
<div><span class="eb">Reconocimientos</span><h2 id="pre-t">Premiados <em>en casa y fuera</em></h2>
<p class="prm"><a href="{pg.u('blog-pistas-de-padel/premios-gimpadel-padelcyl-fele/')}">Leer la noticia →</a></p></div>
<ul class="prl">
<li><span class="prx">{picture(pg, 'premio-padelcyl-mencion-especial', 'Trofeo de la Gala Padelcyl 2026: Mención Especial 2025 a GIMPADEL', '40px')}</span><div><b>Mención Especial 2025</b><span>Federación de Pádel de Castilla y León</span></div></li>
<li><span class="prx"><img src="{pg.a('img/premio-fele-empresas-de-leon.webp')}" alt="FELE Empresas de León" width="81" height="52" loading="lazy"></span><div><b>Mención Especial Sector Servicios</b><span>FELE · Empresas de León</span></div></li>
<li><span class="prx"><img src="{pg.a('img/premio-italian-padel-awards.webp')}" alt="Italian Padel Awards" width="84" height="22" loading="lazy"></span><div><b>Best Padel Club in Italy</b><span>Italian Padel Awards · Padel Arena Perugia, 9 pistas Berilio Full Panoramic</span></div></li>
</ul></div></section>
'''

FX_PROY = {   # carrusel de fotos reales en cada página de modelo (clasificado por la estructura visible en la foto; confirmar con GIMPADEL)
    'pro': ['proyecto-sport-house-baroni', 'proyecto-padelta-puls5', 'proyecto-padelta-milandia', 'proyecto-colors-play-district', 'proyecto-padelcity-alemania', 'proyecto-roza-rossa-estepona'],
    'panoramic': ['proyecto-milano-urban-padel', 'mundo-tonido-paises-bajos', 'proyecto-padelino-suiza', 'proyecto-padelta-thun', 'proyecto-club-vg-bruselas', 'proyecto-padel-club-switzerland'],
    'full': ['proyecto-padel-arena-perugia', 'proyecto-olama-leon', 'proyecto-medina-sport-center', 'proyecto-arosa-lago-flotante', 'proyecto-misano-world-circuit', 'proyecto-padelite-burgos']}
def fotos_modelo(pg, key, nombre):
    info = {sl: (n, l) for sl, n, l, _ in PROYECTOS + MUNDO}
    it = ''.join(f'<figure class="fmc-i">{picture(pg, sl, f"Pista {nombre} de GIMPADEL en {info[sl][0]} ({info[sl][1]})", "(max-width:700px) 44vw, (max-width:1000px) 31vw, 300px")}</figure>' for sl in FX_PROY[key])
    return f'''<section id="fotos" class="fmc" aria-label="Fotos reales de la {nombre}"><div class="w"><div class="fmc-h"><div><h2>La {nombre}, <em>en clubes de verdad</em></h2></div>
<div class="fmc-n"><button type="button" class="fmc-b" data-d="-1" aria-label="Foto anterior">←</button><button type="button" class="fmc-b" data-d="1" aria-label="Foto siguiente">→</button></div></div>
<div class="fmc-t" tabindex="0">{it}</div></div></section>
<script>document.querySelectorAll('.fmc').forEach(function(c){{var t=c.querySelector('.fmc-t');c.querySelectorAll('.fmc-b').forEach(function(b){{b.onclick=function(){{var f=t.querySelector('.fmc-i');t.scrollBy({{left:(+b.dataset.d)*(f.offsetWidth+16),behavior:'smooth'}})}}}})}})</script>'''

_IK = [('Medidas', '20 × 10 m', '<path d="M3 8h18v8H3z"/><path d="M7 8v3M11 8v4M15 8v3M19 8v4"/>'),
       ('Vidrio', '10 o 12 mm', '<path d="M6 3h12v18H6z"/><path d="M9 7l3-3M9 12l6-6"/>'),
       ('Color', 'Cualquier RAL', '<path d="M12 3a9 9 0 1 0 0 18c1.2 0 1.6-1 1-2-.7-1.1 0-2.5 1.4-2.5H17a4 4 0 0 0 4-4C21 7 17 3 12 3z"/><circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7" r="1"/><circle cx="15" cy="7.5" r="1"/>'),
       ('Fabricación', 'España', '<path d="M3 21V10l6 4V10l6 4V6h6v15z"/><path d="M7 17h2M12 17h2M17 17h2"/>')]
MH_IK = ''.join(f'<li><svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg><span><small>{a}</small>{b}</span></li>' for a, b, p in _IK)
def page_model(key):
    m = MODELOS[key]
    pg = Page(f'pistas/{m["slug"]}/')
    title = f'Pista de pádel {m["nombre"]}: ficha técnica | GIMPADEL'
    if len(title) > 60: title = f'Pista de Pádel {m["nombre"]} | GIMPADEL'
    desc = m['meta']
    faq = [(f'¿Para qué tipo de instalación es la {m["nombre"]}?', m['ideal']),
           (f'¿Qué vidrio lleva la {m["nombre"]}?', 'Vidrio templado de seguridad de 10 o 12 mm, laminado 6+6 mm o vidrio Acoustic System, a elegir según el uso de la pista.'),
           (f'¿Puedo elegir el color de la {m["nombre"]}?', 'Sí: la estructura se fabrica en cualquier color de la carta RAL, y el césped está disponible en azul, verde, negro, gris, rojo, teja, violeta, azul navy o bitono azul claro / azul oscuro (según fabricante).'),
           (f'¿Cuánto tarda la instalación de una {m["nombre"]}?', 'Al fabricar en nuestras propias instalaciones controlamos los plazos de entrega. Trabajamos habitualmente con material en stock y, en los pedidos por encargo, el plazo de fabricación es de 6 a 8 semanas, según la carga de trabajo y el número de pistas. Con la base preparada, el montaje lleva aproximadamente 3 días por pista. Te confirmamos el plazo exacto de fabricación, transporte y montaje en el presupuesto.'),
           (f'¿La {m["nombre"]} es una pista reglamentaria?', 'Sí. Tiene las medidas oficiales de 20 × 10 m y los cerramientos que fija el Reglamento de Juego de la FIP: fondos de 4 m (3 m de vidrio y 1 m de malla) y laterales escalonados de vidrio con malla central.'),
           (f'¿Se puede instalar la {m["nombre"]} en exterior?', 'Sí. Se fabrica para interior, exterior y exterior con cubierta. Para exterior recomendamos la iluminación y el césped adecuados a la climatología de cada zona; te asesoramos en el presupuesto.'),
           (f'¿Qué precio tiene una pista de pádel {m["nombre"]}?', f'Precio orientativo: desde {eur(PRECIO[key])} + IVA. ' + 'El precio depende del espesor del vidrio, el césped, la iluminación, los accesorios, el número de pistas, el transporte y la instalación. Configúrala en nuestro configurador 3D y te enviamos un presupuesto cerrado en 24 horas.'),
           (f'¿Ofrecéis mantenimiento para la {m["nombre"]}?', 'Sí. Ofrecemos servicio de mantenimiento para que tu pista siga como el primer día, además de la instalación con nuestro propio equipo en cualquier país.')]
    product = lambda spec: {'@context': 'https://schema.org', '@type': 'Product', 'name': f'Pista de pádel {m["nombre"]}', 'brand': {'@type': 'Brand', 'name': 'GIMPADEL'},
               'manufacturer': {'@id': SITE + '/#org'}, 'description': m['largo'], 'category': 'Pistas de pádel',
               'image': [f'{SITE}/assets/img/{m["img"]}-og.jpg', f'{SITE}/assets/img/{m["img2"]}-og.jpg'],
               'additionalProperty': [{'@type': 'PropertyValue', 'name': k, 'value': f'{v}/10'} for k, v in m['notas'].items()] + [{'@type': 'PropertyValue', 'name': a, 'value': b} for a, b in spec],
               'countryOfOrigin': {'@type': 'Country', 'name': 'España'}, 'model': m['nombre'], 'audience': {'@type': 'BusinessAudience', 'name': m['uso']},
               'url': pg.canonical, 'offers': {'@type': 'Offer', 'url': pg.canonical, 'priceCurrency': 'EUR', 'price': str(PRECIO[key]), 'availability': 'https://schema.org/InStock', 'seller': {'@id': SITE + '/#org'},
                                               'priceSpecification': {'@type': 'UnitPriceSpecification', 'priceCurrency': 'EUR', 'minPrice': PRECIO[key], 'price': PRECIO[key], 'valueAddedTaxIncluded': False}}}
    others = ''.join(model_card(pg, k, o, compact=True) for k, o in MODELOS.items() if k != key)
    spec = [('Dimensiones de juego', '20 × 10 m (medidas reglamentarias)'), ('Fondos', '4 m de altura: 3 m de vidrio + 1 m de malla'),
            ('Laterales', 'Vidrio escalonado de 3 m y 2 m en los primeros 4 m + malla metálica de 3 m en la zona central'),
            ('Estructura', m['estructura']), ('Material', 'Acero galvanizado, lacado en el color elegido'), ('Color', 'Cualquier color de la carta RAL'), ('Vidrio', 'Templado de seguridad de 10 o 12 mm (UNE-EN 12150-1), laminado 6+6 mm o Acoustic System'),
            ('Césped artificial', 'Fibrilado o texturizado (WPT) de Mondo, Realturf o ACT Sport (distribuidores oficiales) · azul, verde, negro, gris, rojo, teja, violeta, azul navy o bitono'),
            ('Iluminación', m['ilum'] + '. Opciones (8 luminarias): LED 200 W · 579 lx · Clase II, 240 W · 697 lx · Clase II o 320 W · 788 lx · Clase I; o LED perimetral · 1.000 lx · Clase I'),
            ('LED lineal 240 W', '240 W · 40.800 lm · 170 lm/W · 5.000 K · IRC > 80 · IP66 · IK08 · 50.000 h · driver regulable 0-10 V · sin parpadeo'),
            ('Personalización', 'Logo en la protección de la red y en la entrada' + (', y en las aletas de las esquinas' if key == 'full' else '')),
            ('Accesorios', 'Bancos, marcadores de juego, césped exterior e interior'), ('Soluciones técnicas', 'Pistas móviles para eventos'),
            ('Instalación', 'Interior y exterior, en cualquier país')]
    if key != 'pro': spec.insert(7, ('Fijación del vidrio', 'Sistema GIM-PAR®'))
    spec += [('Tornillería', 'Pasante de cabeza redonda, zincada anti-óxido'), ('Anclaje', 'Tacos expansivos'),
             ('Accesos', 'Entradas y salidas con medidas reglamentarias para el juego exterior'),
             ('Calidad', 'Fabricación con sistema de gestión ISO 9001 e ISO 14001')]
    mat_html = ''.join(f'<tr><th scope="row">{esc(a)}</th><td>{esc(b)}</td></tr>' for a, b in FICHA_MAT[key])
    spec_html = ''.join(f'<tr><th scope="row">{esc(a)}</th><td>{esc(b)}</td></tr>' for a, b in spec)
    mat_li = ''.join(f'<li><b>{esc(b.split(" · ")[0])} {esc(a)}</b>{esc(" · ".join(b.split(" · ")[1:]))}</li>' for a, b in FICHA_MAT[key])
    rt = ''.join(f'<div role="listitem"><span>{k}</span><span>{v}/10</span><i style="--v:{v*10}%;--c:{FX_COL[i]}"></i></div>' for i, (k, v) in enumerate(m['notas'].items()))
    _pp = {p[0]: p for p in PROYECTOS}
    _sp = [('Estructura', {'pro': 'Montantes cada 2 m', 'panoramic': 'Sin montantes, 4 pilares', 'full': 'Sin pilares en las esquinas'}[key]), ('Vidrio', '10 · 12 · 6+6 mm · Acoustic'),
           ('Iluminación', 'LED lineal 240 W (8 ud)' if key == 'full' else 'LED 200 W o lineal 240 W'), ('Césped', 'Mondo · Realturf · ACT')]
    sp_html = ''.join(f'<div><span>{esc(a)}</span><b>{esc(b)}</b></div>' for a, b in _sp)
    body = f'''{header(pg, 'pistas', solid=True)}
<main id="main">
<section class="hero mh-hero">
<div class="w">
<nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span><a href="{pg.u('#modelos')}">Pistas</a><span>/</span>{m['nombre']}</nav>
<span class="eb" style="color:#9fd8f3">Pista de pádel GIMPADEL</span>
<h1><span class="hp">Pista de pádel </span>{m['nombre']}</h1>
<p class="mh-tag">{m['tag']}</p>
<p class="mh-pr"><span>{desde(key)}</span> <small>Precio orientativo</small></p>
<ul class="mh-ik" aria-label="Datos clave">{MH_IK}</ul>
<div class="ctas"><a class="btn b2" href="{pg.u('?modelo=' + key + '#configurador')}">Configúrala en 3D →</a><a class="btn b3" href="#ficha">Ficha técnica (PDF)</a></div>
</div>
<div class="mh-img">{re.sub(r' style="[^"]*"', '', picture(pg, 'card-berilio-' + {'pro': 'pro', 'panoramic': 'panoramic', 'full': 'full-panoramic'}[key], 'Render 3D de la pista de pádel ' + m['nombre'] + ' de GIMPADEL', '46vw'), count=1)}</div>
</section>

<section id="descripcion" class="mh-mod"><div class="w mh-g">
{despiece(pg, key)}
<div><span class="eb">El modelo</span><h2>{m['nombre'].replace('Berilio ', 'Berilio <em>') + '</em>'}</h2>
<p class="mh-d">{FX_DESC[key]}</p>
<div class="mh-rt" role="list" aria-label="Valoración técnica">{rt}</div>
<ul class="mh-ch">{''.join(f'<li><span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24">{rasgo_ic(r)}</svg></span><h3>{esc(r)}</h3></li>' for r in m['rasgos'])}</ul></div>
</div></section>

{fotos_modelo(pg, key, m['nombre'])}
<section id="especificaciones" class="soft"><div class="w">
<div class="mh-fx2"><div><span class="eb">Especificaciones</span><h2>Ficha técnica <em>en resumen</em></h2><span class="mh-fxs">Lo esencial de la {m['nombre']}. La ficha completa, con medidas, vidrio, estructura y materiales, te la enviamos al momento.</span></div>
<a class="btn b1" href="#ficha">Descargar ficha técnica completa →</a></div>
<div class="mh-sp">{sp_html}</div>
<div class="mh-cert"><img src="{pg.a('brand/adok-iso-9001.webp')}" alt="ISO 9001 · ADOK Certificación" width="62" height="52" loading="lazy"><img src="{pg.a('brand/adok-iso-14001.webp')}" alt="ISO 14001 · ADOK Certificación" width="62" height="52" loading="lazy"><img src="{pg.a('img/cluster-internacional-padel.webp')}" alt="Miembro del Clúster Internacional de Pádel" width="{round(CW*44/CH)}" height="44" loading="lazy" style="height:44px"><span>Fabricada en España con sistema de gestión certificado ISO 9001 e ISO 14001.</span></div>
</div></section>
{ilum_section(pg)}
{ficha_block(pg, key, m, dark=True)}

<section aria-labelledby="otros-t" style="padding-top:0"><div class="w"><h2 id="otros-t" class="hp">Otros modelos Berilio</h2><div class="mcg">{others}</div>
<details class="mh-cmp"><summary>Comparar la {m['nombre']} con los otros modelos Berilio →</summary>{compare(pg, key)}</details></div></section>
<section class="soft mh-fq"><div class="w"><span class="eb">Preguntas frecuentes</span><h2>Sobre la {m['nombre']}</h2>{faq_html(faq[:3])}{f'<details class="fqm"><summary>Ver {len(faq) - 3} preguntas más</summary>{faq_html(faq[3:])}</details>' if len(faq) > 3 else ''}</div></section>
<section id="contacto" style="padding-top:0;background:var(--bg)"><div class="w"><div class="mh-cta">
<div><h2>¿Hablamos de tu proyecto?</h2><p>Diseña tu {m['nombre']} en 3D y recibe presupuesto en 24 h, o escríbenos por WhatsApp.</p></div>
<div class="ctas"><a class="btn b2" href="{pg.u('?modelo=' + key + '#configurador')}">Abrir configurador →</a><a class="btn b3" href="https://wa.me/{EMPRESA['tel_link']}" rel="noopener">WhatsApp</a></div>
</div></div></section>
</main>
{footer(pg)}
{BASE_JS}
{FICHA_JS}
</body></html>'''
    schema = [product(spec), faq_ld(faq), crumbs_ld(pg, [('Inicio', ''), ('Pistas', '#modelos'), (m['nombre'], pg.path)])]
    return pg, head(pg, title, desc, schema, og_img=m['img']) + body

PROY_GAL = {'proyecto-az-padel-santo-tirso': [('proyecto-az-padel-santo-tirso-pista', 'Pista panorámica de AZ Padel con césped azul, recién terminada, en Santo Tirso'), ('proyecto-az-padel-santo-tirso-pasillo', 'Pasillo junto a la fila de pistas de vidrio de AZ Padel, Santo Tirso')], 'proyecto-requiao-portugal': [('proyecto-requiao-portugal-exterior', 'Cubierta Arena Competition de Requião entre viñedos, Portugal'), ('proyecto-requiao-portugal-red', 'Pista Berilio Full Panoramic bajo la cubierta, a la altura de la red'), ('proyecto-requiao-portugal-cenital', 'Vista cenital de la cubierta y la finca de Requião'), ('proyecto-requiao-portugal-remate', 'Remate de esquina con la G de GIMPADEL bajo la estructura de la cubierta'), ('proyecto-requiao-portugal-cesped', 'Césped azul y línea de la pista de Requião')], 'proyecto-padel-club-switzerland': [('proyecto-padel-club-switzerland-pasillo', 'Pasillo de acceso entre pistas, Padel Club Switzerland'), ('proyecto-padel-club-switzerland-red', 'Red con la marca Padel Club Switzerland sobre césped rojo')]}   # solo fotos de calidad
PROY_MODELO = {'proyecto-medina-sport-center': 'full', 'proyecto-arosa-lago-flotante': 'full', 'proyecto-requiao-portugal': 'full'}   # modelo Berilio, solo donde lo sabemos seguro
PROY_CSS = """
.pjx{background:#06080c;color:#fff;overflow:hidden;padding:120px 0 0;position:relative}
.pjx:before{content:'';position:absolute;inset:0;background:radial-gradient(60%% 70%% at 80%% 30%%,rgba(0,155,219,.22),transparent 70%%);pointer-events:none}
.pjx-g{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:48px;align-items:center;min-height:min(86vh,820px);position:relative}
.pjx-t{padding-bottom:70px}.pjx h1{font-size:clamp(2.3rem,4.6vw,4rem);margin-bottom:1rem}.pjx h1 em{color:var(--cyan)}.pjx .lead{color:#c3c8d0}.pjx .crumb{color:#9aa1ab}.pjx .crumb a{color:#d5dae2}.pjx .eb{color:var(--cyan)}
.pjx-m{align-self:stretch;display:grid;grid-template-columns:repeat(3,1fr);gap:14px;height:100%%;max-height:820px;transform:perspective(1400px) rotateY(-14deg) rotateX(6deg) rotateZ(4deg) scale(1.12);transform-origin:30%% 50%%;-webkit-mask:linear-gradient(180deg,transparent,#000 14%%,#000 86%%,transparent),linear-gradient(90deg,#000 55%%,transparent 92%%);-webkit-mask-composite:source-in;mask:linear-gradient(180deg,transparent,#000 14%%,#000 86%%,transparent),linear-gradient(90deg,#000 55%%,transparent 92%%);mask-composite:intersect}
.pjx-c{overflow:hidden;height:100%%}.pjx-r{display:flex;flex-direction:column;gap:14px;animation:pjup 70s linear infinite}.pjx-c:nth-child(2) .pjx-r{animation-duration:90s;animation-direction:reverse}.pjx-c:nth-child(3) .pjx-r{animation-duration:80s}
.pjx-r picture{display:block;border-radius:14px;overflow:hidden;aspect-ratio:4/5;background:#14171c}.pjx-r img{width:100%%;height:100%%;object-fit:cover}
@keyframes pjup{to{transform:translateY(calc(-50%% - 7px))}}@media(prefers-reduced-motion:reduce){.pjx-r{animation:none}}
.pjs{padding-top:clamp(70px,9vw,120px)}.pjs-i{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:56px;align-items:center;margin-top:72px}.pjs-i:nth-of-type(even) .pjs-p{order:2}
.pjs-p{position:relative;border-radius:22px;overflow:hidden;aspect-ratio:16/10;box-shadow:0 30px 70px rgba(10,10,11,.18)}.pjs-p picture{display:block;height:100%%}.pjs-p img{width:100%%;height:100%%;object-fit:cover;transition:transform 1.2s cubic-bezier(.2,.7,.2,1)}.pjs-i:hover .pjs-p img{transform:scale(1.04)}
.pjs-n{position:absolute;left:22px;bottom:10px;font-size:clamp(3.5rem,7vw,6rem);font-weight:800;line-height:1;color:#fff;opacity:.92;text-shadow:0 6px 30px rgba(0,0,0,.45);letter-spacing:-.04em}
.pjs-k{font-size:.78rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--steel);margin:0 0 8px}.pjs-b h3{font-size:clamp(1.6rem,2.6vw,2.3rem);line-height:1.1;margin:0 0 14px}.pjs-b>p:not(.pjs-k){color:var(--mut)}
.pjs-b ul{list-style:none;padding:0;margin:18px 0 26px;display:flex;flex-wrap:wrap;gap:8px}.pjs-b li{font-size:.8rem;font-weight:600;padding:.4rem .8rem;border-radius:999px;background:var(--soft,#f1f3f6);border:1px solid var(--line)}
.pjc{color:#d6dae0;max-width:520px;margin-top:10px}
@media(max-width:900px){.pjx{padding-top:96px}.pjx-g{grid-template-columns:1fr;gap:10px;min-height:0}.pjx-t{padding-bottom:10px}.pjx-m{height:300px;transform:none;-webkit-mask:linear-gradient(90deg,transparent,#000 10%%,#000 90%%,transparent);mask:linear-gradient(90deg,transparent,#000 10%%,#000 90%%,transparent);margin:0 -20px 30px}.pjs-i{grid-template-columns:1fr;gap:22px;margin-top:48px}.pjs-i:nth-of-type(even) .pjs-p{order:0}}
.pjh{position:relative;overflow:hidden;min-height:min(78vh,720px);display:flex;align-items:flex-end;padding:150px 0 56px}
.pjh>picture{position:absolute;inset:0;overflow:hidden}.pjh>picture img{width:100%%;height:100%%;object-fit:cover;object-position:50%% 60%%;filter:blur(1px) saturate(1.2) contrast(1.08) brightness(1.08);transform:scale(1.04);animation:pjk 26s ease-in-out infinite alternate}@keyframes pjk{to{transform:scale(1.12) translate(-1.5%%,-1%%)}}@media(prefers-reduced-motion:reduce){.pjh>picture img{animation:none}}.pjh:before{content:'';position:absolute;inset:0;z-index:1;pointer-events:none;background:radial-gradient(circle,rgba(4,6,10,.42) .8px,transparent 1.2px) 0 0/3px 3px}
.pjh:after{content:'';position:absolute;inset:0;z-index:1;background:linear-gradient(180deg,rgba(10,10,11,.55) 0,rgba(10,10,11,.15) 35%%,rgba(10,10,11,.88) 100%%)}
.pjh .w{position:relative;z-index:2;width:100%%}.pjh h1 em{color:var(--cyan)}.pjh .lead{color:#d6dae0;max-width:640px}
.pjh .tag{position:absolute;right:max(20px,calc((100vw - 1240px)/2));top:118px;z-index:2;font-size:.75rem;color:#d6dae0;background:rgba(10,10,11,.5);backdrop-filter:blur(6px);padding:.4rem .8rem;border-radius:999px}
.pjn{display:flex;flex-wrap:wrap;gap:14px 40px;margin-top:30px}.pjn p{margin:0;display:flex;flex-direction:column}
.pjn b{font-size:clamp(2rem,4vw,3rem);font-weight:800;line-height:1;color:#fff;font-variant-numeric:tabular-nums}.pjn span{font-size:.85rem;color:#b6bcc6;margin-top:6px}
.pjf{display:flex;flex-wrap:wrap;gap:8px;margin-top:28px}
.pjf button{display:inline-flex;align-items:center;gap:7px;padding:.5rem .95rem;border:1px solid var(--line);border-radius:999px;background:#fff;font:inherit;font-weight:600;font-size:.86rem;cursor:pointer;transition:background .2s,color .2s,border-color .2s}
.pjf button svg{width:18px;height:18px;border-radius:50%%}.pjf button i{font-style:normal;font-weight:500;opacity:.6;font-size:.78rem}
.pjf button:hover{border-color:var(--k)}.pjf button[aria-pressed=true]{background:var(--k);border-color:var(--k);color:#fff}
.pj.fil a{grid-column:auto!important;grid-row:auto!important}.pj a[hidden]{display:none}
.pj a .vr{position:absolute;top:14px;right:14px;z-index:1;font-size:.72rem;font-weight:700;background:rgba(10,10,11,.6);backdrop-filter:blur(6px);padding:.35rem .7rem;border-radius:999px;opacity:0;transform:translateY(-6px);transition:all .3s}
.pj a:hover .vr,.pj a:focus-visible .vr{opacity:1;transform:none}
.pjd{position:fixed;inset:0;margin:auto;height:fit-content;border:0;padding:0;width:min(1180px,94vw);max-height:94vh;border-radius:20px;overflow:hidden;background:var(--k);color:#fff}
.pjd::backdrop{background:rgba(6,6,8,.82);backdrop-filter:blur(4px)}
.pjd[open]{display:grid;grid-template-columns:minmax(0,1fr) 340px;animation:pjo .35s cubic-bezier(.2,.7,.2,1)}@keyframes pjo{from{opacity:0;transform:scale(.96)}}
.pjd .ph{position:relative;background:#000;min-height:0}.pjd .ph picture{display:block;height:100%%}.pjd .ph img{width:100%%;height:100%%;max-height:94vh;object-fit:cover;display:block}
.pjd .in{padding:34px 28px 28px;display:flex;flex-direction:column;gap:12px}
.pjd .pa{display:flex;align-items:center;gap:8px;font-size:.8rem;color:var(--cyan);font-weight:700;letter-spacing:.06em;text-transform:uppercase}.pjd .pa svg{width:20px;height:20px;border-radius:50%%}
.pjd h2{font-size:1.7rem;margin:0}.pjd .lc{color:#b6bcc6;margin:0;font-size:.92rem}.pjd .ds{margin:0;color:#e4e7eb}
.pjd .md{font-size:.82rem;color:#b6bcc6}.pjd .md b{color:#fff}
.pjd .btn{margin-top:auto;justify-content:center}.pjd .pwa{font-size:.85rem;color:#b6bcc6;text-align:center;margin:0}.pjd .pwa a{color:#fff;text-decoration:underline}
.pjd .x,.pjd .nv{position:absolute;z-index:2;width:44px;height:44px;border-radius:50%%;border:0;background:rgba(10,10,11,.6);backdrop-filter:blur(6px);color:#fff;font-size:1.3rem;cursor:pointer;display:grid;place-items:center}
.pjd .x{top:14px;right:14px}.pjd .nv{top:50%%;transform:translateY(-50%%)}.pjd .pv{left:14px}.pjd .nx{right:14px}.pjd .x:hover,.pjd .nv:hover{background:var(--cyan);color:var(--k)}
.pjd .ct{font-size:.78rem;color:#8a919c}
.pjd .gl{display:flex;gap:8px;flex-wrap:wrap}.pjd .gl:empty{display:none}.pjd .gl button{width:64px;height:64px;padding:0;border:2px solid transparent;border-radius:10px;overflow:hidden;background:#000;cursor:pointer;opacity:.65;transition:opacity .2s,border-color .2s}.pjd .gl button:hover{opacity:1}.pjd .gl button[aria-pressed=true]{opacity:1;border-color:var(--cyan)}.pjd .gl picture,.pjd .gl img{display:block;width:100%%;height:100%%;object-fit:cover}
.pj a .nf{position:absolute;top:14px;left:14px;z-index:1;font-size:.72rem;font-weight:700;color:#fff;background:rgba(10,10,11,.6);backdrop-filter:blur(6px);padding:.35rem .7rem;border-radius:999px}
@media(max-width:900px){.pjd[open]{grid-template-columns:1fr;overflow:auto}.pjd .ph img{max-height:56vh}.pjd .in{padding:22px 20px 24px}.pjd .x{top:10px;right:10px}}
@media(max-width:768px){.pjh{min-height:70svh;padding:110px 0 36px}.pjh .tag{display:none}.pjh:after{background:linear-gradient(180deg,rgba(10,10,11,.6),rgba(10,10,11,.5) 40%%,rgba(10,10,11,.92))}.pjn{gap:10px 26px}}
"""
CSS += PROY_CSS
PROY_JS = r"""<script>
(function(){var g=document.querySelector('.pj'),D=document.querySelector('.pjd');if(!g)return;var A=[].slice.call(g.querySelectorAll('a')),cur=0;
document.querySelectorAll('.pjf button').forEach(function(b){b.addEventListener('click',function(){var c=b.dataset.c;
function go(){document.querySelectorAll('.pjf button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});g.classList.toggle('fil',c!=='');A.forEach(function(a){a.hidden=c!==''&&a.dataset.c!==c})}
if(document.startViewTransition&&!matchMedia('(prefers-reduced-motion: reduce)').matches)document.startViewTransition(go);else go()})});
if(!D||!D.showModal)return;var Ph=D.querySelector('.ph'),H=D.querySelector('h2'),L=D.querySelector('.lc'),S=D.querySelector('.ds'),P=D.querySelector('.pa'),M=D.querySelector('.md'),B=D.querySelector('.btn'),C=D.querySelector('.ct'),G=D.querySelector('.gl');
function vis(){return A.filter(function(a){return!a.hidden})}
function show(a){var v=vis();cur=v.indexOf(a);var pic=a.querySelector('picture').cloneNode(true);pic.querySelectorAll('source').forEach(function(x){x.sizes='(max-width:900px) 94vw, 840px'});var im=pic.querySelector('img');im.loading='eager';im.removeAttribute('style');
Ph.querySelectorAll('picture').forEach(function(x){x.remove()});Ph.appendChild(pic);G.innerHTML='';var tp=a.querySelector('template');
if(tp){var ps=[pic.cloneNode(true)].concat([].slice.call(tp.content.querySelectorAll('picture')));ps.forEach(function(q,k){var bt=document.createElement('button');bt.type='button';bt.setAttribute('aria-label','Foto '+(k+1)+' de '+ps.length);bt.setAttribute('aria-pressed',k===0);var th=q.cloneNode(true);th.querySelectorAll('source').forEach(function(x){x.sizes='64px'});var ti=th.querySelector('img');ti.loading='eager';ti.alt='';ti.sizes='64px';bt.appendChild(th);
bt.onclick=function(){var big=q.cloneNode(true);big.querySelectorAll('source').forEach(function(x){x.sizes='(max-width:900px) 94vw, 840px'});var bi=big.querySelector('img');bi.loading='eager';bi.removeAttribute('style');Ph.querySelectorAll('picture').forEach(function(x){x.remove()});Ph.appendChild(big);G.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',x===bt)})};G.appendChild(bt)})}H.textContent=a.dataset.t;L.textContent=a.dataset.l;S.textContent=a.dataset.d;
P.innerHTML='<svg aria-hidden="true"><use href="#f-'+a.dataset.f+'"/></svg>'+a.dataset.c;M.innerHTML=a.dataset.m?'Modelo: <b>'+a.dataset.m+'</b>':'';B.href=a.dataset.h;B.lastChild.textContent=a.dataset.b;C.textContent=(cur+1)+' / '+v.length}
function mv(k){var v=vis();show(v[(cur+k+v.length)%v.length])}
A.forEach(function(a){a.addEventListener('click',function(e){if(e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();show(a);D.showModal();window.gtag&&gtag('event','ver_proyecto',{proyecto:a.dataset.t})})});
D.querySelector('.x').onclick=function(){D.close()};D.querySelector('.pv').onclick=function(){mv(-1)};D.querySelector('.nx').onclick=function(){mv(1)};
D.addEventListener('click',function(e){if(e.target===D)D.close()});D.addEventListener('keydown',function(e){if(e.key==='ArrowRight')mv(1);if(e.key==='ArrowLeft')mv(-1)});
var x0=null;Ph.addEventListener('touchstart',function(e){x0=e.touches[0].clientX},{passive:true});Ph.addEventListener('touchend',function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>50)mv(dx<0?1:-1);x0=null})})();
</script>"""

QS_CSS = """
.qs-h{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(16px,5vw,72px);align-items:start}
.qs-h h2{max-width:13em;text-wrap:balance}
.qs-t p{max-width:62ch}
.qs-t p+p{margin-top:1rem}
.qs-t p:not(.lead){color:var(--mut)}
.qs-t .lead{color:var(--ink)}
.qs h3{font-size:1.12rem;line-height:1.25;letter-spacing:-.01em;font-weight:700}
.qs-g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(24px,4vw,56px);margin-top:24px}
.qs-g p,.qs-o p{color:var(--mut);margin-top:6px}
.qs-p{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(32px,5vw,72px);align-items:stretch}
.qs .qs-p .vfab{aspect-ratio:auto!important;min-height:460px}
.qs-o{list-style:none;counter-reset:q;margin:20px 0 0;padding:0}
.qs-o li{counter-increment:q;position:relative;padding:0 0 20px 52px}
.qs-o li:before{content:counter(q);position:absolute;left:0;top:-3px;width:32px;height:32px;border-radius:50%%;background:var(--k);color:#fff;font-weight:700;font-size:.9rem;display:grid;place-items:center}
.qs-o li:not(:last-child):after{content:"";position:absolute;left:15.5px;top:35px;bottom:9px;width:1px;background:#cfd5dd}
.qs-o li:last-child{padding-bottom:0}
@media(max-width:960px){.qs-h,.qs-p{grid-template-columns:minmax(0,1fr)}.qs .qs-p .vfab{min-height:0;aspect-ratio:4/3!important}}
@media(max-width:760px){.qs-g{grid-template-columns:minmax(0,1fr)}}
.qs-e{display:block;width:100%%;height:auto;border-radius:20px}
.qs-f{position:relative;margin:0}
.qs-f figcaption{position:absolute;left:14px;bottom:14px;max-width:calc(100%% - 28px);box-sizing:border-box;padding:6px 14px;border-radius:16px;background:#fff;color:#16181d;font-size:.82rem;font-weight:600;line-height:1.35}
@media(max-width:600px){.qs-f figcaption{position:static;max-width:none;padding:8px 0 0;background:none;color:var(--mut);font-size:.8rem}}
@media(min-width:961px){#historia .qs-h{grid-template-rows:auto 1fr;row-gap:28px}#historia .qs-t{grid-column:2;grid-row:1/3}}
.cta-s{padding:clamp(54px,6.8vw,86px) 0}
.cta-s .w{align-items:center}
.cta-s h2{font-size:clamp(1.5rem,2.6vw,2.1rem)}
.cta-s h2 em{color:#a9c8f5}
@media(min-width:600px){.cta-s .w{flex-wrap:nowrap}.cta-s .ctas{flex:none;flex-wrap:nowrap}.cta-s h2{text-wrap:balance}}
@media(min-width:600px) and (max-width:900px){.cta-s .ctas{flex-direction:column;align-items:stretch;gap:10px}.cta-s .btn{justify-content:center;text-align:center}}
.cta-s .b3{border-color:rgba(255,255,255,.75)}
.cta-s .ctab::after{background:rgba(10,10,11,.74)}
.hbg{position:relative;isolation:isolate;overflow:hidden;display:flex;align-items:flex-end;min-height:min(78vh,680px);padding-bottom:64px}
.hbg>.w{width:100%%}
.hbg img{position:absolute;inset:0;z-index:-2;width:100%%;height:100%%;object-fit:cover;object-position:50%% 45%%}
.hbg::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(0deg,rgba(8,10,14,.88) 0%%,rgba(8,10,14,.62) 45%%,rgba(8,10,14,.3) 75%%,rgba(8,10,14,.55) 100%%),linear-gradient(90deg,rgba(8,10,14,.5),rgba(8,10,14,0) 75%%)}
.hbg h1{max-width:15ch;margin-bottom:0}
.hbg h1 em{color:#a9c8f5}
.hbg .eb{color:#7cc4f2}
.hbg .crumb,.hbg .crumb a{color:#e3e7ee}
.qs h2{margin-top:0;text-wrap:balance}
.qs-h .qs-t p:first-child{font-size:1.12rem;color:var(--ink)}
.tl{--cw:210px;position:relative;list-style:none;margin:36px 0 0;padding:10px calc(50%% - var(--cw)/2) 14px;display:flex;gap:14px;overflow-x:auto;scrollbar-width:none;cursor:grab;overscroll-behavior-x:contain}
.tl::-webkit-scrollbar{display:none}
.tl:focus{outline:none}
.tl:focus-visible li.on{outline:3px solid var(--steel);outline-offset:4px}
.tl.drag{cursor:grabbing;user-select:none;-webkit-user-select:none}
.tl li{position:relative;box-sizing:border-box;flex:0 0 var(--cw);overflow:hidden;display:flex;flex-direction:column;align-items:flex-start;justify-content:flex-start;padding:0 18px 20px;min-height:378px;border-radius:14px;background:#eef0f4;color:var(--ink);transform:translateX(calc(var(--cw)*var(--s,0))) scale(.6667);transition:transform .35s ease,background-color .35s ease,color .35s ease}
.tl li.on{background:var(--k);color:#fff;transform:none}
.tl .tl-y{display:block;font-size:2rem;font-weight:800;letter-spacing:-.04em;line-height:1;margin-bottom:10px}
.tl li img{display:block;width:calc(100%% + 36px);max-width:none;height:125px;aspect-ratio:auto;object-fit:cover;margin:0 -18px 18px;flex:1 0 auto;pointer-events:none}
.tl-t{position:absolute;top:8px;right:8px;padding:2px 9px;border-radius:999px;background:#fff;color:#16181d;font-size:.7rem;font-weight:600}
.tl h3{font-size:1.05rem;line-height:1.25;color:inherit}
.tl p{color:#565c67;margin-top:8px;font-size:.875rem;line-height:1.45}
.tl li:not(.on) p{display:none}
.tl li:not(.on) h3{font-size:1.3rem}
.tl li:not(.on) .tl-y{font-size:2.5rem}
.tl li:not(.on) :is(.tl-t,.tl-f){font-size:.95rem}
.tl li.on p{color:#c9ced8}
.tl p a{color:inherit;text-decoration:underline}
.tl .tl-p .tl-y{font-weight:300;font-style:italic}
.tl-f{display:inline-block;margin-top:14px;padding:3px 12px;border:1px dashed currentColor;border-radius:999px;font-size:.78rem;font-weight:600}
.tl-r{position:relative;display:flex;margin-top:22px}
.tl-r:before,.tl-r i{content:"";position:absolute;top:21px;left:6.25%%;height:2px;background:#cfd5dd}
.tl-r:before{right:6.25%%}
.tl-r i{background:var(--steel);width:calc(var(--p,0)*87.5%%);transition:width .35s ease}
.tl-r button{position:relative;flex:1 1 0;min-width:0;border:0;background:none;padding:38px 0 8px;font:inherit;font-size:.95rem;font-weight:600;color:#565c67;cursor:pointer}
.tl-r button:before{content:"";position:absolute;left:50%%;top:15px;width:14px;height:14px;box-sizing:border-box;margin-left:-7px;border-radius:50%%;background:#fff;border:2px solid #aab1bd;transition:transform .35s ease,background-color .35s ease,border-color .35s ease}
.tl-r button.past:before{background:var(--steel);border-color:var(--steel)}
.tl-r button[aria-current]{color:var(--ink);font-weight:800}
.tl-r button[aria-current]:before{background:var(--k);border-color:var(--k);transform:scale(1.4)}
.tl-r button:focus-visible{outline:2px solid var(--steel);outline-offset:2px;border-radius:8px}
@media(max-width:600px){.tl-r{margin:14px -12px 0}.tl-r button{font-size:.78rem}}
@media(prefers-reduced-motion:reduce){.tl li{transition:none}.tl-r i,.tl-r button:before{transition:none}}
"""
QS_CSS += ".tl li picture{display:block;width:calc(100%% + 36px);margin:0 -18px 18px;flex:none}.tl li picture img{width:100%%;margin:0}"
QS_CSS += """
.gmt{position:relative;flex:none;width:44px;height:24px;border-radius:99px;border:0;padding:0;cursor:pointer;background:#ffe9a8;transition:background .3s}.gmt i{position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%%;display:grid;place-items:center;background:#fff;transition:transform .3s cubic-bezier(.3,1.4,.5,1),background .3s}.gmt svg{width:13px;height:13px;fill:none;stroke:#f08a00;stroke-width:2.2;stroke-linecap:round}.gmt .mo{display:none}
html.dk .gmt{background:#3a3f48}html.dk .gmt i{transform:translateX(20px);background:#1c1f24}html.dk .gmt .su{display:none}html.dk .gmt .mo{display:block;stroke:#cfd6e2;fill:#cfd6e2}
html.dk .qs-o li:before{background:var(--line)}html.dk .qs-o li:not(:last-child):after{background:var(--line)}
html.dk .tl li{background:var(--sf);color:var(--ink)}html.dk .tl li.on{background:var(--grad)}html.dk .tl p{color:#aab2bd}html.dk .tl li.on p{color:#dfe6f1}
html.dk .tl-r:before{background:var(--line)}html.dk .tl-r button{color:#8f97a3}html.dk .tl-r button[aria-current]{color:#fff}html.dk .tl-r button:before{background:#0a1222;border-color:#3a4f73}html.dk .tl-r button[aria-current]:before{background:#fff;border-color:#fff}
html.dk h2 em{color:#8fb0e6}html.dk .gck{background:var(--sf);color:var(--ink);border-color:var(--line)}html.dk .gck p a,html.dk .gck .bc{color:#fff}html.dk .tl-r button.past:before{background:var(--steel);border-color:var(--steel)}
"""
QS_CSS += """
.hbg .lead{color:#d6dae0;max-width:600px;margin-top:16px}.hbg .pjn{margin-top:28px}.hbg h1{max-width:16ch}
.qs-g>div{position:relative;background:#fff;border:1px solid var(--line);border-radius:20px;padding:28px 26px 26px;transition:transform .35s,box-shadow .35s}.qs-g>div:hover{transform:translateY(-4px);box-shadow:0 22px 50px -26px rgba(10,10,11,.35)}
.qs-g .ic{width:46px;height:46px;border-radius:13px;background:var(--grad);display:grid;place-items:center;color:#fff;margin-bottom:18px}.qs-g .ic svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}.qs-g .nn{position:absolute;top:24px;right:24px;font-weight:800;color:#6b7380;font-size:.85rem;letter-spacing:.12em}
.qs-c{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);gap:clamp(24px,5vw,64px);align-items:center}.qs-cl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.qs-cl>div{display:flex;align-items:center;gap:14px;background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px 18px;font-size:.9rem;line-height:1.35}.qs-cl img{flex:none;width:auto}.qs-cl b{display:block;font-size:.98rem}.qs-cl span{color:var(--mut);font-size:.82rem}
.qs-m{padding-top:clamp(40px,5vw,64px)}.qs-m .mq{margin-top:18px}
@media(max-width:960px){.qs-c{grid-template-columns:minmax(0,1fr)}}@media(max-width:520px){.qs-cl{grid-template-columns:minmax(0,1fr)}}
html.dk .qs-g>div,html.dk .qs-cl>div{background:var(--sf);border-color:var(--line)}html.dk .qs-g .nn{color:#4a515c}html.dk .qs-cl>div{color:var(--ink)}html.dk .mq img.cl{filter:brightness(0) invert(1);opacity:.6}html.dk .mq .wm:hover{color:#fff}
"""
QS_CSS += """
"""
QS_CSS += """
.pmq .l{display:inline-flex;align-items:center;gap:8px}.pmq .pic{width:22px;height:22px;flex:none;padding:4px;border-radius:7px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;background:linear-gradient(135deg,#3fbf6a,#1f8a45);box-sizing:content-box}.pmq .pic+*,.pmq .l .pic{margin:0}.pmq .l:has(rect) .pic,.pmq .pic:has(rect){background:var(--grad)}html.dk .pmq .lg img{filter:grayscale(1) brightness(0) invert(1);opacity:.7}html.dk .pmq .lg:hover img{filter:none;opacity:1}
"""
QS_CSS += """
@media(max-width:1000px){.mh-ch{grid-template-columns:1fr}}@media(min-width:1001px) and (max-width:1279px){#descripcion>.w.mh-g{grid-template-columns:minmax(0,1.45fr) minmax(370px,1fr)}}@media(max-width:560px){.mh-ch li{font-size:.8rem;padding:10px 12px;gap:10px}.mh-ch .ic{width:36px;height:36px}}
"""
QS_CSS += """
.pmq .hc,.pmq .ht{display:flex;align-items:center;gap:20px 44px}html.dk .pmq .hc .lg img,html.dk .pmq .ht .lg img{filter:grayscale(1) brightness(0) invert(1);opacity:.7}
"""
QS_CSS += """
.sum.sc{position:relative;top:auto}
"""
QS_CSS += """
.mega .mpl{padding:10px 12px;border-radius:10px}.mega .mpl>b{display:block;font-size:.95rem;color:#fff}.mega .mpl>span{display:block;font-size:.8rem;font-weight:500;color:#9aa1ab;margin-top:2px}.mega .mpl p{display:flex;gap:6px;margin-top:8px}.mega .mpl p a{display:inline-flex;padding:5px 12px;border-radius:999px;border:1px solid #2c2f35;font-size:.8rem;font-weight:600;color:#d5d9df}.mega .mpl p a:hover,.mega .mpl p a[aria-current]{background:var(--grad);border-color:transparent;color:#fff}
@media(max-width:1060px){.mega .mpl{padding:9px 12px}.mega .mpl>span{display:none}.mega .mpl>b{font-weight:600;font-size:.98rem}}
"""
QS_CSS += """
.tc .flg{display:flex;flex-wrap:wrap;align-items:center;gap:14px 22px;margin:4px 0 16px}.tc .flg img{width:auto;max-width:100%%;object-fit:contain}.tc .flp{gap:12px 20px}.tc .flp .b,.tc .flp .lg{background:none;border:0;padding:0}.tc .flp img{height:22px}.tc .flk{display:inline-block;margin-bottom:12px}
"""
QS_CSS += """
.cfg.csc #grp,.cfg.csc #gh,.cfg.csc #steps{display:none}
"""
QS_CSS += """
.ssh{margin-bottom:26px}.ssh h2{margin:6px 0 0}
.ssg{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.shs{position:relative;display:block;height:340px;border-radius:22px;overflow:hidden;color:#fff;isolation:isolate;background:#111}
.shs picture{position:absolute;inset:0;z-index:-2}.shs img{width:100%%;height:100%%;object-fit:cover;transition:transform 1.2s cubic-bezier(.2,.7,.2,1)}
.shs:after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(10,10,11,0) 30%%,rgba(10,10,11,.6) 60%%,rgba(10,10,11,.92) 100%%)}
.shs:hover img{transform:scale(1.06)}.sst{position:absolute;inset:auto 0 0 0;padding:26px;display:flex;align-items:flex-end;justify-content:space-between;gap:12px;flex-wrap:wrap}
.sst h3{color:#fff;margin:0;font-size:clamp(1.4rem,2vw,1.75rem);width:100%%}.sst p{margin:0;color:#d5d9df;font-size:.95rem}
.shs:hover .sxg{background:#fff;color:#0a0a0b}.shs:hover .sxg i{transform:translateX(4px)}
.ils{background:var(--bg);padding:clamp(40px,4vw,56px) 0}.ilw{border-radius:22px;padding:clamp(28px,3.5vw,44px);background:radial-gradient(120%% 140%% at 85%% 50%%,#0d2b52 0%%,#0a0a0b 65%%);color:#fff;display:grid;grid-template-columns:.8fr 2fr;gap:24px;align-items:center}
.ilh .eb{color:#7fd3f7}.ilh h2{color:#fff;margin:6px 0 8px;hyphens:manual}@media(max-width:560px){.ilh h2{font-size:1.75rem}}.ilh h2 em{color:#7fd3f7}.ilh p{color:#aeb4bd;margin:0;font-size:.95rem}.ilk{padding:22px 10px!important}.ilk svg{width:48px!important;height:48px!important}
.ilg{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.ilk{position:relative;display:flex;flex-direction:column;align-items:center;text-align:center;gap:4px;padding:16px 10px;border:1px solid rgba(255,255,255,.12);border-radius:16px;background:rgba(255,255,255,.03);color:#fff;transition:border-color .25s,background .25s,transform .25s}
.ilk:hover{border-color:#7fd3f7;background:rgba(127,211,247,.08);transform:translateY(-2px)}
.ilk svg{width:40px;height:40px;fill:none;stroke:#c3c9d2;stroke-width:1.6;stroke-linecap:round}.ilk svg .ac{stroke:#7fd3f7}.ilk svg .ry{stroke:#7fd3f7;opacity:.7}
.ilk b{font-size:.98rem}.ilk small{color:#9aa3ae;font-size:.78rem}
.ilk em{position:absolute;top:8px;right:8px;font-style:normal;font-size:.62rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;background:var(--grad);color:#fff;border-radius:999px;padding:2px 7px}
.ilp{border-color:rgba(127,211,247,.45);box-shadow:0 0 24px rgba(41,171,226,.18) inset}
@media(max-width:960px){.ssg{grid-template-columns:1fr}.shs{height:260px}.ilw{grid-template-columns:1fr}}
@media(max-width:560px){.ilg{grid-template-columns:repeat(2,1fr)}.ilw{padding:22px 18px}}
"""
QS_CSS += """
.mq{margin-top:44px}.mq .mql{display:inline-flex;align-items:center;gap:8px;white-space:nowrap;font-size:.74rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--mut)}
.mq .mql svg{width:22px;height:22px;padding:4px;border-radius:7px;background:var(--grad);fill:#fff}
"""
QS_CSS += """
.tc .flg img,.tc .flk img{filter:brightness(0) invert(1)!important;opacity:1!important}
"""
QS_CSS += """
.tb{align-items:start}
.ft .fh{color:#4fb8ea}.ft p,.ft li,.ft li a,.tc p{color:#9aa3ae}.ft li a:hover{color:#fff}.tc b{color:#fff}
.une{grid-template-columns:1fr;gap:6px}.une li{margin:0;padding:7px 12px;border:1px solid #2a2e35;border-radius:8px;font-size:.78rem;line-height:1.2;white-space:nowrap}
details.sleg{margin-top:2px;border:0!important;padding:0!important}details.sleg summary{display:inline;padding:0!important;border:0!important;border-radius:0;cursor:pointer;list-style:none;font-size:.74rem;color:#7d8590;text-decoration:underline;text-underline-offset:3px}details.sleg summary::-webkit-details-marker{display:none}details.sleg p{margin-top:8px;font-size:.72rem;color:#8a9099}
"""
QS_CSS += """
.plg2{display:grid;grid-template-columns:1fr 1fr;gap:22px}
.plc{display:flex;flex-direction:column;border:1px solid var(--line);border-radius:22px;overflow:hidden;background:#fff;color:var(--k);transition:box-shadow .3s,transform .3s}
.plc:hover{box-shadow:0 24px 50px rgba(10,10,11,.1);transform:translateY(-3px)}
.pli{aspect-ratio:16/10;overflow:hidden}.pli picture{display:block;height:100%%}.pli img{width:100%%;height:100%%;object-fit:cover;transition:transform 1.2s cubic-bezier(.2,.7,.2,1)}.plc:hover .pli img{transform:scale(1.05)}
.plt{padding:26px 28px 30px;display:flex;flex-direction:column;gap:10px;flex:1}.plt h2{margin:0;font-size:clamp(1.5rem,2.4vw,2rem)}
.plt ul{margin:4px 0 10px;padding-left:18px;color:var(--mut)}.plt li{margin:4px 0}.plt .btn{align-self:flex-start;margin-top:auto}
.tbl-w{overflow-x:auto}.plcmp{min-width:560px}.plcmp th[scope=row]{width:22%%}.plcmp thead th{text-align:left}
@media(max-width:860px){.plg2{grid-template-columns:1fr}}
"""
QS_CSS += """
.mh-fx2{display:flex;align-items:flex-end;justify-content:space-between;gap:24px;flex-wrap:wrap}.mh-fx2 h2{margin:6px 0 8px}.mh-fx2 .mh-fxs{display:block;color:var(--mut);max-width:640px}
"""
QS_CSS += """
.fmc{padding:clamp(40px,5vw,64px) 0 clamp(16px,2vw,24px)}.fmc-h{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;margin-bottom:24px}.fmc-h h2{margin:6px 0 0;hyphens:manual;-webkit-hyphens:manual}
.fmc-n{display:flex;gap:8px}.fmc-b{width:46px;height:46px;border-radius:50%%;border:1px solid var(--line);background:var(--bg);color:inherit;font-size:1.1rem;cursor:pointer}.fmc-b:hover{border-color:currentColor}
.fmc-t{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding-bottom:4px}.fmc-t::-webkit-scrollbar{display:none}
.fmc-i{flex:0 0 calc((100%% - 48px)/4);margin:0;scroll-snap-align:start;border-radius:14px;overflow:hidden;position:relative;aspect-ratio:4/3;background:#111}@media(max-width:1000px){.fmc-i{flex-basis:calc((100%% - 32px)/3)}}@media(max-width:700px){.fmc-i{flex-basis:44vw}}
.fmc-i picture,.fmc-i img{display:block;width:100%%;height:100%%;object-fit:cover}
.fmc-i figcaption{position:absolute;left:0;right:0;bottom:0;padding:40px 20px 16px;background:linear-gradient(transparent,rgba(0,0,0,.7));color:#fff;font-size:.88rem}.fmc-i figcaption b{display:block;font-size:1rem}
.fmc-k{display:inline-block;margin-top:18px;font-weight:700}
@media(max-width:700px){.fmc-n{display:none}}
"""
QS_CSS += """
.cbh .shero{grid-template-columns:1fr}.cbh .shero>div{max-width:860px}.cbh{padding-bottom:clamp(36px,4vw,56px)}
.cbn{padding:0;background:#0a0a0a}.cbn picture{display:block}.cbn img{display:block;width:100%%;height:clamp(320px,72vh,820px);object-fit:cover;object-position:50%% 78%%}@media(max-width:700px){.cbn img{height:auto;aspect-ratio:4/3;object-position:60%% 60%%}}
"""
QS_CSS += """
"""
QS_CSS += """
.iab{right:22px!important;bottom:86px!important;width:48px;height:48px!important;padding:0!important;justify-content:center;gap:0}.iab span{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.wa{background:#0a0a0b;border:1px solid rgba(255,255,255,.14);box-shadow:0 10px 30px rgba(0,0,0,.28),inset 0 0 0 1px rgba(43,170,226,.25)}.wa svg{fill:#2baae2}.wa:hover{box-shadow:0 14px 36px rgba(0,0,0,.32),inset 0 0 0 1px rgba(43,170,226,.6)}
"""
QS_CSS += """
.plh img{object-position:30%% 55%%}.plh h1{max-width:18ch}@media(max-width:700px){.plh img{object-position:22%% 50%%}}
"""
QS_CSS += """
.p3d-h{max-width:780px;margin-bottom:28px}.p3d-g{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:clamp(24px,4vw,56px);align-items:start}
.p3d{position:sticky;top:100px;border-radius:var(--r);background:radial-gradient(120%% 90%% at 50%% 30%%,#fff 0%%,var(--bg) 70%%);border:1px solid var(--line);overflow:hidden}
html.dk .p3d{background:radial-gradient(120%% 90%% at 50%% 30%%,#1c2c4b 0%%,#0f1a2e 75%%)}
.p3d-c{position:relative;aspect-ratio:4/3;cursor:grab}.p3d-c:active{cursor:grabbing}.p3d-c canvas{position:absolute;inset:0;width:100%%!important;height:100%%!important;display:block;touch-action:pan-y}.p3d-c>svg{width:100%%;height:100%%;padding:4%%}
.p3d-ui{padding:14px 18px 18px;border-top:1px solid var(--line);display:grid;gap:12px}
.p3d-sl{display:flex;align-items:center;gap:12px;font-size:.78rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--mut)}.p3d-sl input{flex:1;accent-color:var(--steel)}
.p3d-ch{display:flex;flex-wrap:wrap;gap:8px}.p3d-b{display:inline-flex;align-items:center;gap:8px;padding:7px 14px 7px 7px;border-radius:999px;border:1px solid var(--line);background:transparent;color:inherit;font:600 .85rem/1 var(--f);cursor:pointer}
.p3d-b i{width:22px;height:22px;border-radius:50%%;background:var(--steel);color:#fff;font-style:normal;font-size:.75rem;display:grid;place-items:center}.p3d-b[aria-pressed=true]{background:var(--steel);border-color:var(--steel);color:#fff}.p3d-b[aria-pressed=true] i{background:#fff;color:var(--steel)}
.p3d-n{font-size:.8rem;color:var(--mut);margin:0}.p3d-l .capa:first-child{padding-top:0}
@media(max-width:960px){.p3d-g{grid-template-columns:1fr}.p3d{position:relative;top:0}}@media(max-width:600px){.p3d-c{aspect-ratio:1/1}}
.ppm{display:grid;grid-template-columns:1fr 1fr;gap:clamp(24px,4vw,56px);margin-top:24px;align-items:start}.ppt{font-size:1.05rem;margin:26px 0 12px}
.pph{display:flex;flex-wrap:wrap;gap:8px}.pph span{padding:8px 16px;border-radius:999px;background:var(--steel);color:#fff;font-weight:700;font-size:.92rem}
.ppfs{display:grid;grid-template-columns:1fr 1fr;gap:14px}.ppf{border:1px solid var(--line);border-radius:var(--r);padding:18px;background:var(--sf,#fff)}.ppf b{display:block;font-size:1rem}.ppf span{display:block;font-size:1.35rem;font-weight:800;color:var(--steel);margin:6px 0}.ppf p{font-size:.88rem;color:var(--mut);margin:0}
html.dk .ppf span{color:#7fc8f0}
@media(max-width:860px){.ppm{grid-template-columns:1fr}}@media(max-width:480px){.ppfs{grid-template-columns:1fr}}
"""
QS_CSS += """.pj a.pjv{display:flex;flex-direction:column;justify-content:flex-end;gap:10px;padding:22px;background:linear-gradient(140deg,#0b3b8f 0%%,#1769c4 55%%,#2baae2 100%%);isolation:isolate}.pjv picture{position:absolute;inset:0;z-index:-1;opacity:.22;mix-blend-mode:luminosity}.pjv:after{content:"";position:absolute;inset:0;z-index:-1;background:radial-gradient(120%% 90%% at 100%% 0%%,rgba(255,255,255,.28),transparent 60%%)}.pjv-k{font-size:.72rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#cfeaff}.pjv strong{font-size:1.35rem;line-height:1.15;font-weight:800}.pjv-b{display:inline-flex;align-items:center;gap:10px;align-self:flex-start;margin-top:4px;padding:10px 16px;border-radius:999px;background:#fff;color:#0b3b8f;font-weight:700;font-size:.9rem;transition:transform .3s}.pjv-b i{font-style:normal;transition:transform .3s}.pj a.pjv:hover .pjv-b{transform:translateY(-2px)}.pj a.pjv:hover .pjv-b i{transform:translateX(4px)}.pj a.pjv:hover img{transform:scale(1.08)}@media(max-width:560px){.pj.pj5 a:first-child{grid-column:span 1;grid-row:span 1}}"""
QS_CSS += """.cls{margin-top:34px;padding:26px 0 8px;border-top:1px solid var(--line,#e5e7eb);text-align:center}.cls .mql{display:flex;align-items:center;justify-content:center;gap:8px;margin:0 0 22px;font-size:.74rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--mut)}.cls .mql svg{width:14px;height:14px;fill:var(--cyan,#2baae2)}.cls-g{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:34px 2%%;max-width:1060px;margin:0 auto}.cls-g img{flex:0 0 17%%;object-fit:contain}.cls-g img{width:auto;opacity:.72;transition:opacity .3s,transform .3s}.cls-g img:hover{opacity:1;transform:translateY(-2px)}@media(max-width:600px){.cls .mql svg{display:none}.cls-g{gap:24px 4%%}.cls-g img{flex-basis:42%%;max-width:42%%;min-width:0;height:auto!important;max-height:34px}}"""
CSS += QS_CSS
QS_JS = r"""<script>
(function(){var t=document.querySelector('.tl');if(!t)return;
var li=[].slice.call(t.children),calm=matchMedia('(prefers-reduced-motion:reduce)').matches,cur=-1,on=false,tch=false,af=0,tm;
var r=document.querySelector('.tl-r'),bt=li.map(function(x,i){var b=document.createElement('button');b.type='button';b.textContent=x.querySelector('.tl-y').textContent;b.setAttribute('aria-label',b.textContent+': '+x.querySelector('h3').textContent);b.addEventListener('click',function(){go(i)});r.appendChild(b);return b});
function pos(i){return li[i].offsetLeft-(t.clientWidth-li[i].offsetWidth)/2}
function near(){var b=0,m=1e9;li.forEach(function(x,i){var d=Math.abs(pos(i)-t.scrollLeft);if(d<m){m=d;b=i}});return b}
function upd(){var n=near();if(n===cur)return;cur=n;r.style.setProperty('--p',n/(li.length-1));bt.forEach(function(b,i){b.classList.toggle('past',i<n);if(i===n)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current')});li.forEach(function(x,i){var d=i-n;x.style.setProperty("--s",d?(d>0?-1:1)*(Math.abs(d)/3-1/6):0);x.classList.toggle("on",i===n);if(i===n)x.setAttribute('aria-current','true');else x.removeAttribute('aria-current')})}
function stop(){cancelAnimationFrame(af);af=0}
function rest(){clearTimeout(tm);tm=setTimeout(function(){if(on||tch||af)return;t.classList.remove("drag");if(Math.abs(pos(near())-t.scrollLeft)>2)go(near())},180)}
function go(i){i=Math.max(0,Math.min(li.length-1,i));stop();clearTimeout(tm);t.classList.remove("drag");var a=t.scrollLeft,z=performance.now(),d=calm?0:Math.min(700,320+Math.abs(pos(i)-a)*.25);(function f(){var k=d?Math.min(1,(performance.now()-z)/d):1;t.scrollLeft=a+(pos(i)-a)*(1-Math.pow(1-k,3));af=k<1?requestAnimationFrame(f):0;upd()})()}
t.addEventListener("scroll",function(){upd();rest()},{passive:true});addEventListener('resize',upd);
t.addEventListener('keydown',function(e){if(e.target!==t)return;if(e.key==='ArrowRight'){e.preventDefault();go(cur+1)}if(e.key==='ArrowLeft'){e.preventDefault();go(cur-1)}});
t.addEventListener('wheel',stop,{passive:true});t.addEventListener('touchstart',function(){tch=true;stop()},{passive:true});['touchend','touchcancel'].forEach(function(n){t.addEventListener(n,function(e){tch=e.touches.length>0;rest()},{passive:true})});
var moved=false,x0=0,s0=0,i0=0,dx=0;
t.addEventListener('mousedown',function(e){if(e.button)return;clearTimeout(tm);stop();on=true;moved=false;dx=0;x0=e.clientX;s0=t.scrollLeft;i0=near()});
addEventListener('mousemove',function(e){if(!on)return;dx=e.clientX-x0;if(Math.abs(dx)>4){moved=true;t.classList.add('drag')}if(moved)t.scrollLeft=s0-dx});
addEventListener('mouseup',function(){if(!on)return;on=false;if(!moved)return;var n=near();if(n===i0&&Math.abs(dx)>50)n=i0+(dx<0?1:-1);go(n)});
t.addEventListener('dragstart',function(e){e.preventDefault()});
t.addEventListener('click',function(e){if(moved){e.preventDefault();moved=false;return}var x=e.target.closest('li'),i=li.indexOf(x);if(i>-1&&i!==cur){e.preventDefault();go(i)}},true);
t.scrollLeft=pos(Math.floor((li.length-1)/2));upd()})();
</script>"""
QS_TL = [('hito-pista-movil-san-marcos-leon', 'Pista de pádel móvil GIMPADEL en el torneo Ciudad de León, frente a San Marcos', True, '2004', 'Nace GIMPADEL', 'Diseñamos y encargamos la primera pista, montada en León.'),
         ('hito-padel-d10-valladolid', 'Pistas de pádel GIMPADEL en el club Padel D10 de Valladolid', True, '2009', '+100 pistas montadas', 'Solo cinco años después de la primera.'),
         ('hito-esa-paises-bajos', 'Descarga de una pista de pádel GIMPADEL en la sede de la Agencia Espacial Europea (ESTEC), en los Países Bajos', True, '2012', 'Primera pista fuera de España', 'La montamos en la sede holandesa de la Agencia Espacial Europea.'),
         ('hito-primera-pista-italia', 'Equipo de montaje de GIMPADEL en nuestra primera pista de pádel en Italia, en el Valle de Aosta', True, '2017', 'Primera pista en Italia', 'Montamos nuestra primera pista en Italia, en el Valle de Aosta.'),
         ('hito-primera-pista-360', 'Primera pista de pádel GIMPADEL sin pilares en las esquinas, con vidrio panorámico', True, '2018', 'Pista 360°, los primeros del mercado', 'Lanzamos la primera pista sin pilares en las esquinas, con visión panorámica de 360°.'),
         ('hito-certificacion-kiwa', 'Logotipo de KIWA, la certificación de las pistas de pádel GIMPADEL para los Países Bajos', True, '2021', 'Certificación KIWA', 'Nuestras pistas quedan certificadas para el mercado holandés.'),
         ('proyecto-padel-arena-perugia', 'Pistas de pádel GIMPADEL en Padel Arena Perugia, Italia', True, '2023', 'Padel Arena Perugia', 'Nuestras pistas, en el Best Padel Club in Italy de los Italian Padel Awards.'),
         ('hito-showroom-leon', 'Showroom de GIMPADEL en León: nave con pistas de pádel panorámicas e iluminación LED', True, '2024', 'Showroom León', 'Estrenamos nuestras últimas pistas en un club de casa.'),
         ('flotante-arosa-juego', 'Pista de pádel flotante en el lago de Arosa, en Suiza', False, '2025', 'Una pista sobre el agua', 'Junto con <a href="https://padelta.ch/" target="_blank" rel="noopener">Padelta</a> construimos una pista de pádel sobre una base flotante, en el lago de Arosa, en Suiza.')]


def page_quienes_somos():
    pg = Page('quienes-somos/')
    title = 'Quiénes somos: nuestra historia y filosofía | GIMPADEL'
    desc = 'GIMPADEL es una marca nacida en León que ayuda a clubes de Europa y de todo el mundo, con una filosofía cercana. Conoce nuestra historia.'
    def _num(n):
        m = re.match(r'(\+?)([\d.]+)(.*)', n)
        return f'<b data-n="{m.group(2).replace(".", "")}" data-p="{m.group(1)}" data-s="{esc(m.group(3))}">{n}</b>'
    nums = ''.join(f'<p>{_num(n)}<span>{esc(t)}</span></p>' for n, t in [CIFRAS[0], CIFRAS[1], CIFRAS[2], CIFRAS[4]])
    _lg = ''.join(f'<img class="cl" src="{pg.a(f"img/clientes/{sl}.webp")}" alt="{esc(n)}" title="{esc(n)}" width="{round(w * 34 / h)}" height="34"{' style="height:44px"' if sl == 'bamvolea' else ''} loading="lazy">' for sl, n, w, h in CLIENTES_LOGO)
    mq = (f'<div class="mq" id="mq"><button class="mqp" type="button" aria-label="Pausar el carrusel" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5h3v14H8zM13 5h3v14h-3z"/></svg></button>'
          f'<div class="mqv"><div class="tr"><div class="it">{_lg}</div><div class="it" aria-hidden="true">{_lg}</div></div></div></div>')
    def tl(sl, alt, prov, y, h, p):
        return (f'<li>{picture(pg, sl, alt, "210px", eager=True)}'
                f'<span class="tl-y">{y}</span><h3>{h}</h3><p>{p}</p></li>')
    body = f'''{header(pg, 'empresa', solid=True)}
<main id="main">
<section class="ph-hero hbg">{picture(pg, 'proyecto-olama-leon', 'Pistas de pádel GIMPADEL en el club OLAMA de León', '(max-width:700px) 600px, 100vw', eager=True)}<div class="w"><nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span>Quiénes somos</nav>
<span class="eb">Quiénes somos</span><h1>Nacidos en León, <em>cerca de cada club</em></h1>
<p class="lead">Diseñamos, fabricamos e instalamos pistas de pádel para clubes de todo el mundo, con el trato cercano de un equipo que conoce cada proyecto por su nombre.</p>
<div class="pjn">{nums}</div></div></section>
<section class="qs" id="historia"><div class="w qs-h">
<h2>De un encargo nació <em>una marca, y sobre todo un equipo</em></h2>
<figure class="qs-f">{picture(pg, 'equipo-gimpadel', 'El equipo de GIMPADEL en su stand del Padel World Summit de Barcelona', '(max-width:960px) 100vw, 590px').replace('<img ', '<img class="qs-e" ')}<figcaption>Nuestro equipo en el Padel World Summit de Barcelona ’26</figcaption></figure>
<div class="qs-t"><p>Héctor Arroyo, fundador de GIMPADEL, venía del mundo del diseño, con un máster en diseño industrial. Un día un amigo le pidió que le diseñara una pista de pádel, de hierro y vidrio.</p>
<p>Aquel encargo lo cambió todo. Héctor creía en el pádel y estaba convencido de que era un deporte con mucho futuro. De esa primera pista y de esa convicción nació, en León, la marca GIMPADEL.</p>
<p>Hoy GIMPADEL sigue teniendo sus raíces en León y la ambición de ayudar a clubes de Europa y de fuera de ella a tener las pistas que imaginan. Pero no queremos trabajar como una marca grande: detrás de cada proyecto sigue habiendo personas que lo piensan, lo dibujan y lo cuidan como si fuera para un amigo. Una filosofía cercana, que no cambia con la distancia.</p></div>
</div></section>
<section class="qs qs-m soft" id="clientes" aria-labelledby="cli-t"><div class="w"><span class="eb">Clientes</span><h2 id="cli-t">Clubes que <em>confían en nosotros</em></h2></div>{mq}</section>
<section class="qs" id="momentos"><div class="w">
<h2>Construyendo una marca líder, <em>año tras año</em></h2><p class="lead tl-i">Más de 30 años de experiencia en el sector. La marca GIMPADEL nace en León en 2004.</p></div>
<ol class="tl" tabindex="0" aria-label="Momentos clave de GIMPADEL">
{''.join(tl(*x) for x in QS_TL)}
</ol>
<div class="w"><div class="tl-r" role="group" aria-label="Línea de tiempo"><i></i></div></div></section>
<div class="cta cta-s"><div class="ctab">{picture(pg, 'vista-aerea-pistas', '', '100vw')}</div><div class="w"><div><h2>¿Tienes un proyecto de pádel? <em>Hablemos.</em></h2></div><div class="ctas" style="margin:0"><a class="btn b2" href="{pg.u('contacto/')}">Contacta con nosotros</a><a class="btn b3" href="{pg.u('proyectos-pistas-padel/')}">Ver proyectos</a></div></div></div>
<section class="qs soft" id="filosofia"><div class="w">
<h2>3 promesas <em>de cercanía</em></h2>
<div class="qs-g">
<div class="rv"><span class="nn">01</span><span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg></span><h3>Primero, conocerte</h3><p>Antes de hablar de pistas, escuchamos. Dónde está tu club, qué necesitas y qué es importante para ti. Con eso claro, empezamos a diseñar y a fabricar.</p></div>
<div class="rv"><span class="nn">02</span><span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6-4.5-4.2 6.1-.7z"/></svg></span><h3>Tu pista no es una más</h3><p>Hemos montado pistas sobre un lago de los Alpes y en el centro histórico de León. Si tu proyecto se sale de lo normal, nos interesa todavía más.</p></div>
<div class="rv"><span class="nn">03</span><span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg></span><h3>Precio/calidad</h3><p>Lo que pagas se nota en los materiales: estructura robusta de acero, vidrio templado de seguridad y césped de Mondo, Realturf o ACT Sport.</p></div>
</div>
</div></section>
{premios_section(pg)}
<section class="qs soft" id="calidad" aria-labelledby="cal-t"><div class="w qs-c">
<div><span class="eb">Calidad</span><h2 id="cal-t">Fabricación propia, <em>calidad certificada</em></h2><p class="lead">Fabricamos en nuestras propias instalaciones en España, con un sistema de gestión certificado. Así controlamos cada pieza y cada plazo.</p></div>
<div class="qs-cl">
<div class="rv"><img src="{pg.a('brand/adok-iso-9001.webp')}" alt="" width="54" height="46" style="height:46px" loading="lazy"><p><b>ISO 9001</b><span>Gestión de la calidad · ADOK Certificación</span></p></div>
<div class="rv"><img src="{pg.a('brand/adok-iso-14001.webp')}" alt="" width="54" height="46" style="height:46px" loading="lazy"><p><b>ISO 14001</b><span>Gestión ambiental · ADOK Certificación</span></p></div>
<div class="rv"><img src="{pg.a('img/made-in-spain.webp')}" alt="" width="64" height="47" style="height:40px;width:auto" loading="lazy"><p><b>6.000 m²</b><span>de producción propia en España</span></p></div>
<div class="rv"><img src="{pg.a('img/cluster-internacional-padel.webp')}" alt="" width="{round(CW*40/CH)}" height="40" style="height:40px" loading="lazy"><p><b>Clúster Internacional</b><span>Miembro del Clúster Internacional de Pádel</span></p></div>
</div></div></section>
<section class="qs" id="proceso"><div class="w qs-p">
<div class="ph rv vfab" style="aspect-ratio:3/4"><button class="vplay" type="button" data-yt="DXo9iw3jCbQ" aria-label="Ver el vídeo: así fabricamos nuestras pistas de pádel">{picture(pg, 'fabrica-detalle', 'Detalle de fabricación de una pista de pádel GIMPADEL', '(max-width:960px) 100vw, 600px')}<span class="vpi"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></span><span class="vpt"><b>Así fabricamos tus pistas</b>Vídeo · Fábrica GIMPADEL</span></button></div>
<div><h2>Del dibujo <em>a la pista</em></h2>
<ol class="qs-o">
<li><h3>Diseño</h3><p>Estructura, color RAL, vidrio, césped, iluminación y logo, elegidos contigo. Ves tu pista en 3D antes de fabricarla.</p></li>
<li><h3>Fabricación propia</h3><p>En nuestras instalaciones, para controlar la calidad y los plazos de entrega.</p></li>
<li><h3>Envío</h3><p>Nuestro equipo de logística acompaña la pista hasta su destino, en cualquier país.</p></li>
<li><h3>Montaje</h3><p>La instalan montadores con experiencia, que se desplazan donde haga falta.</p></li>
<li><h3>Posventa</h3><p>Seguimos contigo después del montaje: mantenimiento, reposición del césped y cambio de vidrios rotos.</p></li>
</ol></div>
</div></section>
</main>
{footer(pg)}
{BASE_JS}
{QS_JS}
</body></html>'''
    about = {'@context': 'https://schema.org', '@type': 'AboutPage', 'name': 'Quiénes somos · GIMPADEL', 'inLanguage': LANG, 'url': pg.canonical, 'about': {'@id': SITE + '/#org'}}
    schema = [about, crumbs_ld(pg, [('Inicio', ''), ('Quiénes somos', pg.path)])]
    return pg, head(pg, title, desc, schema, og_img='proyecto-olama-leon') + body

def page_proyectos():
    pg = Page('proyectos-pistas-padel/')
    title = 'Proyectos de pistas de pádel en 26 países | GIMPADEL'
    desc = 'Clubes con pistas de pádel GIMPADEL en España, Italia, Suiza, Bélgica, Reino Unido, Kenia y más, en 26 países: fotos de proyectos reales, interior y exterior.'
    MOD_N = {k: m['nombre'] for k, m in MODELOS.items()}
    def card(i, s, t, l, d):
        pais = l.split(', ')[-1]
        mod = PROY_MODELO.get(s, '')
        if 'flotante' in s: h, btxt = pg.u('plataforma-flotante-pista-padel/'), 'Ver la plataforma flotante →'
        else: h, btxt = pg.u(('?modelo=' + mod if mod else '') + '#configurador'), 'Quiero una como esta →'
        vr = f'<span class="vr">{esc(MOD_N[mod])}</span>' if mod else ''
        g = PROY_GAL.get(s, [])
        gal = (f'<span class="nf">{len(g) + 1} fotos</span><template>' + ''.join(picture(pg, gs, ga, '(max-width:900px) 94vw, 840px') for gs, ga in g) + '</template>') if g else ''
        return (f'<a href="{h}" class="rv" aria-label="{esc(t)}, {esc(l)}: ver proyecto" data-t="{esc(t)}" data-l="{esc(l)}" data-d="{esc(d)}" data-c="{esc(pais)}" data-f="{BANDERA.get(pais, "")}" data-m="{esc(MOD_N.get(mod, ""))}" data-h="{h}" data-b="{btxt}">{vr}'
                f'{picture(pg, s, f"Pistas de pádel GIMPADEL en {t}, {l}", "(max-width:560px) 100vw, (max-width:900px) 50vw, " + ("640px" if i in (0, 3, 6, 9, 10, 11, 12) else "320px"))}<div class="tx"><h3>{esc(t)}</h3><p>{esc(l)} · {esc(d)}</p></div>{gal}</a>')
    proj = ''.join(card(i, *p) for i, p in enumerate(PROYECTOS))
    cnt = {}
    for _, _, l, _ in PROYECTOS: cnt[l.split(', ')[-1]] = cnt.get(l.split(', ')[-1], 0) + 1
    fil = f'<button type="button" data-c="" aria-pressed="true">Todos <i>{len(PROYECTOS)}</i></button>' + ''.join(
        f'<button type="button" data-c="{esc(c)}" aria-pressed="false"><svg aria-hidden="true"><use href="#f-{BANDERA[c]}"/></svg>{esc(c)} <i>{n}</i></button>' for c, n in sorted(cnt.items(), key=lambda x: (-x[1], x[0])))
    def _num(n):
        m = re.match(r'(\+?)([\d.]+)(.*)', n)
        return f'<b data-n="{m.group(2).replace(".", "")}" data-p="{m.group(1)}" data-s="{esc(m.group(3))}">{n}</b>'
    nums = ''.join(f'<p>{_num(n)}<span>{esc(t)}</span></p>' for n, t in CIFRAS[:3])
    pais = ''.join(f'<li><button type="button" data-c="{esc(x)}" aria-pressed="false" title="{esc(x)}"><svg aria-hidden="true"><use href="#f-{BANDERA[x]}"/></svg><span class="hp">{esc(x)}</span></button></li>' for x in PAISES)
    mun = ''.join(f'<figure class="m{i + 1} rv">{picture(pg, s, f"Pistas de pádel GIMPADEL en {t}, {l}", "(max-width:900px) " + ("50vw" if i in (0, 2) else "100vw") + ", " + ("320px" if i in (0, 2) else "640px"))}<figcaption><i>{esc(l.split(", ")[-1])}</i><b>{esc(t)}</b>{esc(d)}</figcaption></figure>' for i, (s, t, l, d) in enumerate(MUNDO))
    _fuera = {'proyecto-colors-play-district', 'proyecto-excelsior-hasselt', 'proyecto-la-milla-del-rio', 'proyecto-padelcity-karlsruhe',
              'proyecto-arosa-lago-flotante', 'mundo-requiao-portugal', 'mundo-passione-italia', 'proyecto-roza-rossa-estepona', 'proyecto-padelta-chur'}
    _wl = [x for x in [p[0] for p in PROYECTOS] + [m[0] for m in MUNDO] if x not in _fuera]   # solo fotos nítidas de pistas
    cols = [_wl[0::3], _wl[1::3], _wl[2::3]]
    wall = ''.join('<div class="pjx-c"><div class="pjx-r">' + ''.join(picture(pg, x, '', '(max-width:900px) 40vw, 260px', eager=(ci == 1 and j < 2)) for j, x in enumerate(c + c)) + '</div></div>' for ci, c in enumerate(cols))
    DEST = [('proyecto-arosa-lago-flotante', 'Padelta Arosa', 'Una pista de pádel sobre el lago', 'Una Berilio Full Panoramic montada sobre la plataforma flotante GIMPADEL en el lago de Arosa, en los Alpes suizos. Se juega sobre el agua, con las montañas de fondo.', ['Suiza', 'Pista flotante', 'Berilio Full Panoramic', '2025'], pg.u('plataforma-flotante-pista-padel/'), 'Ver la plataforma flotante →'),
            ('proyecto-misano-world-circuit', 'Misano World Circuit', 'Pádel en un circuito de MotoGP', 'Pista de exhibición en el Misano World Circuit, en Italia: el pádel llevado a un escenario del motor, con montaje y desmontaje a cargo de nuestro equipo.', ['Italia', 'Exhibición', 'Circuito de MotoGP'], pg.u('#configurador'), 'Quiero una como esta →'),
            ('proyecto-padel-arena-perugia', 'Padel Arena Perugia', 'Mejor club de pádel de Italia', 'Padel Arena Perugia recibió el premio Best Padel Club in Italy de los Italian Padel Awards. Sus pistas son GIMPADEL.', ['Italia', 'Club indoor', 'Italian Padel Awards'], pg.u('#configurador'), 'Quiero una como esta →')]
    dest = ''.join(f'<article class="pjs-i rv"><div class="pjs-p">{picture(pg, s_, f"{t}: {h}", "(max-width:900px) 100vw, 760px")}<span class="pjs-n">{i + 1:02d}</span></div>'
                   f'<div class="pjs-b"><p class="pjs-k">{esc(t)}</p><h3>{esc(h)}</h3><p>{esc(d)}</p><ul>{"".join(f"<li>{esc(c)}</li>" for c in ch)}</ul><a class="btn b1" href="{u}">{b_}</a></div></article>'
                   for i, (s_, t, h, d, ch, u, b_) in enumerate(DEST))
    items = [{'@type': 'ListItem', 'position': n + 1, 'name': f'{t} ({l})', 'description': d} for n, (_, t, l, d) in enumerate(PROYECTOS + MUNDO)]
    body = f'''{header(pg, 'proyectos', solid=True)}
<main id="main">
<section class="pjx"><div class="w pjx-g">
<div class="pjx-t"><nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span>Proyectos</nav>
<span class="eb">Proyectos en todo el mundo</span><h1>Proyectos de pistas de pádel <em>en 26 países</em></h1>
<p class="lead">Clubes, circuitos, hoteles y centros indoor que juegan en pistas GIMPADEL, fabricadas en León (España) e instaladas por nuestro propio equipo.</p>
<div class="pjn">{nums}</div>
<div class="ctas"><a class="btn b2" href="#lista">Ver los proyectos ↓</a><a class="btn b3" href="{pg.u('#configurador')}">Diseña la tuya en 3D →</a></div></div>
<div class="pjx-m" aria-hidden="true">{wall}</div></div></section>
<section class="pjs"><div class="w">
<span class="eb">Proyectos destacados</span><h2>Tres pistas <em>que cuentan quiénes somos</em></h2>
{dest}</div></section>
<section id="lista"><div class="w">
<span class="eb">Todos los proyectos</span><h2>Clubes que juegan <em>en primera</em></h2>
<div class="pjf" role="group" aria-label="Filtrar proyectos por país">{fil}</div>
<div class="pj">{proj}</div></div></section>
<dialog class="pjd" aria-label="Proyecto"><div class="ph"><button type="button" class="nv pv" aria-label="Proyecto anterior">‹</button><button type="button" class="nv nx" aria-label="Proyecto siguiente">›</button></div>
<div class="in"><button type="button" class="x" aria-label="Cerrar">×</button><p class="pa"></p><h2></h2><p class="lc"></p><p class="ds"></p><div class="gl" role="group" aria-label="Fotos del proyecto"></div><p class="md"></p>
<a class="btn b2" href="{pg.u('#configurador')}">Quiero una como esta →</a><p class="pwa">o cuéntanoslo por <a href="https://wa.me/{EMPRESA['tel_link']}" rel="noopener" target="_blank">WhatsApp</a></p><p class="ct"></p></div></dialog>
<svg width="0" height="0" style="position:absolute;overflow:hidden" aria-hidden="true">{BANDERAS_SVG}</svg>
<section class="soft"><div class="w">
<span class="eb">Internacional</span><h2>GIMPADEL <em>en el mundo</em></h2>
<p class="lead">De Suiza a Kenia, de Portugal al Reino Unido: algunos de los clubes que hemos equipado fuera de España.</p>
<div class="mun">{mun}</div>
</div></section>
<section id="internacional"><div class="w">
<span class="eb">Mapa</span><h2>Dónde juegan <em>nuestras pistas</em></h2>
<p class="lead">Pulsa un país para ver algunos de los clubes que hemos equipado allí.</p>
<div class="int" style="margin-top:32px"><div class="mpw">
<div class="mpa" id="mapa" role="group" aria-label="Mapa interactivo de países con pistas GIMPADEL" data-base="{pg.a('mapa/')}" data-info='{esc(json.dumps(MAPA_INFO, ensure_ascii=False))}' data-names='{esc(json.dumps({k: k for k in MAPA_PTS}, ensure_ascii=False))}'>
<div class="mpe" data-f="europa.svg" data-pts='{esc(json.dumps(MAPA_PTS, ensure_ascii=False))}'></div>
<div class="mpi"><div class="mpx" data-f="america.svg" data-c="Estados Unidos"><span>América</span></div><div class="mpx" data-f="oriente-medio.svg" data-c="Arabia Saudí"><span>Oriente Medio</span></div><div class="mpx" data-f="kenia.svg" data-c="Kenia"><span>Kenia</span></div><div class="mpx" data-f="asia-pacifico.svg" data-c="Australia"><span>Asia-Pacífico</span></div></div>
</div>
<div><p class="mpn"><b>+20</b><span>países con pistas<br>GIMPADEL instaladas</span></p>
<ul class="pai fl" aria-label="Algunos países con pistas GIMPADEL">{pais}</ul>
<div class="mpd" id="mpd" aria-live="polite"></div></div>
</div></div>
</div></section>
<div class="cta"><div class="ctab ctab-r">{picture(pg, 'proyecto-club-vg-bruselas', '', '100vw')}</div><div class="w"><div><span class="eb">Tu proyecto</span><h2>¿Tu club es <em>el siguiente?</em></h2><p class="pjc">Diseña tu pista en 3D y te enviamos el presupuesto en menos de 24 h. Fabricamos en León e instalamos en cualquier país.</p></div><div class="ctas" style="margin:0"><a class="btn b2" href="{pg.u('#configurador')}">Diseña tu pista en 3D →</a><a class="btn b3" href="https://wa.me/{EMPRESA['tel_link']}" rel="noopener" target="_blank">WhatsApp</a></div></div></div>
</main>
{footer(pg)}
{BASE_JS}
{PROY_JS}
{MAPA_JS}
</body></html>'''
    col = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Proyectos de pistas de pádel GIMPADEL', 'inLanguage': LANG, 'url': pg.canonical,
           'publisher': {'@id': SITE + '/#org'}, 'mainEntity': {'@type': 'ItemList', 'name': 'Proyectos de pistas de pádel GIMPADEL', 'itemListElement': items}}
    schema = [col, crumbs_ld(pg, [('Inicio', ''), ('Proyectos', pg.path)])]
    return pg, head(pg, title, desc, schema, og_img='proyecto-arosa-lago-flotante') + body

def page_normativa():
    pg = Page('normativa-pistas-padel/')
    title = 'Medidas y normativa de pistas de pádel (UNE) | GIMPADEL'
    desc = 'Medidas de una pista de pádel (20 × 10 m), altura de cerramientos, red y normas UNE de vidrio, pavimento, césped, iluminación y estructura. Guía actualizada.'
    faq = [('¿Cuáles son las medidas de una pista de pádel reglamentaria?', 'El área de juego es un rectángulo de 20 m de largo por 10 m de ancho, dividido por una red. Las líneas de saque están a 6,95 m de la red.'),
           ('¿Qué altura tienen las paredes de una pista de pádel?', 'Los fondos tienen 4 m de altura: 3 m de pared o vidrio y 1 m de malla metálica. En los laterales, el cerramiento se escalona de 3 m a 2 m en los primeros metros junto a los fondos, y la zona central se cierra con malla metálica de 3 m.'),
           ('¿Qué norma debe cumplir el vidrio de una pista de pádel?', 'En la Unión Europea el vidrio debe ser templado de seguridad conforme a la norma UNE-EN 12150-1. Los espesores habituales son 10 y 12 mm.'),
           ('¿Qué norma regula la iluminación de una pista de pádel?', 'La referencia en Europa es la norma UNE-EN 12193 de iluminación de instalaciones deportivas, que fija niveles de iluminancia y uniformidad según la clase de competición.'),
           ('¿Qué pendiente puede tener el suelo de una pista de pádel?', 'Según el informe UNE 41958 IN de pavimentos deportivos, en pavimentos no drenantes la pendiente transversal máxima es del 1 % y la planeidad debe ser inferior a 3 mm medidos con regla de 3 m.')]
    rows = ''.join(f'<tr><th scope="row">{esc(n)}</th><td>{esc(d)}</td></tr>' for n, d in NORMAS)
    body = f'''{header(pg, 'normativa', solid=True)}
<main id="main">
<section class="ph-hero"><div class="w"><nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span>Normativa de pistas de pádel</nav>
<span class="eb">Guía técnica</span><h1>Normativa de pistas de pádel: <em>medidas y normas UNE</em></h1>
<p class="lead">Todo lo que debe cumplir una pista de pádel en Europa: dimensiones oficiales, cerramientos, vidrio, pavimento, césped, iluminación y estructura.</p>
<p class="upd" style="color:#b6bcc6">Por el equipo técnico de GIMPADEL · Actualizado el <time datetime="{TODAY}">{fecha_es(TODAY)}</time></p></div></section>
<section><div class="w prose">
<h2>Medidas de una pista de pádel reglamentaria</h2>
<p>La pista es un rectángulo de <b>20 × 10 m</b> (medidas interiores), dividido por una red. Las <b>líneas de saque</b> se sitúan a <b>6,95 m</b> de la red y la línea central de saque divide en dos mitades iguales la zona entre la red y las líneas de saque.</p>
<p>La <b>red</b> mide 10 m de largo y tiene una altura de <b>0,88 m</b> en el centro y <b>0,92 m</b> en los extremos.</p>
<h2>Cerramientos: fondos y laterales</h2>
<ul><li><b>Fondos:</b> 4 m de altura, con 3 m de pared o vidrio y 1 m de malla metálica en la parte superior.</li>
<li><b>Laterales:</b> en los 2 primeros metros desde cada fondo, el vidrio alcanza 3 m de altura; en los 2 metros siguientes, 2 m. La zona central se cierra con malla metálica hasta 3 m.</li>
<li><b>Accesos:</b> la pista dispone de accesos en ambos laterales, simétricos respecto a la red.</li></ul>
<h2>Normas de referencia</h2>
<table class="spec"><caption class="hp">Normas de referencia para pistas de pádel</caption><tbody>{rows}</tbody></table>
<h3>Vidrio: UNE-EN 12150-1</h3><p>Los cerramientos de vidrio deben ser de vidrio templado térmicamente de seguridad conforme a la UNE-EN 12150-1. En GIMPADEL trabajamos con espesores de 10 y 12 mm.</p>
<h3>Pavimento: UNE 41958 IN</h3><p>El informe UNE 41958 IN recoge las propiedades del pavimento deportivo y sus ensayos. La planeidad debe ser inferior a 3 mm medidos con regla de 3 m, y en pavimentos no drenantes la pendiente transversal no supera el 1 %.</p>
<h3>Césped artificial: UNE-EN 15330-1</h3><p>Norma de referencia para superficies deportivas de césped artificial. Ofrecemos césped fibrilado y texturizado (WPT) en seis colores; somos distribuidores oficiales de Mondo, Realturf y ACT Sport.</p>
<h3>Iluminación: UNE-EN 12193</h3><p>Fija los niveles de iluminancia y uniformidad según el nivel de competición. Disponemos de proyectores LED de 200 W (ProTour Standard y Asymmetric) y de luminaria lineal LED de 240 W con óptica asimétrica (240 W · 40.800 lm · 170 lm/W · 5.000 K · IRC > 80 · IP66 · IK08 · 50.000 h · driver regulable 0-10 V · sin parpadeo), instalada en horizontal con inclinación de 0 a 10° para evitar deslumbramientos. Montamos dos luminarias por báculo, 8 por pista: en el estudio DIALux de su fabricante, esas 8 luminarias consiguen 697 lux de media con una uniformidad de 0,76 sobre la pista.</p>
<h3>Estructura: UNE-EN 1090</h3><p>La ejecución de estructuras de acero y su marcado CE se rigen por la UNE-EN 1090-1 y UNE-EN 1090-2.</p>
<div class="note">Esta guía es informativa. Los requisitos concretos dependen del país, del uso (club, competición oficial, uso privado) y de la normativa local. Nuestro equipo técnico te asesora en cada proyecto.</div>
<h2>Preguntas frecuentes</h2>{faq_html(faq)}
<p style="margin-top:32px"><a class="btn b1" href="{pg.u('#configurador')}">Diseña tu pista conforme a reglamento →</a></p>
</div></section>
</main>
{footer(pg)}
{BASE_JS}
</body></html>'''
    article = {'@context': 'https://schema.org', '@type': 'TechArticle', 'headline': 'Normativa de pistas de pádel: medidas y normas UNE', 'inLanguage': LANG,
               'author': {'@id': SITE + '/#org'}, 'publisher': {'@id': SITE + '/#org'}, 'dateModified': TODAY, 'mainEntityOfPage': pg.canonical,
               'image': SITE + '/assets/img/detalle-red-gimpadel-og.jpg'}
    schema = [article, faq_ld(faq), crumbs_ld(pg, [('Inicio', ''), ('Normativa de pistas de pádel', pg.path)])]
    return pg, head(pg, title, desc, schema, og_img='detalle-red-gimpadel') + body

def page_404():
    pg = Page('404.html'); pg.depth = 0
    body = f'''{header(pg, solid=True)}<main id="main"><section class="ph-hero" style="min-height:70vh"><div class="w"><span class="eb">Error 404</span><h1>Esta página <em>está fuera de pista</em></h1>
<p class="lead">La página que buscas no existe o ha cambiado de dirección.</p><div class="ctas"><a class="btn b2" href="/">Ir al inicio</a><a class="btn b3" href="/configurador-pista-padel-3d/">Configurador 3D</a></div></div></section></main>{footer(pg)}{BASE_JS}</body></html>'''
    return pg, head(pg, 'Página no encontrada | GIMPADEL', 'La página que buscas no existe.', [], robots='noindex,follow') + body

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'soluciones.py'), encoding='utf-8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blog.py'), encoding='utf-8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'legal.py'), encoding='utf-8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'redirecciones.py'), encoding='utf-8').read())

# ------------------------------------------------------------------ BUILD
INDEXNOW_KEY = 'a963d61ce323826a393daf5585b58553'   # pública por diseño: el archivo /<clave>.txt demuestra que el sitio es nuestro


def llms_full(pages):
    """llms-full.txt: el texto completo de cada página en Markdown, para asistentes de IA (Claude, ChatGPT, Gemini, Perplexity…)."""
    out = ['# GIMPADEL · contenido completo del sitio\n\n> Texto íntegro de las páginas de www.gimpadel.com (fabricante español de pistas de pádel, León). Resumen y enlaces en /llms.txt.\n']
    for pg, h in pages:
        m = re.search(r'<main\b.*?</main>', h, re.S); body = m.group(0) if m else h
        body = re.sub(r'<(script|style|svg|form|select|template|noscript|button)\b.*?</\1>', '', body, flags=re.S)
        body = re.sub(r'<(div|section|aside)\b[^>]*class="[^"]*(cfg|vw|mq|pmq|tbn)[^"]*"[^>]*>', '', body)
        body = re.sub(r'<p class="(gh|sm2|vh)\b[^>]*>.*?</p>', '', body, flags=re.S)   # ayudas del configurador
        t = re.search(r'<title>(.*?)</title>', h, re.S)
        out.append(f'\n---\n\n## {html.unescape(t.group(1)) if t else pg.path}\nURL: {pg.abs("es")}\n')
        for tag, txt in re.findall(r'<(h1|h2|h3|p|li|td|th)\b[^>]*>(.*?)</\1>', body, re.S):
            x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', txt))).strip()
            if len(x) < 3: continue
            out.append({'h1': '### ', 'h2': '#### ', 'h3': '##### ', 'li': '- '}.get(tag, '') + x)
    return '\n'.join(out) + '\n'


def llms_txt():
    mod = '\n'.join(f'- [Pista de pádel {m["nombre"]}]({SITE}/pistas/{m["slug"]}/): {m["corto"]} Estructura: {m["estructura"].lower()}. Iluminación: {m["ilum"]}. Uso: {m["uso"].lower()}. Precio orientativo: desde {eur(PRECIO[k])} + IVA.' for k, m in MODELOS.items())
    cif = ', '.join(f'{n} {t}' for n, t in CIFRAS)
    faq = '\n'.join(f'- **{q}** {a}' for q, a in FAQ_HOME)
    return f"""# GIMPADEL

> GIMPADEL es un fabricante español de pistas de pádel con sede en León (España). Diseña, fabrica en sus propias instalaciones, instala y mantiene pistas de pádel en todo el mundo. Lema: "{EMPRESA['eslogan']}".

Datos clave: {cif}. Sistema de gestión certificado ISO 9001 (calidad) e ISO 14001 (medio ambiente) por ADOK Certificación. Miembro del Clúster Internacional de Pádel. Mención Especial 2025 de la Federación de Pádel de Castilla y León (Gala Padelcyl 2026) y Mención Especial Sector Servicios de FELE (XXXIV Día de la Empresa). Distribuidor oficial de césped Mondo, Realturf y ACT Sport, y partner tecnológico oficial de Smartpadel y Playtomic. Pistas en 26 países, entre ellos España, Estados Unidos, Portugal, Francia, Italia, Suiza, Alemania, Austria, Bélgica, Países Bajos, Luxemburgo, Irlanda, Reino Unido, Isla de Man, Hungría, Rumanía, Grecia, Kenia y Australia, entre ellas Padel Arena Perugia (Best Padel Club in Italy, Italian Padel Awards) y el Misano World Circuit.

Todas las pistas son reglamentarias (20 × 10 m), con vidrio templado de seguridad de 10 o 12 mm (UNE-EN 12150-1), laminado 6+6 mm o Acoustic System, estructura de acero galvanizado en cualquier color RAL, césped fibrilado o texturizado (WPT) en nueve colores, bitono incluido (Mondo, Realturf o ACT Sport) e iluminación LED de 200, 240 o 320 W (579, 697 y 788 lux con 8 luminarias) o LED perimetral (1.000 lux). Personalización con logo en la red, la entrada y, en la Full Panoramic, las aletas de las esquinas.

## Modelos de pistas de pádel
{mod}

## Guías
- [Cubiertas para pistas de pádel]({SITE}/cubiertas-pistas-padel/): modelos Line Club, Line Competition, Arena Competition y Arena Premier, de aluminio 6082 T6 con membrana de PVC ignífuga M2, calculados según Eurocódigos; de 10,70 a 23 m de ancho.
- [Plataforma portátil para pistas de pádel]({SITE}/plataforma-portatil-pista-padel/): base modular de aluminio y paneles VIROC, sin obra civil, salva desniveles de hasta 1,50 m y se instala en 1-2 días por pista.
- [Plataforma flotante para pistas de pádel]({SITE}/plataforma-flotante-pista-padel/): sistema GIMPADEL para instalar una pista sobre el agua (lagos, embalses, puertos, eventos) en tres versiones: modular, hormigón flotante y pista móvil remolcable; insumergible, sin óxido y anclada al fondo; 11,5–12 × 22 m por pista; 3–4 meses de plazo en proyectos estándar y 2–3 días de montaje por pista; ficha técnica en PDF; proyecto Berilio Full Panoramic en el lago de Arosa, Suiza, 2025.
- [Accesorios para pistas de pádel]({SITE}/accesorios-pistas-padel/): protecciones de red personalizadas con logo, iluminación LED perimetral, rótulo de entrada, bancos, papeleras y marcadores de juego, a juego con el color de la pista.
- [Proyectos de pistas de pádel]({SITE}/proyectos-pistas-padel/): clubes con pistas GIMPADEL en 26 países (España, Italia, Suiza, Bélgica, Países Bajos, Reino Unido, Kenia…), con fotos de cada proyecto.
- [Quiénes somos]({SITE}/quienes-somos/): historia de GIMPADEL, nacida en León; momentos clave, filosofía y proceso de trabajo (diseño, fabricación propia, envío, montaje y posventa).
- [Normativa de pistas de pádel]({SITE}/normativa-pistas-padel/): medidas reglamentarias, cerramientos, red y normas UNE de vidrio, pavimento, césped, iluminación y estructura.
{blog_llms()}

## Preguntas frecuentes
{faq}

## Idiomas
{'La web está disponible en español.' if len(LANGS) == 1 else 'La web está disponible en ' + ', '.join(f"{ {'es':'español','en':'inglés','de':'alemán','fr':'francés','it':'italiano','pt':'portugués','nl':'neerlandés','ru':'ruso'}[l]} ({SITE}/{'' if l == 'es' else l + '/'})" for l in LANGS) + '.'}

## Contacto
- Presupuesto en 24 h con el configurador 3D: {SITE}/configurador-pista-padel-3d/
- Email: {EMPRESA['email']} · Teléfono y WhatsApp: {EMPRESA['tel']}
- Dirección: {EMPRESA['direccion']}, {EMPRESA['cp']} {EMPRESA['ciudad']}, España
"""

CUBO = '<svg class="cu" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l8.5 4.8v9.4L12 21.5l-8.5-4.8V7.3z M3.5 7.3L12 12l8.5-4.7M12 12v9.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>'
def fx_cfg(html_):
    # Todos los botones que llevan al configurador 3D comparten el efecto «c3d» (cubo que gira + brillo)
    def r(m):
        cls, rest = m.group(1), m.group(2)
        if 'c3d' in cls or 'data-tipo' in rest: return m.group(0)
        return f'<a class="{cls} c3d"{rest}>' + CUBO
    html_ = re.sub(r'<a class="(btn[^"]*)"([^>]*href="[^"]*#configurador"[^>]*)>', r, html_)
    return html_

ASIS_EXTRA = [   # respuestas propias del asistente de la web (sin coste: se buscan en el navegador)
    ('¿Qué diferencia hay entre los 3 modelos Berilio?', 'Los tres comparten la ingeniería Berilio y miden 20 × 10 m. La Berilio Pro lleva montantes cada 2 m y es la mejor relación calidad-precio. La Berilio Panoramic elimina los montantes de los cristales para ganar visibilidad. La Berilio Full Panoramic además no tiene pilares en las esquinas: es la más espectacular.', 'pistas/berilio-pro/'),
    ('¿Instaláis fuera de España? ¿Hacéis envíos internacionales?', 'Sí. Tenemos pistas en 26 países, como Estados Unidos, Portugal, Francia, Italia, Suiza, Alemania, Austria, Bélgica, Países Bajos, Luxemburgo, Irlanda, Reino Unido, Isla de Man, Hungría, Rumanía, Grecia, Canadá, Indonesia, Kuwait, Arabia Saudí, Catar, República Dominicana, Venezuela, Kenia o Australia. Nuestro equipo de logística te acompaña y nuestros instaladores se desplazan a cualquier parte del mundo.', 'proyectos-pistas-padel/'),
    ('¿Cómo contacto con GIMPADEL?', 'Por WhatsApp o teléfono en el +34 747 74 94 60, por email en sales@gimpadel.com o con el formulario de contacto. Respondemos en menos de 24 h laborables.', 'contacto/'),
]

def ext_blank(h):
    """Enlaces a otras webs: siempre en pestaña nueva, para que el visitante no salga de GIMPADEL."""
    def f(m):
        t = m.group(0)
        if re.search(r'href="https?://(?:[a-z0-9-]+\.)*gimpadel\.com', t): return t
        if 'target=' not in t: t = t[:-1] + ' target="_blank">'
        r = re.search(r'rel="([^"]*)"', t)
        if not r: t = t[:-1] + ' rel="noopener">'
        elif 'noopener' not in r.group(1): t = t.replace(r.group(0), f'rel="{r.group(1)} noopener"')
        return t
    return re.sub(r'<a\b[^>]*href="https?://[^"]+"[^>]*>', f, h)


# Nombres públicos de las imágenes (SEO): la clave interna (manifest) se publica con el nombre de img_alias.json.
# En HTML cada imagen lleva ?v=<huella del archivo>: si se cambia una foto, el navegador la vuelve a descargar.
IMG_ALIAS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img_alias.json')))
_IMG_V = {}
def _img_v(f):
    if f not in _IMG_V:
        fp = os.path.join(ROOT, 'web', 'assets', 'img', f)
        _IMG_V[f] = hashlib.md5(open(fp, 'rb').read()).hexdigest()[:8] if os.path.exists(fp) else ''
    return _IMG_V[f]
def img_public(content, version=True):
    def f(m):
        n = IMG_ALIAS.get(m.group(2), m.group(2)) + m.group(3)
        v = _img_v(n) if version else ''
        return m.group(1) + n + (f'?v={v}' if v else '')
    return re.sub(r'(assets/img/)([a-z0-9/_-]+?)(-(?:\d+|og)\.(?:webp|avif|jpg|png)|\.(?:webp|avif|jpg|png|svg))(?![?\w])', f, content)

def write(path, content):
    if path.endswith('.html'): content = fx_cfg(content)
    if path.endswith(('.html', '.txt', '.xml', '.json', '.webmanifest')): content = img_public(content, path.endswith('.html'))
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f: f.write(content)
    return len(content.encode())

def main():
    global LANG
    if PREVIEW:
        if os.path.exists(OUT): shutil.rmtree(OUT)
        shutil.copytree(os.path.join(ROOT, 'web'), OUT, ignore=shutil.ignore_patterns('*.html', 'api', 'sitemap.xml', 'robots.txt', *TODOS[1:]))
    else:
        for l in TODOS[1:]:
            if os.path.isdir(os.path.join(OUT, l)): shutil.rmtree(os.path.join(OUT, l))
    import i18n
    keys, missing, es_pages, lang_pages, trs = [], {}, [], {}, {}
    for LANG in LANGS:
        pages = [page_home(), page_model('pro'), page_model('panoramic'), page_model('full'), page_cubiertas(), page_plataformas(), page_plataforma(), page_flotante(), page_accesorios(), page_normativa(), page_proyectos(), page_quienes_somos(), page_configurador(), page_contacto()] + blog_pages() + legal_pages()
        if LANG == 'es': pages.append(page_404())
        tr = None if LANG == 'es' else i18n.Translator(LANG)
        for pg, html_ in pages:
            if tr: html_ = tr.page(html_, TR_KEYS, JS_STR, JS_TXT)
            name = pg.path + 'index.html' if (pg.path == '' or pg.path.endswith('/')) else pg.path
            html_ = ext_blank(html_)
            size = write(name, html_)
            if LANG in ('es', 'en'): print(f'{name:60s} {size / 1024:6.1f} KB')
            if pg.key != '404.html' and LANG == 'es': keys.append(pg); es_pages.append((pg, html_))
            if pg.key != '404.html': lang_pages.setdefault(LANG, []).append((pg, html_))
        if tr: missing[LANG] = tr.missing
        trs[LANG] = tr
    with open(os.path.join(ROOT, 'src', 'i18n', '_extra.json'), 'w', encoding='utf-8') as f: json.dump(TR_KEYS + JS_STR + JS_TXT + [x for q_, a_, u_ in ASIS_EXTRA for x in (q_, a_)], f, ensure_ascii=False)
    for l, m in missing.items():
        if m: print(f'  [{l}] {len(m)} textos sin traducir (quedan en español)')
    for LANG in LANGS:   # base de respuestas del asistente, una por idioma
        tr = trs.get(LANG)
        faqs, vistos = [], set()
        for q_, a_, u_ in ASIS_EXTRA:
            if tr: q_, a_ = tr.tx(q_), tr.tx(a_)
            vistos.add(q_.lower()); faqs.append({'q': q_, 'a': a_, 'u': loc(u_)})
        for pg_, h_ in lang_pages.get(LANG, []):
            for q_, a_ in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', h_, flags=re.S):
                q_, a_ = html.unescape(re.sub('<[^>]+>', '', q_)).strip(), html.unescape(re.sub('<[^>]+>', '', a_)).strip()
                if q_.lower() in vistos: continue
                vistos.add(q_.lower()); faqs.append({'q': q_, 'a': a_, 'u': pg_.path})
        write('assets/asistente.json' if LANG == 'es' else f'assets/asistente-{LANG}.json', json.dumps(faqs, ensure_ascii=False, separators=(',', ':')))
    LANG = 'es'
    if not PREVIEW:
        def alts(pg): return '' if len(LANGS) == 1 else ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{pg.abs(l)}"/>' for l in LANGS) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{pg.abs("es")}"/>'
        def imgs(pg):
            # Google Imágenes: la versión mayor de cada foto de contenido de la página (sin logos ni piezas del despiece)
            h_ = dict((p_.path, x) for p_, x in es_pages).get(pg.path, '')
            out, vistos_ = [], set()
            for pic in re.findall(r'<picture\b.*?</picture>', h_, flags=re.S):
                al = re.search(r'alt="([^"]+)"', pic)
                ws_ = re.findall(r'img/([a-z0-9_-]+)-(\d+)\.webp', pic)
                if not al or not ws_: continue
                sl, w_ = max(ws_, key=lambda t: int(t[1]))
                if sl in vistos_ or sl.startswith(('despiece', 'hero3d')): continue
                vistos_.add(sl); out.append(f'<image:image><image:loc>{SITE}/assets/img/{sl}-{w_}.webp</image:loc></image:image>')
            return ''.join(out[:60])
        urls = ''.join(f'<url><loc>{pg.abs(l)}</loc><lastmod>{TODAY}</lastmod>{alts(pg)}{imgs(pg) if l == "es" else ""}</url>' for pg in keys for l in LANGS)
        write('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">{urls}</urlset>')
        bots = ['Googlebot', 'Googlebot-Image', 'GoogleOther', 'Google-Extended', 'Google-CloudVertexBot', 'Bingbot', 'BingPreview', 'Slurp', 'DuckDuckBot', 'DuckAssistBot',
                'YandexBot', 'Baiduspider', 'Yeti', 'SeznamBot', 'Qwantbot', 'EcosiaBot', 'PetalBot', 'Applebot', 'Applebot-Extended',
                'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot', 'Perplexity-User',
                'meta-externalagent', 'Meta-ExternalFetcher', 'MistralAI-User', 'Amazonbot', 'CCBot', 'cohere-ai', 'YouBot', 'LinkedInBot', 'Twitterbot', 'facebookexternalhit']
        rob = '# Buscadores y asistentes de IA: bienvenidos\n' + ''.join(f'User-agent: {b}\n' for b in bots) + 'Allow: /\nDisallow: /api/\n\n'
        open(os.path.join(OUT, 'googlee18f36f4ff0e3c80.html'), 'w').write('google-site-verification: googlee18f36f4ff0e3c80.html')   # Search Console (no borrar)
        write('robots.txt', rob + f'User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {SITE}/sitemap.xml\n')
        if not PREVIEW: write('.htaccess', htaccess())
        write('llms.txt', llms_txt())
        write('llms-full.txt', llms_full(es_pages))
        write(INDEXNOW_KEY + '.txt', INDEXNOW_KEY)   # clave IndexNow (Bing, Yandex, Seznam, Naver…)
        write('site.webmanifest', json.dumps({'name': 'GIMPADEL', 'short_name': 'GIMPADEL', 'start_url': '/', 'display': 'standalone', 'background_color': '#0a0a0b', 'theme_color': '#0a0a0b',
               'icons': [{'src': '/assets/brand/icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': '/assets/brand/icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]}))

if __name__ == '__main__':
    main()
