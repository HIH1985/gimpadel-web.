# Cubiertas y plataforma portátil: datos e ilustraciones SVG propias (colores corporativos GIMPADEL).
# Se incluye desde build.py con exec() para compartir plantilla, cabecera y pie.

CUBIERTAS = [
    dict(k='line-club', nombre='Line Club', familia='Line', ancho=10.70, largo=20.50, lat=6.60, cen=9.60, viga='210 × 110 × 5,5 mm', pistas=1,
         corto='Cubre solo la zona de juego. Ideal para espacios compactos y pistas en línea.',
         rasgos=['Para espacios compactos o pistas en línea', 'Se instala pegada a la pista', 'Cortinas laterales recogibles para ventilación natural', 'Estructura modular ampliable']),
    dict(k='line-competition', nombre='Line Competition', familia='Line', ancho=15.00, largo=22.50, lat=6.10, cen=9.80, viga='210 × 110 × 5,5 mm', pistas=1,
         corto='Cubre la pista y los pasillos de circulación y acceso. Permite el juego fuera de pista.',
         rasgos=['Para pistas en línea con pasillos cubiertos', 'Espacio para juego fuera de pista', 'Cortinas laterales recogibles para ventilación natural', 'Estructura modular ampliable']),
    dict(k='arena-competition', nombre='Arena Competition', familia='Arena', ancho=23.00, largo=25.00, lat=4.65, cen=10.10, viga='240 × 110 × 4 mm', pistas=2,
         corto='Para dos o más pistas en paralelo, con pasillos y zonas de ocio cubiertas.',
         rasgos=['Para clubes y academias', 'Espacio para juego fuera de pista', 'Pasillos de circulación cubiertos alrededor de las pistas', 'Cortinas laterales recogibles · estructura modular ampliable']),
    dict(k='arena-premier', nombre='Arena Premier', familia='Arena', ancho=23.00, largo=25.00, lat=6.22, cen=10.12, viga='240 × 110 × 4 mm', pistas=2,
         corto='La versión de mayor altura lateral: más volumen libre sobre las pistas en paralelo.',
         rasgos=['Para clubes y academias', 'Mayor altura lateral: 6,22 m', 'Pasillos de circulación cubiertos alrededor de las pistas', 'Cortinas laterales recogibles · estructura modular ampliable']),
]
CUB_COMUN = [
    ('Estructura', 'Aluminio anodizado o lacado, aleación 6082 en estado T6'),
    ('Elementos de unión', 'Acero galvanizado en caliente de 4/5 mm'),
    ('Membrana de cubierta', 'PVC blanco de 700 g/m² con tratamiento ignífugo M2'),
    ('Cortinas laterales', 'PVC blanco o transparente de 700 g/m² con tratamiento ignífugo M2, recogibles'),
    ('Arriostramiento', 'Cables de acero de 10 mm con recubrimiento de PVC transparente'),
    ('Cálculo estructural', 'Conforme a los Eurocódigos (normas estructurales europeas)'),
    ('Fabricación', 'Portugal'),
]
CUB_VENTAJAS = [('Eurocódigos', 'Estructura calculada según las normas estructurales europeas.'),
                ('Protección', 'Alta resistencia al viento, la lluvia y la radiación UV.'),
                ('Durabilidad', 'La pista dura más al quedar protegida de la intemperie.'),
                ('Rentabilidad', 'Se juega los 12 meses: más ocupación y más ingresos.')]

PLAT_CAPAS = [
    ('1', 'Estructura de aluminio', ['Aleación de aluminio 6005 T6', 'Sistema modular, ampliable en cualquier momento', 'Montaje por encaje', 'Pies regulables que salvan desniveles de hasta 1,50 m']),
    ('2', 'Sistema de fijación perimetral', ['Acero galvanizado en caliente', 'Acabado lacado en el color que elijas', 'Fijación por encaje directo a la estructura base', 'Tuercas remachables cilíndricas para anclar la pista', 'Refuerzo interior con arriostramiento de acero de 10 mm en los puntos de anclaje']),
    ('3', 'Paneles VIROC', ['Compuesto de madera y cemento de 22 mm', 'Acabado gris cemento', 'Reacción al fuego B-s1,d0 (EN 13501-1)', 'Resistente a cargas, impactos, fuego, heladas y hongos']),
    ('4', 'Pista de pádel', ['Estructura preparada para instalar la pista directamente, con los taladros de anclaje necesarios']),
]
PLAT_VENTAJAS = [('1–2 días', 'de instalación por pista'), ('Hasta 1,50 m', 'de desnivel salvado'), ('Interior o exterior', 'sin obra civil compleja'), ('100 %', 'desmontable y reutilizable')]


def svg_cubierta(c, uid):
    """Alzado frontal a escala: membrana, pórticos, pista(s) y cotas."""
    s = 14; W, H, C = c['ancho'], c['lat'], c['cen']; ml, mr, mt, mb = 70, 20, 26, 46
    vw, vh = round(23 * s) + ml + mr, round(10.6 * s) + mt + mb
    x0 = ml + (23 - W) * s / 2; gy = mt + 10.6 * s
    X = lambda m: x0 + m * s; Y = lambda m: gy - m * s
    roof = [(0, H), (0.1 * W, H + 0.5 * (C - H)), (0.27 * W, H + 0.86 * (C - H)), (0.5 * W, C), (0.73 * W, H + 0.86 * (C - H)), (0.9 * W, H + 0.5 * (C - H)), (W, H)]
    pts = ' '.join(f'{X(a):.1f},{Y(b):.1f}' for a, b in [(0, 0)] + roof + [(W, 0)])
    ribs = ''.join(f'<line x1="{X(a):.1f}" y1="{Y(b):.1f}" x2="{X(a):.1f}" y2="{Y(0):.1f}" class="rb"/>' for a, b in roof[1:-1] if False)
    courts = ''
    n = c['pistas']; gap = (W - 10 * n) / (n + 1) if n > 1 else (W - 10) / 2
    for i in range(n):
        cx = gap + i * (10 + gap)
        courts += (f'<rect x="{X(cx):.1f}" y="{Y(3):.1f}" width="{10 * s:.1f}" height="{3 * s:.1f}" class="gl"/>'
                   f'<rect x="{X(cx):.1f}" y="{Y(4):.1f}" width="{10 * s:.1f}" height="{s:.1f}" fill="url(#m{uid})" class="mf"/>'
                   + ''.join(f'<line x1="{X(cx + k):.1f}" y1="{Y(4):.1f}" x2="{X(cx + k):.1f}" y2="{Y(0):.1f}" class="po"/>' for k in (0, 10))
                   + f'<rect x="{X(cx):.1f}" y="{Y(0) - 3:.1f}" width="{10 * s:.1f}" height="3" class="tf"/>')
    dim = lambda x1, y1, x2, y2, t, tx, ty, a='middle': (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="dm" marker-start="url(#a{uid})" marker-end="url(#a{uid})"/>'
                                                          f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{a}">{t}</text>')
    f = lambda v: f'{v:.2f}'.replace('.', ',') + ' m'
    return (f'<svg viewBox="0 0 {vw} {vh}" role="img" aria-label="Alzado de la cubierta {c["nombre"]}: {f(W)} de ancho, {f(H)} de altura lateral y {f(C)} en el centro" class="dw">'
            f'<defs><pattern id="m{uid}" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M0 0H5M0 0V5" stroke="#9aa3b0" stroke-width=".6"/></pattern>'
            f'<marker id="a{uid}" viewBox="0 0 8 8" refX="4" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1L7 4L0 7" fill="none" stroke="#4A72B2" stroke-width="1.2"/></marker></defs>'
            f'<line x1="10" y1="{gy:.1f}" x2="{vw - 10}" y2="{gy:.1f}" class="gr"/>'
            f'<polygon points="{pts}" class="mb"/>{ribs}{courts}'
            f'<polyline points="{" ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in [(0, 0)] + roof + [(W, 0)])}" class="fr"/>'
            + dim(X(0), gy + 22, X(W), gy + 22, f(W), X(W / 2), gy + 38)
            + dim(X(0) - 16, Y(0), X(0) - 16, Y(H), f(H), X(0) - 22, Y(H / 2) + 4, 'end')
            + dim(X(W / 2), Y(0), X(W / 2), Y(C), f(C), X(W / 2) + 8, Y(C * 0.62), 'start')
            + '</svg>')


def svg_plataforma():
    """Despiece isométrico de la plataforma: 1 estructura, 2 marco, 3 paneles, 4 pista."""
    c30, s30 = 0.866, 0.5; k = 15
    def P(x, y, z): return (170 + (x - y) * c30 * k, 268 + (x + y) * s30 * k - z * k)
    def poly(pts, cls): return '<polygon points="' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts) + f'" class="{cls}"/>'
    def line(p, q, cls): return f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" class="{cls}"/>'
    L, Wd = 20, 10
    rect = lambda z: [P(0, 0, z), P(L, 0, z), P(L, Wd, z), P(0, Wd, z)]
    out = []
    # 1 · estructura de aluminio (retícula y pies)
    z = 0
    for x in range(0, L + 1, 2): out.append(line(P(x, 0, z), P(x, Wd, z), 'al'))
    for y in range(0, Wd + 1, 2): out.append(line(P(0, y, z), P(L, y, z), 'al'))
    for x in (0, 10, 20):
        for y in (0, 10): out.append(line(P(x, y, z), P(x, y, z - 1.2), 'ft'))
    # 2 · marco perimetral
    z = 4.4; out.append(poly(rect(z), 'pf'))
    out.append(poly([P(.5, .5, z), P(L - .5, .5, z), P(L - .5, Wd - .5, z), P(.5, Wd - .5, z)], 'hole'))
    # 3 · paneles VIROC
    z = 8.8; out.append(poly(rect(z), 'vi'))
    for x in range(2, L, 2): out.append(line(P(x, 0, z), P(x, Wd, z), 'vl'))
    for y in (2.5, 5, 7.5): out.append(line(P(0, y, z), P(L, y, z), 'vl'))
    # 4 · pista (césped, líneas, vidrio de fondo y malla)
    z = 13.2; out.append(poly(rect(z), 'tu'))
    for x in (3.05, 10, 16.95): out.append(line(P(x, 0, z), P(x, Wd, z), 'ln'))
    out.append(line(P(3.05, 5, z), P(16.95, 5, z), 'ln'))
    for x0 in (0, L):
        out.append(poly([P(x0, 0, z), P(x0, Wd, z), P(x0, Wd, z + 3), P(x0, 0, z + 3)], 'gw'))
    out.append(poly([P(0, 0, z), P(L, 0, z), P(L, 0, z + 3), P(0, 0, z + 3)], 'gw2'))
    for x in range(0, L + 1, 2): out.append(line(P(x, 0, z), P(x, 0, z + 3), 'po'))
    labels = [(0, 'Estructura de aluminio'), (4.4, 'Fijación perimetral'), (8.8, 'Paneles VIROC 22 mm'), (13.2, 'Pista de pádel')]
    lab = ''
    for i, (z, t) in enumerate(labels):
        a = P(L, Wd / 2, z); bx = 560
        lab += (line(a, (bx - 14, a[1]), 'ld') + f'<circle cx="{bx}" cy="{a[1]:.1f}" r="12" class="nc"/>'
                f'<text x="{bx}" y="{a[1] + 4.5:.1f}" text-anchor="middle" class="nn">{i + 1}</text>'
                f'<text x="{bx + 20}" y="{a[1] + 4.5:.1f}" class="lt">{t}</text>')
    return ('<svg viewBox="0 0 780 530" role="img" aria-label="Despiece de la plataforma portátil: 1 estructura de aluminio, 2 sistema de fijación perimetral, 3 paneles VIROC y 4 pista de pádel" class="dw">'
            + ''.join(out) + lab + '</svg>')


SOL_CSS = """
.dw{width:100%%;height:auto;font-family:var(--f)}.dw text{font-size:12px;font-weight:700;fill:#17181b}
.dw .gr{stroke:#c9ced6;stroke-width:2}.dw .mb{fill:#f4f7fb;stroke:none}.dw .fr{fill:none;stroke:#4A72B2;stroke-width:3;stroke-linejoin:round}
.dw .gl{fill:#d7ecf7;stroke:#009BDB;stroke-width:1}.dw .mf{stroke:#17181b;stroke-width:.8}.dw .po{stroke:#17181b;stroke-width:2.2}.dw .tf{fill:#0050d0}
.dw .dm{stroke:#4A72B2;stroke-width:1.2}
.dw .al{stroke:#9aa3b0;stroke-width:2}.dw .ft{stroke:#5f6570;stroke-width:3}.dw .pf{fill:#17181b}.dw .hole{fill:#fff}
.dw .vi{fill:#b9bec6;stroke:#8d939c;stroke-width:1}.dw .vl{stroke:#9aa1ab;stroke-width:.8}
.dw .tu{fill:#0050d0}.dw .ln{stroke:#fff;stroke-width:1.4}.dw .gw{fill:rgba(0,155,219,.18);stroke:#009BDB;stroke-width:1.2}.dw .gw2{fill:rgba(0,155,219,.1);stroke:#009BDB;stroke-width:1}
.dw .ld{stroke:#4A72B2;stroke-width:1;stroke-dasharray:3 3}.dw .nc{fill:#4A72B2}.dw .nn{fill:#fff;font-size:12px}.dw .lt{font-size:15px}
.cb{background:#fff;border:1px solid var(--line);border-radius:22px;padding:26px;display:flex;flex-direction:column;gap:14px}
.cb .fam{font-size:.74rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--steel)}.cb h3{font-size:1.45rem}.cb p{color:var(--mut);font-size:.95rem}
.cb ul{list-style:none;display:grid;gap:6px;font-size:.9rem}.cb li:before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%%;background:var(--grad);margin-right:10px;vertical-align:middle}
.kv{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:4px}.kv div{background:var(--bg);border-radius:12px;padding:10px 12px}.kv b{display:block;font-size:1.05rem}.kv span{font-size:.72rem;color:var(--mut);text-transform:uppercase;letter-spacing:.08em;font-weight:700}
.g2c{display:grid;grid-template-columns:1fr 1fr;gap:24px}@media(max-width:860px){.g2c,.kv{grid-template-columns:1fr}}
.vt4{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:40px}.vt4 div{border-top:3px solid var(--cyan);padding-top:16px}.vt4 b{display:block;font-size:1.25rem;margin-bottom:4px}.vt4 p{color:var(--mut);font-size:.92rem}
.dark .vt4 p{color:#b6bcc6}@media(max-width:860px){.vt4{grid-template-columns:1fr 1fr}}
.flt{display:grid;grid-template-columns:.8fr 1fr 1fr;grid-template-rows:300px 260px;gap:14px;margin-top:40px}.flt figure{position:relative;margin:0;border-radius:18px;overflow:hidden;background:#111}.flt picture,.flt img{width:100%%;height:100%%;object-fit:cover;display:block}.flt .f1{grid-row:span 2}.flt figure:nth-child(2){grid-column:span 2}.flt figcaption{position:absolute;inset:auto 0 0 0;padding:28px 16px 12px;font-size:.8rem;color:#e6e9ee;background:linear-gradient(0deg,rgba(0,0,0,.75),transparent)}.flt img{transition:transform .6s}.flt figure:hover img{transform:scale(1.04)}
@media(max-width:860px){.flt{grid-template-columns:1fr 1fr;grid-template-rows:auto}.flt .f1{grid-row:auto;grid-column:span 2;height:460px}.flt figure:nth-child(2){height:260px}.flt figure:nth-child(3),.flt figure:nth-child(4){height:200px}}
.capa{display:grid;grid-template-columns:44px 1fr;gap:14px;padding:18px 0;border-bottom:1px solid var(--line)}.capa i{width:36px;height:36px;border-radius:50%%;background:var(--steel);color:#fff;font-style:normal;font-weight:800;display:flex;align-items:center;justify-content:center}
.capa h3{font-size:1.1rem;margin-bottom:6px}.capa ul{padding-left:1.1rem;color:#3a3d44;font-size:.94rem}
.shero{display:grid;grid-template-columns:1.1fr .9fr;gap:48px;align-items:center}.shi{border-radius:20px;overflow:hidden;aspect-ratio:16/10}.shi img{width:100%%;height:100%%;object-fit:cover}
@media(max-width:960px){.shero{grid-template-columns:1fr}}
.cph{border-radius:14px;overflow:hidden;aspect-ratio:16/9}.cph img{width:100%%;height:100%%;object-fit:cover}
.gal2{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:40px}.gal3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:8px 0 28px}
.gal2 figure,.gal3 figure{margin:0}.gal2 img,.gal3 img{width:100%%;border-radius:14px;object-fit:cover}.gal2 img{aspect-ratio:16/9}.gal3 img{aspect-ratio:3/4}
.acg{display:grid;grid-template-columns:repeat(2,1fr);gap:24px;margin-top:40px}.bacab{margin-top:48px}.bacab h3{font-size:1.3rem;margin-bottom:18px}.bacg{display:grid;grid-template-columns:1fr 1fr;gap:24px}.bacg figure{background:#0f1012;border-radius:22px;overflow:hidden;color:#fff}.bacg img{width:100%%;height:auto;display:block}.bacg figcaption{padding:16px 20px 20px;font-size:.92rem;color:#c7ccd4;line-height:1.5}.bacg figcaption b{display:block;color:#fff;font-size:1rem;margin-bottom:4px}.bacn{margin-top:14px;color:var(--mut);font-size:.9rem}@media(max-width:760px){.bacg{grid-template-columns:1fr}}
.bnc{background:#fff;border-radius:22px;overflow:hidden}.bnc img{width:100%%;height:auto;display:block}
.acc{background:#fff;border:1px solid var(--line);border-radius:22px;padding:28px;display:flex;flex-direction:column;gap:12px}
.acc svg{width:64px;height:64px;color:var(--steel)}.acc h3{font-size:1.35rem}.acc p{color:var(--mut);font-size:.95rem}.acc .go{margin-top:auto;font-weight:700;color:var(--steel)}@media(max-width:760px){.acg{grid-template-columns:1fr}}
.obra{display:grid;grid-template-columns:1.65fr 1fr;gap:16px;margin-top:36px}.obra figure{margin:0;display:flex;flex-direction:column}.obra picture{display:block;flex:1;min-height:0}.obra img{width:100%%;height:100%%;object-fit:cover;border-radius:14px}.obra .oa picture{aspect-ratio:4/3}
@media(max-width:860px){.obra{grid-template-columns:1fr}.obra .ob picture{aspect-ratio:3/4}}
.sxw{background:var(--bg);color:var(--k);padding:clamp(48px,5vw,68px) 0;border-top:1px solid var(--line)}.sxw .lead{color:var(--mut)}.sxh{display:grid;grid-template-columns:1.1fr .9fr;gap:48px;align-items:end;margin-bottom:48px}.shw{box-shadow:0 24px 60px -30px rgba(10,10,11,.55)}
.shled{grid-column:1/-1;display:grid;grid-template-columns:1fr 1.1fr;align-items:center;gap:24px;background:radial-gradient(120%% 140%% at 80%% 60%%,#0d2b52 0%%,#0a0a0b 62%%);color:#fff;border-radius:22px;padding:36px 44px;overflow:hidden;box-shadow:0 24px 60px -30px rgba(10,10,11,.55)}
.shled h3{font-size:clamp(1.6rem,2.6vw,2.3rem);margin:6px 0 8px;color:#fff}.shled em{color:#7fd3f7}.shled p{color:#c3c9d2;max-width:460px}.shled .eb{color:#7fd3f7}.led{width:100%%;height:auto;display:block}.ledh{max-height:240px}
.lgl-led{animation:lgl 3.2s ease-in-out infinite}@keyframes lgl{50%%{opacity:.55}}@media(prefers-reduced-motion:reduce){.lgl-led{animation:none}}.shled:hover .sxg{background:#fff;color:#0a0a0b}
@media(max-width:960px){.shled{grid-template-columns:1fr;padding:28px}}
.sxg3{display:grid;grid-template-columns:1.5fr 1fr;grid-template-rows:370px 370px;gap:18px}
.shw{position:relative;border-radius:22px;overflow:hidden;color:#fff;display:block;isolation:isolate;background:#111}.shw1{grid-row:span 2}
.shw picture{position:absolute;inset:0;z-index:-2}.shw img{width:100%%;height:100%%;object-fit:cover;transition:transform 1.2s cubic-bezier(.2,.7,.2,1)}
.shw:after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(10,10,11,.05) 25%%,rgba(10,10,11,.6) 58%%,rgba(10,10,11,.94) 100%%);transition:opacity .4s}
.shw:hover img{transform:scale(1.06)}.sxt{position:absolute;inset:auto 0 0 0;padding:30px}.shw1 .sxt{padding:44px}
.sxt .eb{color:#7fd3f7;text-shadow:0 1px 8px rgba(0,0,0,.6)}.sxt h3,.sxt p{text-shadow:0 2px 14px rgba(0,0,0,.45)}.shw2 .sxt p,.shw3 .sxt p{display:none}.shw1 img{object-position:50%% 30%%}.sxt h3{font-size:clamp(1.5rem,2.4vw,2.1rem);margin:6px 0 8px;color:#fff}.shw1 h3{font-size:clamp(2rem,3.6vw,3.2rem)}
.sxt p{color:#d5d9df;font-size:.95rem;max-width:520px}.sxs{list-style:none;display:flex;gap:26px;margin:18px 0 0;padding:0}.sxs b{display:block;font-size:1.35rem;line-height:1.1;white-space:nowrap}.shw1 .sxs b{font-size:1.9rem}
.sxs span{font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:#aeb4bd;font-weight:700}
.sxg{display:inline-flex;align-items:center;gap:10px;margin-top:20px;font-weight:700;padding:.7rem 1.2rem;border-radius:999px;background:rgba(255,255,255,.12);backdrop-filter:blur(8px);border:1px solid rgba(255,255,255,.22);transition:background .3s}
.sxg i{font-style:normal;transition:transform .3s}.shw:hover .sxg{background:#fff;color:#0a0a0b}.shw:hover .sxg i{transform:translateX(4px)}
@media(max-width:960px){.sxh{grid-template-columns:1fr;gap:16px}.sxg3{grid-template-columns:1fr;grid-template-rows:auto}.shw1{grid-row:auto}.shw{min-height:440px}.shw1{min-height:520px}.sxt,.shw1 .sxt{padding:26px}.sxw{padding:56px 0}.shw2 .sxt p,.shw3 .sxt p{display:block}.sxs{gap:18px;flex-wrap:wrap}.shw1 .sxs b{font-size:1.5rem}.sxs span{font-size:.64rem}}
figcaption{font-size:.84rem;color:var(--mut);margin-top:8px}.gal1{display:grid;gap:16px}.gal1 img{width:100%%;border-radius:18px;aspect-ratio:3/2;object-fit:cover}
@media(max-width:860px){.gal2,.gal3{grid-template-columns:1fr}}
.solh{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:48px}.solh a{background:#fff;border:1px solid var(--line);border-radius:22px;padding:28px;display:flex;flex-direction:column;gap:12px;transition:box-shadow .3s,transform .3s}
.solh a:hover{box-shadow:0 18px 40px rgba(10,10,11,.08);transform:translateY(-3px)}.solh h3{font-size:1.5rem}.solh p{color:var(--mut);font-size:.95rem}.solh .go{margin-top:auto;font-weight:700;color:var(--steel)}
@media(max-width:1100px){.solh{grid-template-columns:1fr 1fr}}@media(max-width:700px){.solh{grid-template-columns:1fr}}
"""

CSS += SOL_CSS


def cub_card(pg, c, i):
    f = lambda v: f'{v:.2f}'.replace('.', ',')
    li = ''.join(f'<li>{esc(r)}</li>' for r in c['rasgos'])
    foto = picture(pg, 'cubierta-' + c['k'], f'Cubierta {c["nombre"]} sobre pista de pádel', '(max-width:860px) 100vw, 600px', cls='cph')
    return (f'<article class="cb" id="{c["k"]}">{foto}<span class="fam">Modelos {c["familia"]}</span><h3>Cubierta {c["nombre"]}</h3>{svg_cubierta(c, i)}'
            f'<p>{esc(c["corto"])}</p><div class="kv"><div><span>Ancho</span><b>{f(c["ancho"])} m</b></div><div><span>Altura lateral</span><b>{f(c["lat"])} m</b></div>'
            f'<div><span>Altura central</span><b>{f(c["cen"])} m</b></div></div><ul>{li}</ul></article>')


def svg_planta_4pistas():
    """Planta esquemática de una cubierta Arena de 23 × 48 m sobre 4 pistas en paralelo."""
    k = 12; ml, mt = 58, 18; L, A = 48, 23
    vw, vh = ml + L * k + 20, mt + A * k + 50
    X = lambda m: ml + m * k; Y = lambda m: mt + m * k
    por = ''.join(f'<line x1="{X(x):.1f}" y1="{Y(0):.1f}" x2="{X(x):.1f}" y2="{Y(A):.1f}" class="vl"/>' for x in list(range(0, 46, 5)) + [48])
    pist = ''
    for i in range(4):
        x = 1 + i * 12
        pist += (f'<rect x="{X(x):.1f}" y="{Y(1.5):.1f}" width="{10 * k}" height="{20 * k}" class="tu" rx="2"/>'
                 f'<line x1="{X(x):.1f}" y1="{Y(11.5):.1f}" x2="{X(x + 10):.1f}" y2="{Y(11.5):.1f}" class="ln"/>'
                 + ''.join(f'<line x1="{X(x):.1f}" y1="{Y(yy):.1f}" x2="{X(x + 10):.1f}" y2="{Y(yy):.1f}" class="ln" opacity=".6"/>' for yy in (4.45, 18.55))
                 + f'<line x1="{X(x + 5):.1f}" y1="{Y(4.45):.1f}" x2="{X(x + 5):.1f}" y2="{Y(18.55):.1f}" class="ln" opacity=".6"/>'
                 f'<text x="{X(x + 5):.1f}" y="{Y(8):.1f}" text-anchor="middle" class="nn">{i + 1}</text>')
    return (f'<svg viewBox="0 0 {vw} {vh}" role="img" aria-label="Planta de una cubierta Arena Competition de 23 por 48 metros sobre cuatro pistas de pádel en paralelo" class="dw">'
            f'<defs><marker id="ap4" viewBox="0 0 8 8" refX="4" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1L7 4L0 7" fill="none" stroke="#4A72B2" stroke-width="1.2"/></marker></defs>'
            f'<rect x="{X(0)}" y="{Y(0)}" width="{L * k}" height="{A * k}" class="mb"/>{por}{pist}'
            f'<rect x="{X(0)}" y="{Y(0)}" width="{L * k}" height="{A * k}" class="fr" fill="none"/>'
            f'<line x1="{X(0)}" y1="{Y(A) + 22}" x2="{X(L)}" y2="{Y(A) + 22}" class="dm" marker-start="url(#ap4)" marker-end="url(#ap4)"/><text x="{X(L / 2)}" y="{Y(A) + 40}" text-anchor="middle">48,00 m · pórticos cada 5 m</text>'
            f'<line x1="{X(0) - 22}" y1="{Y(0)}" x2="{X(0) - 22}" y2="{Y(A)}" class="dm" marker-start="url(#ap4)" marker-end="url(#ap4)"/><text x="{X(0) - 30}" y="{Y(A / 2)}" text-anchor="middle" transform="rotate(-90 {X(0) - 30} {Y(A / 2)})">23,00 m</text>'
            '</svg>')


def svg_alzado_arena():
    """Alzado esquemático del pórtico Arena Competition de 23 m sobre una pista."""
    k = 22; ml, mt = 60, 26; A, hl, hc = 23, 4.79, 10.26
    vw, vh = ml + A * k + 70, mt + hc * k + 58
    X = lambda m: ml + m * k; Y = lambda h: mt + (hc - h) * k
    c = hl + 2 * (hc - hl)
    arco = f'M{X(0)} {Y(0)}L{X(0)} {Y(hl):.1f}Q{X(A / 2)} {Y(c):.1f} {X(A)} {Y(hl):.1f}L{X(A)} {Y(0)}'
    pista = (f'<rect x="{X(1.5)}" y="{Y(3):.1f}" width="{20 * k}" height="{3 * k}" class="gl" opacity=".55"/>'
             f'<line x1="{X(1.5)}" y1="{Y(4):.1f}" x2="{X(1.5)}" y2="{Y(0):.1f}" class="po"/><line x1="{X(21.5)}" y1="{Y(4):.1f}" x2="{X(21.5)}" y2="{Y(0):.1f}" class="po"/>'
             f'<line x1="{X(11.5)}" y1="{Y(0.92):.1f}" x2="{X(11.5)}" y2="{Y(0):.1f}" class="po"/>')
    return (f'<svg viewBox="0 0 {vw} {vh:.0f}" role="img" aria-label="Alzado del pórtico de la cubierta Arena Competition: 23 metros de luz, 4,79 metros de altura lateral y 10,26 metros de altura central" class="dw">'
            f'<defs><marker id="ap5" viewBox="0 0 8 8" refX="4" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1L7 4L0 7" fill="none" stroke="#4A72B2" stroke-width="1.2"/></marker></defs>'
            f'<line x1="{X(-1)}" y1="{Y(0)}" x2="{X(A + 1)}" y2="{Y(0)}" class="gr"/>{pista}'
            f'<path d="{arco}" class="fr"/>'
            f'<line x1="{X(0)}" y1="{Y(0) + 24}" x2="{X(A)}" y2="{Y(0) + 24}" class="dm" marker-start="url(#ap5)" marker-end="url(#ap5)"/><text x="{X(A / 2)}" y="{Y(0) + 44}" text-anchor="middle">23,00 m de luz libre</text>'
            f'<line x1="{X(0) - 24}" y1="{Y(0)}" x2="{X(0) - 24}" y2="{Y(hl):.1f}" class="dm" marker-start="url(#ap5)" marker-end="url(#ap5)"/><text x="{X(0) - 32}" y="{Y(hl / 2):.1f}" text-anchor="middle" transform="rotate(-90 {X(0) - 32} {Y(hl / 2):.1f})">4,79 m</text>'
            f'<line x1="{X(A) + 30}" y1="{Y(0)}" x2="{X(A) + 30}" y2="{Y(hc):.1f}" class="dm" marker-start="url(#ap5)" marker-end="url(#ap5)"/><line x1="{X(A / 2)}" y1="{Y(hc):.1f}" x2="{X(A) + 36}" y2="{Y(hc):.1f}" class="dm" stroke-dasharray="4 4"/><text x="{X(A) + 44}" y="{Y(hc / 2):.1f}" text-anchor="middle" transform="rotate(-90 {X(A) + 44} {Y(hc / 2):.1f})">10,26 m</text>'
            '</svg>')


def svg_led(cls='led'):
    """Pista en perspectiva con el rectángulo LED suspendido sobre su perímetro (ilustración)."""
    fl = [(120, 330), (680, 330), (560, 190), (240, 190)]   # suelo
    tp = [(120, 240), (680, 240), (560, 120), (240, 120)]   # coronación del cerramiento
    lt = [(110, 150), (690, 150), (566, 42), (234, 42)]     # rectángulo LED suspendido
    poly = lambda pts: ' '.join(f'{x},{y}' for x, y in pts)
    vert = ''.join(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}"/>' for a, b in zip(fl, tp))
    cab = ''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="{y}"/>' for x, y in lt)
    return (f'<svg viewBox="0 0 800 360" class="{cls}" role="img" aria-label="Ilustración de una pista de pádel con iluminación LED perimetral suspendida sobre su contorno">'
            '<defs><filter id="lg" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>'
            '<linearGradient id="lf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b3c78"/><stop offset="1" stop-color="#0050d0"/></linearGradient>'
            '<linearGradient id="lw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fe3ff" stop-opacity=".22"/><stop offset="1" stop-color="#7fe3ff" stop-opacity="0"/></linearGradient></defs>'
            f'<g stroke="#ffffff" stroke-opacity=".25" stroke-width="1">{cab}</g>'
            f'<polygon points="{poly([lt[0], lt[1], fl[1], fl[0]])}" fill="url(#lw)"/>'
            f'<polygon points="{poly(fl)}" fill="url(#lf)" opacity=".85"/>'
            f'<g stroke="#ffffff" stroke-opacity=".5" stroke-width="1.5" fill="none"><polygon points="{poly(tp)}"/>{vert}'
            '<line x1="180" y1="260" x2="620" y2="260"/><line x1="400" y1="190" x2="400" y2="330"/><line x1="208" y1="228" x2="592" y2="228" stroke-opacity=".35"/></g>'
            '<line x1="400" y1="260" x2="400" y2="240" stroke="#fff" stroke-width="2"/><line x1="160" y1="260" x2="640" y2="260" stroke="#fff" stroke-width="2.5" stroke-opacity=".9"/>'
            f'<polygon points="{poly(lt)}" fill="none" stroke="#38d4ff" stroke-width="14" filter="url(#lg)" class="lgl-led"/>'
            f'<polygon points="{poly(lt)}" fill="none" stroke="#e9fbff" stroke-width="3.5"/>'
            '</svg>')

def page_cubiertas():
    pg = Page('cubiertas-pistas-padel/')
    title = 'Cubiertas para pistas de pádel: modelos y medidas | GIMPADEL'
    desc = 'Cubiertas de aluminio para pistas de pádel: modelos Line y Arena para una o varias pistas, calculadas según Eurocódigos. Medidas, ficha técnica y presupuesto.'
    f = lambda v: f'{v:.2f}'.replace('.', ',') + ' m'
    cards = ''.join(cub_card(pg, c, i) for i, c in enumerate(CUBIERTAS))
    head_r = ''.join(f'<th scope="col">{c["nombre"]}</th>' for c in CUBIERTAS)
    rows = [('Uso', [('1 pista o pistas en línea' if c['familia'] == 'Line' else '2 o más pistas en paralelo') for c in CUBIERTAS]),
            ('Cubre pasillos', ['No, solo la pista' if c['k'] == 'line-club' else 'Sí' for c in CUBIERTAS]),
            ('Ancho', [f(c['ancho']) for c in CUBIERTAS]), ('Largo', ['desde ' + f(c['largo']) for c in CUBIERTAS]),
            ('Altura lateral', [f(c['lat']) for c in CUBIERTAS]), ('Altura central', [f(c['cen']) for c in CUBIERTAS]),
            ('Viga principal', [c['viga'] for c in CUBIERTAS])]
    tb = ''.join(f'<tr><th scope="row">{esc(n)}</th>' + ''.join(f'<td>{esc(v)}</td>' for v in vs) + '</tr>' for n, vs in rows)
    comun = ''.join(f'<tr><th scope="row">{esc(n)}</th><td>{esc(d)}</td></tr>' for n, d in CUB_COMUN)
    vent = ''.join(f'<div><b>{esc(t)}</b><p>{esc(d)}</p></div>' for t, d in CUB_VENTAJAS)
    faq = [('¿Qué cubierta necesito para una sola pista de pádel?', 'La Line Club, de 10,70 m de ancho, cubre solo la zona de juego y se instala pegada a la pista. Si quieres cubrir también los pasillos de acceso y tener espacio para el juego fuera de pista, la opción es la Line Competition, de 15 m de ancho.'),
           ('¿Qué cubierta es mejor para varias pistas?', 'Si las pistas están en línea, una tras otra, los modelos Line son modulares y se alargan según el número de pistas. Si están en paralelo, una junto a otra, los modelos Arena, de 23 m de ancho, cubren dos o más pistas junto con pasillos, zonas de ocio, bar o vestuarios.'),
           ('¿Qué altura tiene una cubierta para pista de pádel?', 'Según el modelo, la altura central va de 9,60 m (Line Club) a 10,12 m (Arena Premier), y la altura lateral de 4,65 m a 6,60 m. El reglamento de pádel recomienda una altura libre mínima de 6 m sobre la zona de juego.'),
           ('¿De qué material es la cubierta?', 'La estructura es de aluminio anodizado o lacado (aleación 6082 T6), con uniones de acero galvanizado en caliente, membrana de PVC blanco de 700 g/m² con tratamiento ignífugo M2 y arriostramiento con cables de acero de 10 mm.'),
           ('¿Cuánto mide una cubierta para 4 pistas de pádel?', 'Con pistas en paralelo, una cubierta Arena de 23 m de ancho y unos 48 m de largo cubre cuatro pistas con sus pasillos, en una sola estructura sin pilares dentro de la zona de juego: unos 1.100 m² cubiertos. Es la solución que estamos ejecutando en Boadilla del Monte (Madrid).'),
           ('¿Se pueden abrir los laterales?', 'Sí. Las cortinas laterales son recogibles y pueden ser de PVC blanco o transparente, para ventilar de forma natural en los meses de calor y cerrar en invierno.'),
           ('¿Se puede ampliar la cubierta más adelante?', 'Sí. Todos los modelos tienen estructura modular y se pueden ampliar si el club crece y añade pistas.'),
           ('¿La cubierta cumple la normativa?', 'La estructura se calcula y fabrica conforme a los Eurocódigos, las normas estructurales europeas, y las membranas tienen clasificación de reacción al fuego M2. En cada proyecto revisamos además la normativa local y las cargas de viento y nieve de la ubicación.')]
    body = f'''{header(pg, 'cubiertas', solid=True)}
<main id="main">
<section class="ph-hero cbh"><div class="w shero"><div><nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span>Cubiertas para pistas de pádel</nav>
<span class="eb">Cubiertas</span><h1>Cubiertas para pistas de pádel: <em>juega los 12 meses</em></h1>
<p class="lead">Cubiertas de aluminio y membrana de PVC para una pista, varias pistas en línea o clubes completos en paralelo. Te entregamos pista y cubierta en un único proyecto, con un solo interlocutor.</p>
<div class="ctas" style="margin-top:28px"><a class="btn b2" href="{pg.u('?extra=cubierta#configurador')}">Pedir presupuesto</a><a class="btn b3" href="#modelos-cubierta">Ver modelos</a></div></div>
</div></section>
<section class="cbn" aria-label="Cubierta GIMPADEL en un club">{picture(pg, 'cubierta-gimpadel-club', 'Cubierta GIMPADEL de membrana blanca con cerramiento transparente sobre las pistas de pádel de un club, rodeada de jardín', '100vw', eager=True)}</section>
<section class="dark" style="padding:64px 0"><div class="w"><div class="vt4" style="margin-top:0">{vent}</div></div></section>
<section id="obra-cubierta"><div class="w">
<span class="eb">Obra realizada · La Milla del Río (León)</span><h2>Cubierta Line Club, <em>de la grúa al primer partido</em></h2>
<p class="lead">Una pista ya construida que pasa a jugarse todo el año: pórticos de aluminio izados con grúa, membrana de PVC blanco y cortinas laterales transparentes que se recogen para ventilar.</p>
<div class="obra">
<figure class="oa">{picture(pg, 'cubierta-obra-aerea', 'Vista aérea de la cubierta Line Club sobre la pista de pádel de La Milla del Río, León', '(max-width:860px) 100vw, 760px')}<figcaption>La cubierta terminada, junto al parque de La Milla del Río.</figcaption></figure>
<figure class="ob">{picture(pg, 'cubierta-obra-interior', 'Interior de la cubierta Line Club: pórticos de aluminio y membrana blanca sobre la pista', '(max-width:860px) 100vw, 420px')}<figcaption>Por dentro: luz natural difusa y altura libre para jugar.</figcaption></figure>
</div></div></section>
<section class="soft" id="cubierta-4-pistas"><div class="w">
<div class="g2" style="align-items:center">
<div><span class="eb">En ejecución · Be One Boadilla del Monte (Madrid)</span><h2>Una cubierta Arena <em>para 4 pistas</em></h2>
<p class="lead">Estamos ejecutando la cubierta del club Be One en Boadilla del Monte: cuatro pistas en paralelo bajo una sola estructura Arena Competition de 23 × 48 m, sin pilares dentro de las pistas.</p>
<div class="kv" style="margin-top:24px"><div><span>Superficie</span><b>1.104 m²</b></div><div><span>Altura central</span><b>10,26 m</b></div><div><span>Altura lateral</span><b>4,79 m</b></div></div></div>
<div class="rv">{svg_planta_4pistas()}<p style="font-size:.8rem;color:var(--mut);margin-top:6px">Planta: cuatro pistas de 20 × 10 m bajo una única cubierta, con pórticos cada 5 m.</p></div>
</div>
<div class="g2" style="align-items:start;margin-top:64px">
<div class="rv"><h3 style="font-size:1.3rem;margin:0 0 14px">Sección del pórtico</h3>{svg_alzado_arena()}<p style="font-size:.8rem;color:var(--mut);margin-top:6px">Alzado transversal: 23 m de luz libre sobre la pista, con altura de juego muy por encima de los mínimos de competición.</p></div>
<div><h3 style="font-size:1.3rem;margin:0 0 6px">Ficha técnica del proyecto</h3>
<table class="spec"><caption class="hp">Ficha técnica de la cubierta Arena Competition para cuatro pistas de pádel</caption><tbody><tr><th scope="row">Modelo</th><td>Arena Competition · 23 × 48 m</td></tr><tr><th scope="row">Pórticos</th><td>Perfil de 240 × 110 mm en aluminio 6082 T6, cada 5 m</td></tr><tr><th scope="row">Correas principales</th><td>125 × 75 × 3 mm, aluminio 6061 T6</td></tr><tr><th scope="row">Correas secundarias</th><td>60 × 60 × 2,5 mm, aluminio 6061 T6</td></tr><tr><th scope="row">Uniones</th><td>Acero de 4–5 mm galvanizado en caliente por inmersión</td></tr><tr><th scope="row">Tornillería</th><td>M16 clase 8.8 con tuercas autoblocantes</td></tr><tr><th scope="row">Arriostramiento</th><td>Cable de acero con tensores M16</td></tr><tr><th scope="row">Cubrición</th><td>Lona de PVC blanca de 700 g/m², laterales de PVC transparente</td></tr><tr><th scope="row">Acabado</th><td>Aluminio anodizado o lacado en el RAL del club</td></tr><tr><th scope="row">Anclaje</th><td>4 pernos M20 × 600 por apoyo sobre zapata de 1,2 × 1,2 × 1,5 m</td></tr><tr><th scope="row">Cálculo</th><td>Según Eurocódigos, con viento y nieve del emplazamiento</td></tr></tbody></table></div>
</div></div></section>
<section id="modelos-cubierta"><div class="w">
<span class="eb">Modelos</span><h2>Line para pistas en línea, <em>Arena para pistas en paralelo</em></h2>
<p class="lead">Los modelos <b>Line</b> cubren una pista o varias colocadas una tras otra: el Club cubre solo el área de juego y el Competition también los pasillos de circulación y acceso. Los modelos <b>Arena</b> cubren dos o más pistas en paralelo y pueden incluir pasillos, zonas de ocio, bar, vestuarios o zonas técnicas.</p>
<div class="g2c" style="margin-top:44px">{cards}</div>
</div></section>
<section class="soft"><div class="w">
<span class="eb">Comparativa</span><h2>Medidas de las <em>cubiertas</em></h2>
<div class="scroll"><table class="cmp2"><caption class="hp">Comparativa de medidas de las cubiertas para pistas de pádel</caption><thead><tr><th scope="col">Modelo</th>{head_r}</tr></thead><tbody>{tb}</tbody></table></div>
<h3 style="margin:48px 0 8px;font-size:1.3rem">Especificaciones comunes a todos los modelos</h3>
<table class="spec"><caption class="hp">Especificaciones técnicas comunes de las cubiertas</caption><tbody>{comun}</tbody></table>
<div class="gal2"><figure>{picture(pg, 'cubierta-interior', 'Interior de una cubierta Line sobre una pista de pádel', '(max-width:860px) 100vw, 600px')}<figcaption>Line: luz natural difusa a través de la membrana de PVC.</figcaption></figure>
<figure>{picture(pg, 'cubierta-arena-interior', 'Interior de una cubierta Arena sobre dos pistas de pádel en paralelo', '(max-width:860px) 100vw, 600px')}<figcaption>Arena: varias pistas en paralelo bajo una única estructura diáfana.</figcaption></figure></div>
</div></section>
<section><div class="w g2" style="align-items:start;margin-bottom:56px"><div class="prose">
<h2 style="margin-top:0">Cómo trabajamos tu cubierta</h2>
<ol style="padding-left:1.2rem"><li><b>Proyecto.</b> Nos cuentas la ubicación, el número de pistas y cómo usarás el espacio; estudiamos el encaje de pista y cubierta.</li>
<li><b>Personalización.</b> Eliges modelo, acabados, colores y opciones para que la instalación refleje la identidad de tu club.</li>
<li><b>Fabricación.</b> Estructura calculada y fabricada conforme a los Eurocódigos y a los estándares internacionales de calidad y seguridad.</li>
<li><b>Logística.</b> Embalaje profesional, protección y entrega en plazo, en España y en el extranjero.</li>
<li><b>Instalación.</b> Montaje por equipos especializados, coordinado con la instalación de tus pistas GIMPADEL.</li></ol></div>
<div class="gal1"><figure style="margin:0">{picture(pg, 'cubierta-obra-montaje', 'Vista aérea del montaje de una cubierta para pista de pádel con camión grúa', '(max-width:960px) 100vw, 600px')}<figcaption>Montaje de los pórticos con camión grúa, en el día.</figcaption></figure><figure style="margin:0">{picture(pg, 'cubierta-obra-estructura', 'Pórticos de aluminio de una cubierta montados alrededor de una pista de pádel existente', '(max-width:960px) 100vw, 600px')}<figcaption>Estructura de aluminio alrededor de la pista, antes de tender la membrana.</figcaption></figure></div></div>
<div class="w prose">
<div class="note">Las medidas son de referencia. El largo depende del número de pistas y cada cubierta se adapta a los requisitos técnicos, arquitectónicos y de uso del proyecto. ¿Prefieres no hacer obra en el suelo? Combínala con nuestra <a href="{pg.u('plataforma-portatil-pista-padel/')}" style="text-decoration:underline">plataforma portátil</a>.</div>
<h2>Preguntas frecuentes sobre cubiertas</h2>{faq_html(faq)}
<p style="margin-top:32px"><a class="btn b1" href="{pg.u('?extra=cubierta#configurador')}">Configura tu pista y pide la cubierta →</a></p>
</div></section>
</main>
{footer(pg)}
{BASE_JS}
</body></html>'''
    items = [{'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'Product', 'name': f'Cubierta para pistas de pádel {c["nombre"]}', 'description': c['corto'],
              'brand': {'@id': SITE + '/#org'}, 'countryOfOrigin': 'PT', 'url': pg.canonical + '#' + c['k'], 'category': 'Cubiertas para pistas de pádel', 'image': f'{SITE}/assets/img/cubierta-{c["k"]}-og.jpg',
              'additionalProperty': [{'@type': 'PropertyValue', 'name': n, 'value': v, 'unitCode': 'MTR'} for n, v in (('Ancho', c['ancho']), ('Largo mínimo', c['largo']), ('Altura lateral', c['lat']), ('Altura central', c['cen']))]
              + [{'@type': 'PropertyValue', 'name': n, 'value': d} for n, d in CUB_COMUN[:5]]}} for i, c in enumerate(CUBIERTAS)]
    schema = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Cubiertas para pistas de pádel', 'itemListElement': items},
              faq_ld(faq), crumbs_ld(pg, [('Inicio', ''), ('Cubiertas para pistas de pádel', pg.path)])]
    return pg, head(pg, title, desc, schema, og_img='cubierta-gimpadel-club') + body


def page_plataformas():
    pg = Page('plataformas-pista-padel/')
    title = 'Plataformas para pistas de pádel: portátil y flotante'
    desc = 'Plataformas GIMPADEL para pistas de pádel: portátil, para montar la pista sin obra civil en 1-2 días, o flotante, para jugar sobre lagos y puertos.'
    def card(href, img, alt, eb, h, li, go):
        lis = ''.join(f'<li>{esc(x)}</li>' for x in li)
        return (f'<a class="plc" href="{pg.u(href)}"><div class="pli">{picture(pg, img, alt, "(max-width:960px) 100vw, 600px")}</div>'
                f'<div class="plt"><span class="eb">{eb}</span><h2>{h}</h2><ul>{lis}</ul><span class="btn b1">{go} →</span></div></a>')
    cmp = [('Dónde', 'En tierra: solares, naves, cubiertas, parkings', 'Sobre el agua: lagos, embalses, puertos'),
           ('Obra civil', 'No necesita', 'No necesita: se ancla al fondo'),
           ('Instalación', '1–2 días por pista', 'Proyecto a medida según el emplazamiento'),
           ('Desnivel', 'Salva hasta 1,50 m', '—'),
           ('Reutilizable', 'Sí, 100 % desmontable', 'Sí, modular'),
           ('Ideal para', 'Clubes, eventos, espacios temporales', 'Eventos, hoteles, resorts y destinos')]
    trs = ''.join(f'<tr><th scope="row">{esc(a)}</th><td>{esc(b)}</td><td>{esc(c)}</td></tr>' for a, b, c in cmp)
    faq = [('¿Qué diferencia hay entre la plataforma portátil y la flotante?', 'La portátil es una base modular para instalar la pista en tierra sin obra civil. La flotante es un sistema distinto, diseñado para instalar la pista sobre el agua y anclarla al fondo.'),
           ('¿Qué pistas se pueden montar sobre las plataformas?', 'Cualquier modelo de la gama Berilio: Pro, Panoramic o Full Panoramic. Cada proyecto se estudia para elegir el más adecuado.'),
           ('¿Cómo pido presupuesto?', 'Cuéntanos dónde quieres instalar la pista desde la página de contacto o por WhatsApp. Te respondemos en menos de 24 h.')]
    body = f'''{header(pg, 'plataforma', solid=True)}
<main id="main">
<section class="ph-hero hbg plh">{picture(pg, 'plataforma-terraza', 'Pista de pádel GIMPADEL de vidrio sobre plataforma portátil en la terraza de un edificio de oficinas, con bancos GIMPADEL', '100vw', eager=True)}<div class="w"><nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span>Plataformas para pistas de pádel</nav>
<span class="eb">Plataformas GIMPADEL</span><h1>Plataformas para pistas de pádel: <em>en tierra o sobre el agua</em></h1>
<p class="lead">Monta tu pista donde otros no pueden. Sin obra civil sobre cualquier superficie, o flotando sobre un lago. Diseñamos, fabricamos e instalamos plataforma y pista.</p></div></section>
<section><div class="w plg2">
{card('plataforma-portatil-pista-padel/', 'plataforma-terraza-card', 'Pista de pádel GIMPADEL sobre plataforma portátil en una terraza urbana', 'Plataforma portátil', 'Tu pista, <em>sin obra</em>', ['Se instala en 1–2 días por pista', 'Salva desniveles de hasta 1,50 m', 'Aluminio y paneles VIROC, 100 % reutilizable'], 'Ver plataforma portátil')}
{card('plataforma-flotante-pista-padel/', 'proyecto-arosa-lago-flotante', 'Pista de pádel GIMPADEL sobre una plataforma flotante en el lago de Arosa, Suiza', 'Plataforma flotante', 'Juega <em>sobre el agua</em>', ['Lagos, embalses, puertos y dársenas', 'Anclada al fondo, con pasarela desde la orilla', 'Caso real: lago de Arosa (Suiza), 2025'], 'Ver plataforma flotante')}
</div></section>
<section class="soft"><div class="w"><span class="eb">Comparativa</span><h2>¿Qué plataforma <em>necesitas?</em></h2>
<div class="tbl-w"><table class="fx-tab plcmp"><thead><tr><th></th><th scope="col">Portátil</th><th scope="col">Flotante</th></tr></thead><tbody>{trs}</tbody></table></div></div></section>
<section><div class="w prose"><h2>Preguntas frecuentes sobre las plataformas</h2>{faq_html(faq)}
<p style="margin-top:32px"><a class="btn b1" href="{pg.u('contacto/')}">Cuéntanos tu proyecto →</a></p></div></section>
</main>
{footer(pg)}
{BASE_JS}
</body></html>'''
    schema = [faq_ld(faq), crumbs_ld(pg, [('Inicio', ''), ('Plataformas para pistas de pádel', pg.path)])]
    return pg, head(pg, title, desc, schema, og_img='plataforma-terraza') + body


def page_plataforma():
    pg = Page('plataforma-portatil-pista-padel/')
    title = 'Plataforma portátil para pistas de pádel, sin obra | GIMPADEL'
    desc = 'Plataforma portátil para montar una pista de pádel sin obra civil: aluminio 6005 T6, paneles VIROC, salva desniveles de 1,50 m y se instala en 1-2 días.'
    vent = ''.join(f'<div><b>{esc(t)}</b><p>{esc(d)}</p></div>' for t, d in PLAT_VENTAJAS)
    capas = ''.join(f'<div class="capa"><i>{n}</i><div><h3>{esc(t)}</h3><ul>' + ''.join(f'<li>{esc(x)}</li>' for x in li) + '</ul></div></div>' for n, t, li in PLAT_CAPAS)
    spec = [('Instalación', '1–2 días por pista'), ('Uso', 'Interior y exterior'), ('Desnivel máximo', 'Hasta 1,50 m con pies autonivelantes'),
            ('Estructura', 'Aluminio extruido 6005 T6, modular, montaje por encaje'), ('Módulo', '2,5 × 2,5 m entre pies, retícula de 1,25 × 1,25 m'),
            ('Pies regulables', '0,2 · 0,4 · 0,7 · 1,0 · 1,5 m'), ('Vigas', '2,5 m y 1,25 m, perfil reforzado de 150 × 55 mm'),
            ('Marco perimetral', 'Acero galvanizado en caliente, lacado en el color elegido, refuerzo interior de 10 mm en los anclajes'),
            ('Tablero', 'Paneles VIROC de 22 mm, gris cemento, reacción al fuego B-s1,d0 (EN 13501-1)'),
            ('Carga de uso', '4 kN/m² repartida sobre el tablero'), ('Carga máxima por pie', '25 kN'),
            ('Tornillería', 'Clase 8.8'), ('Cálculo según', 'EN 1990, EN 1993-1-1, EN 1993-1-8, EN 1999-1-1 y EN 13782'),
            ('Sistema', 'Modular, ampliable, 100 % desmontable y reutilizable'), ('Fabricación', 'Portugal')]
    sp = ''.join(f'<tr><th scope="row">{esc(n)}</th><td>{esc(d)}</td></tr>' for n, d in spec)
    perf = [('Viga reforzada', '150 × 55 mm', 'Forma las vigas de 2,5 m y de 1,25 m con los perfiles macho y hembra.'),
            ('Pilar exterior', '93 × 93 mm', 'El pie: se desliza sobre el pilar interior para fijar la altura.'),
            ('Pilar interior', '54 × 54 mm', 'Se regula dentro del exterior y apoya en el suelo.'),
            ('Conectores', '100 × 18 y 88 × 48 mm', 'Unen vigas y pies por encaje, sin soldaduras en obra.')]
    pf = ''.join(f'<div class="ppf"><b>{esc(a)}</b><span>{esc(b)}</span><p>{esc(c)}</p></div>' for a, b, c in perf)
    pies = ''.join(f'<span>{h}</span>' for h in ('0,2 m', '0,4 m', '0,7 m', '1,0 m', '1,5 m'))
    datos = [('4 kN/m²', 'carga de uso repartida sobre el tablero'), ('25 kN', 'carga máxima que transmite cada pie al suelo'),
             ('6005 T6', 'aleación de aluminio de alta resistencia'), ('8.8', 'clase de la tornillería')]
    dt = ''.join(f'<div><b>{esc(a)}</b><p>{esc(b)}</p></div>' for a, b in datos)
    chips = ''.join(f'<button type="button" class="p3d-b" data-l="{i}" aria-pressed="false"><i>{i + 1}</i>{esc(t)}</button>'
                    for i, t in enumerate(['Estructura', 'Fijación perimetral', 'Paneles VIROC', 'Pista']))
    faq = [('¿Se puede instalar una pista de pádel sin obra civil?', 'Sí. La plataforma portátil sustituye a la solera de hormigón: se apoya sobre pies regulables, se nivela y sobre ella se ancla directamente la pista. No necesita obra civil compleja.'),
           ('¿Cuánto se tarda en montar la plataforma?', 'Entre uno y dos días por pista. Primero se monta la estructura de aluminio y el marco perimetral, después se colocan los paneles VIROC y la plataforma queda lista para instalar la pista.'),
           ('¿Sirve para terrenos con desnivel?', 'Sí. Los pies autonivelantes, disponibles en alturas de 0,2 a 1,5 m, salvan diferencias de nivel de hasta 1,50 m.'),
           ('¿Qué carga soporta la plataforma?', 'Está calculada para una carga de uso de 4 kN/m² repartida sobre el tablero. Cada pie transmite al suelo como máximo 25 kN, por lo que antes de montar estudiamos el terreno y, si hace falta, prevemos apoyos para repartir mejor la carga.'),
           ('¿Con qué normas está calculada?', 'Con los Eurocódigos EN 1990, EN 1993-1-1 y EN 1993-1-8 (acero), EN 1999-1-1 (aluminio) y la norma EN 13782 de estructuras temporales.'),
           ('¿Se puede usar en exterior?', 'Sí, es apta para interior y exterior. Los paneles VIROC, de madera y cemento, resisten cargas, impactos, fuego, heladas y hongos.'),
           ('¿Se puede trasladar a otra ubicación?', 'Sí. Es 100 % desmontable y reutilizable, y su diseño facilita el transporte y la manipulación. Es una buena solución para instalaciones temporales, eventos o espacios en los que no se quiere hacer obra.'),
           ('¿Qué pista puedo instalar sobre la plataforma?', 'La estructura viene preparada para la instalación directa de la pista, con los taladros de anclaje necesarios. Te la entregamos coordinada con tu pista GIMPADEL Berilio Pro, Panoramic o Full Panoramic.')]
    bundle = pg.a('js/plataforma3d.bundle.js') + '?v=' + __import__('hashlib').md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'assets', 'js', 'plataforma3d.bundle.js'), 'rb').read()).hexdigest()[:8]
    ficha = ficha_block(pg, 'plataforma', {'nombre': 'plataforma portátil', 'slug': 'plataforma-portatil'},
                        li=['Las 4 capas del sistema y sus materiales', 'Módulo, perfiles de aluminio y alturas de pie', 'Cargas admisibles y normas de cálculo', 'Fotos de los detalles y datos de instalación', 'Disponible en español, inglés, francés, alemán, italiano y portugués'],
                        meta='PDF · 3 páginas · menos de 2 MB',
                        cfg=f'¿Quieres presupuesto de pista y plataforma? <a href="{pg.u("?extra=plataforma#configurador")}">Configura tu pista</a> y te lo enviamos.')
    body = f'''{header(pg, 'plataforma', solid=True)}
<main id="main">
<section class="ph-hero"><div class="w shero"><div><nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span><a href="{pg.u('plataformas-pista-padel/')}">Plataformas</a><span>/</span>Plataforma portátil</nav>
<span class="eb">Plataforma portátil</span><h1>Plataforma portátil para pistas de pádel: <em>tu club, casi en cualquier lugar</em></h1>
<p class="lead">Una base de aluminio robusta y rápida de instalar que sustituye a la solera: sin obra civil compleja, en interior o exterior, y lista para anclar tu pista en uno o dos días.</p>
<div class="ctas" style="margin-top:28px"><a class="btn b2" href="{pg.u('?extra=plataforma#configurador')}">Pedir presupuesto</a><a class="btn b3" href="#ficha">Descargar ficha técnica</a></div></div>
<div class="shi">{picture(pg, 'plataforma-terraza-card', 'Pista de pádel GIMPADEL de vidrio sobre plataforma portátil en una terraza urbana', '(max-width:960px) 100vw, 560px', eager=True)}</div></div></section>
<section class="dark" style="padding:64px 0"><div class="w"><div class="vt4" style="margin-top:0">{vent}</div></div></section>
<section id="despiece" aria-labelledby="p3d-t"><div class="w">
<div class="p3d-h"><span class="eb">Despiece en 3D</span><h2 id="p3d-t">Cuatro capas y <em>lista para jugar</em></h2>
<p class="lead">Gira el modelo y separa las capas: estructura de aluminio, fijación perimetral, paneles VIROC y, encima, la pista. Una vez montados la estructura y el marco, se colocan los paneles y la plataforma queda lista para anclar la pista.</p></div>
<div class="p3d-g"><div class="p3d" data-src="{bundle}">
<div class="p3d-c">{svg_plataforma()}</div>
<div class="p3d-ui"><label class="p3d-sl"><span>Montada</span><input type="range" min="0" max="100" value="0" step="1" aria-label="Grado de despiece de la plataforma, de montada a despiece completo"><span>Despiece</span></label>
<div class="p3d-ch" role="group" aria-label="Destacar una capa">{chips}</div><p class="p3d-n">Arrastra para girar el modelo</p></div></div>
<div class="p3d-l">{capas}</div></div>
</div></section>
<section class="soft" aria-labelledby="mod-t"><div class="w">
<span class="eb">Sistema modular</span><h2 id="mod-t">Un módulo de 2,5 m <em>que crece contigo</em></h2>
<div class="ppm"><div><p class="lead">La plataforma se construye con módulos de 2,5 × 2,5 m. Las vigas de 2,5 m unen los pies y las de 1,25 m cierran los vanos interiores: queda una retícula de 1,25 × 1,25 m sobre la que apoyan los paneles. Para ampliarla basta con añadir módulos.</p>
<h3 class="ppt">Alturas de pie disponibles</h3><div class="pph">{pies}</div>
<p class="sm2" style="white-space:normal;margin-top:12px">Los pies autonivelantes salvan desniveles de hasta 1,50 m: la plataforma queda plana aunque el terreno no lo esté.</p></div>
<div class="ppfs">{pf}</div></div>
</div></section>
<section class="dark" aria-labelledby="dat-t" style="padding:72px 0"><div class="w">
<span class="eb">Datos estructurales</span><h2 id="dat-t">Calculada como una estructura, <em>no como un suelo</em></h2>
<div class="vt4">{dt}</div>
<p class="sm2" style="white-space:normal;margin-top:24px;max-width:820px">Cálculo según los Eurocódigos EN 1990, EN 1993-1-1 y EN 1993-1-8 (acero), EN 1999-1-1 (aluminio) y la norma EN 13782 de estructuras temporales. Como cada pie puede transmitir hasta 25 kN, antes de montar estudiamos el terreno y, si hace falta, prevemos apoyos para repartir la carga.</p>
</div></section>
<section><div class="w prose">
<h2>Ficha técnica de la plataforma</h2>
<table class="spec"><caption class="hp">Especificaciones de la plataforma portátil para pistas de pádel</caption><tbody>{sp}</tbody></table>
<h2>Detalles del sistema</h2>
<div class="gal3"><figure>{picture(pg, 'plataforma-detalle-marco', 'Marco perimetral de la plataforma portátil con los pies autonivelantes', '(max-width:860px) 100vw, 260px')}<figcaption>Marco perimetral sobre pies autonivelantes, disponibles en varios tamaños.</figcaption></figure>
<figure>{picture(pg, 'plataforma-detalle-paneles', 'Paneles VIROC de 22 mm en gris cemento montados sobre la plataforma', '(max-width:860px) 100vw, 260px')}<figcaption>Paneles VIROC de 22 mm en gris cemento.</figcaption></figure>
<figure>{picture(pg, 'plataforma-detalle-anclaje', 'Anclaje del pilar de la pista de pádel al marco perimetral de la plataforma', '(max-width:860px) 100vw, 260px')}<figcaption>Anclaje de la pista al marco perimetral, con conexión por encaje.</figcaption></figure></div>
<p>Diseñada para transportarse, manipularse e instalarse con facilidad, y para desmontarse y reutilizarse por completo. Es la base ideal para nuestras <a href="{pg.u('#proyectos')}" style="text-decoration:underline">pistas móviles para eventos</a>, para terrazas y cubiertas de edificios, solares temporales o naves sin solera.</p>
</div></section>
{ficha}
<section class="soft"><div class="w prose">
<h2>Preguntas frecuentes sobre la plataforma</h2>{faq_html(faq)}
<p style="margin-top:32px"><a class="btn b1" href="{pg.u('?extra=plataforma#configurador')}">Configura tu pista con plataforma →</a></p>
</div></section>
</main>
{footer(pg)}
{BASE_JS}
{FICHA_JS}
<script>(function(){{var b=document.querySelector('.p3d');if(!b||!('IntersectionObserver' in window))return;try{{var c=document.createElement('canvas');if(!(c.getContext('webgl2')||c.getContext('webgl')))return}}catch(e){{return}}
new IntersectionObserver(function(es,o){{if(!es[0].isIntersecting)return;o.disconnect();var s=document.createElement('script');s.src=b.dataset.src;s.onload=function(){{var v=b.querySelector('.p3d-c>svg');v&&v.remove()}};document.body.appendChild(s)}},{{rootMargin:'400px'}}).observe(b)}})();</script>
</body></html>'''
    prod = {'@context': 'https://schema.org', '@type': 'Product', 'name': 'Plataforma portátil para pistas de pádel', 'description': desc, 'brand': {'@id': SITE + '/#org'},
            'countryOfOrigin': 'PT', 'category': 'Plataformas para pistas de pádel', 'url': pg.canonical, 'image': SITE + '/assets/img/plataforma-terraza-og.jpg',
            'additionalProperty': [{'@type': 'PropertyValue', 'name': n, 'value': d} for n, d in spec[:-1]]}
    schema = [prod, faq_ld(faq), crumbs_ld(pg, [('Inicio', ''), ('Plataformas', 'plataformas-pista-padel/'), ('Plataforma portátil', pg.path)])]
    return pg, head(pg, title, desc, schema, og_img='plataforma-terraza') + body


def page_flotante():
    pg = Page('plataforma-flotante-pista-padel/')
    title = 'Plataforma flotante: pista de pádel sobre el agua | GIMPADEL'
    desc = 'Pista de pádel sobre el agua: plataforma flotante modular, de hormigón o móvil, insumergible y anclada al fondo. Ficha técnica y caso real en Arosa (Suiza).'
    kpi = [('Insumergible', 'flotadores integrados, sin óxido y con muy poco mantenimiento'), ('11,5–12 × 22 m', 'de superficie por pista, ampliable con más módulos'),
           ('3–4 meses', 'de plazo en proyectos estándar; 6–9 en complejos'), ('2–3 días', 'de montaje y anclaje por pista sobre el agua')]
    kp = ''.join(f'<div><b>{esc(a)}</b><p>{esc(b)}</p></div>' for a, b in kpi)
    sist = [('Plataforma modular', 'La más económica', ['Fácil de transportar: un camión por pista', 'Rápida de instalar y de retirar', 'Para aguas tranquilas y protegidas', 'Ideal para construir por fases o de temporada']),
            ('Hormigón flotante', 'Para instalaciones permanentes', ['Diseñada para el lugar y el modelo de negocio', 'Admite amarres de barcos grandes', 'Gran capacidad para zonas de servicio y cubiertas', 'Muchas opciones de distribución']),
            ('Pista móvil', 'Fija o remolcable', ['Fabricada con materiales reciclados', 'Se usa en un sitio o se remolca a otro', 'Resiste bien el oleaje', 'Pensada para resorts, puertos y superyates'])]
    sg = ''.join(f'<div class="capa"><i>{n + 1}</i><div><h3>{esc(t)}</h3><p class="sm2" style="white-space:normal;margin:2px 0 8px;font-weight:700;color:var(--blue,#4A72B2)">{esc(sub)}</p><ul>' + ''.join(f'<li>{esc(x)}</li>' for x in li) + '</ul></div></div>' for n, (t, sub, li) in enumerate(sist))
    para = [('Hoteles y resorts', 'Una experiencia única para los huéspedes, integrada en el paisaje del lago, la playa o el puerto.'),
            ('Puertos y clubes náuticos', 'Un destino al que se llega en barco: pista, amarres y terraza en el mismo muelle.'),
            ('Ciudades y destinos', 'Un reclamo turístico y deportivo en el centro urbano o en el frente marítimo, sin ocupar suelo.'),
            ('Eventos y marcas', 'Una pista sobre el agua convierte cualquier torneo o activación de marca en una imagen que se comparte sola.')]
    pv = ''.join(f'<div><b>{esc(t)}</b><p>{esc(d)}</p></div>' for t, d in para)
    por = ['Donde no se puede construir en tierra, o el suelo es caro', 'Tramitación más sencilla que una obra fija', 'Se mueve, se transporta y se reutiliza', 'Materiales reciclables y sin cimentación', 'Accesible también por el agua', 'Plataforma multiuso: pádel, eventos, ocio']
    pr = ''.join(f'<li>✓ {esc(x)}</li>' for x in por)
    spec = [('Superficie por pista', '11,5 × 22 m (modular) · 12 × 22 m (hormigón y móvil)'), ('Estructura', 'Módulos de aluminio o acero, hormigón o fibra de vidrio reciclada'),
            ('Flotación', 'Flotadores integrados · insumergible y sin óxido'), ('Tablero', 'Para exterior, con drenaje para secar rápido tras la lluvia'), ('Unión de módulos', 'Rígida, para una pista estable y cómoda de jugar'),
            ('Anclaje', 'Calculado para cada emplazamiento · normalmente amarre submarino'), ('Acceso', 'Pasarela desde la orilla, accesible si el proyecto lo requiere'),
            ('Pista', 'Berilio Pro, Panoramic o Full Panoramic · kit portátil para eventos y temporada'), ('Ampliación', 'Sin tamaños fijos: se puede ampliar más adelante'),
            ('Plazo de entrega', '3–4 meses (pistas) · 6–9 meses (complejos) · posible por fases'), ('Mantenimiento', 'Muy bajo · larga vida útil y alto valor de reventa')]
    sp = ''.join(f'<tr><th>{esc(a)}</th><td>{esc(b)}</td></tr>' for a, b in spec)
    pasos = [('Estudio previo', ['Diseño conceptual y viabilidad técnica', 'Renders y documentación para permisos e inversores']),
             ('Preconstrucción', ['Diseño ajustado al lugar y al transporte', 'Plan de entrega y de obra']),
             ('Fabricación y montaje', ['Plataforma, pista Berilio y anclaje', 'Montaje sobre el agua con supervisión en obra']),
             ('Postventa', ['Garantía y revisiones de calidad', 'Inspección anual opcional'])]
    capas = ''.join(f'<div class="capa"><i>{n + 1}</i><div><h3>{esc(t)}</h3><ul>' + ''.join(f'<li>{esc(x)}</li>' for x in li) + '</ul></div></div>' for n, (t, li) in enumerate(pasos))
    faq = [('¿Se puede instalar una pista de pádel sobre el agua?', 'Sí. GIMPADEL diseña e instala plataformas flotantes para pistas de pádel. En 2025 instalamos una Berilio Full Panoramic sobre el lago de Arosa (Suiza), anclada al fondo y con pasarela de acceso desde la orilla.'),
           ('¿Qué tamaño tiene la plataforma?', 'Cada pista necesita una superficie de unos 11,5 × 22 m en la versión modular y de 12 × 22 m en la de hormigón o la móvil. Como es modular, no hay tamaños fijos: se pueden añadir pistas, pasarelas, terrazas o zonas de servicio, ahora o más adelante.'),
           ('¿Puede hundirse?', 'No. Los módulos llevan los flotadores integrados y son insumergibles. Además no se oxidan y necesitan muy poco mantenimiento.'),
           ('¿Cómo se sujeta la plataforma?', 'Con un sistema de anclaje calculado para cada emplazamiento, según la profundidad, el fondo, el viento y el oleaje. Lo más habitual es un amarre submarino. Los módulos se unen de forma rígida para que la pista sea estable.'),
           ('¿Aguanta el oleaje?', 'La plataforma modular está pensada para aguas tranquilas y protegidas, como lagos, embalses o dársenas. Para zonas con más oleaje recomendamos la plataforma de hormigón o la pista móvil, que resiste bien las olas.'),
           ('¿Cuánto se tarda?', 'Entre 3 y 4 meses desde el pedido para una pista estándar y entre 6 y 9 meses para complejos con más servicios. El montaje y el anclaje sobre el agua llevan 2 o 3 días por pista. El proyecto se puede hacer por fases.'),
           ('¿Qué pista se puede montar encima?', 'Cualquiera de nuestros modelos Berilio. En Arosa instalamos una Berilio Full Panoramic: sin pilares en las esquinas, el lago y la montaña forman parte del juego. Para eventos o uso de temporada se puede usar una pista con kit portátil.'),
           ('¿Hace falta permiso?', 'Sí, pero suele ser más sencillo que el de una obra fija. En el estudio previo preparamos el diseño, los renders y la documentación técnica para los permisos y las autoridades.'),
           ('¿Es el mismo sistema que la plataforma portátil?', 'No. La plataforma portátil es una base para instalar la pista en tierra sin obra civil. La plataforma flotante es un sistema distinto, diseñado para trabajar sobre el agua.')]
    ficha = ficha_block(pg, 'flotante', {'nombre': 'plataforma flotante', 'slug': 'plataforma-flotante'},
                        li=['Los tres sistemas: modular, hormigón flotante y pista móvil', 'Superficie, estructura, flotación y anclaje', 'Plazos, montaje y mantenimiento', 'Cómo trabajamos, del estudio previo a la postventa', 'Disponible en español, inglés, francés, alemán, italiano y portugués'],
                        meta='PDF · 3 páginas · menos de 1 MB',
                        cfg=f'¿Quieres estudiar tu proyecto? <a href="{pg.u("contacto/")}">Cuéntanos dónde</a> y te respondemos en menos de 24 h.')
    body = f'''{header(pg, 'flotante', solid=True)}
<main id="main">
<section class="ph-hero"><div class="w shero"><div><nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span><a href="{pg.u('plataformas-pista-padel/')}">Plataformas</a><span>/</span>Plataforma flotante</nav>
<span class="eb">Plataforma flotante GIMPADEL</span><h1>Plataforma flotante para pistas de pádel: <em>juega sobre el agua</em></h1>
<p class="lead">Instalamos tu pista sobre lagos, embalses, puertos deportivos y dársenas. Una plataforma modular, insumergible y anclada al fondo, para hoteles, puertos, ciudades y eventos que quieren algo que nadie más tiene.</p>
<div class="ctas" style="margin-top:28px"><a class="btn b2" href="{pg.u('contacto/')}">Pide tu plataforma flotante</a><a class="btn b3" href="#ficha">Descargar ficha técnica</a></div></div>
<div class="shi">{picture(pg, 'proyecto-arosa-lago-flotante', 'Pista de pádel Berilio Full Panoramic de GIMPADEL sobre una plataforma flotante en el lago de Arosa, Suiza', '(max-width:960px) 100vw, 560px', eager=True)}</div></div></section>
<section class="dark" style="padding:64px 0"><div class="w"><div class="vt4" style="margin-top:0">{kp}</div></div></section>
<section aria-labelledby="sis-t"><div class="w g2" style="align-items:start">
<div><span class="eb">Tres sistemas</span><h2 id="sis-t">Una plataforma <em>para cada agua</em></h2>
<p class="lead">La solución final, la distribución y el anclaje se eligen cuando conocemos el lugar exacto y tu modelo de negocio. Todas son modulares, insumergibles y sin óxido.</p>
<h3 class="ppt" style="margin-top:28px">Por qué sobre el agua</h3><ul class="chk" style="margin-top:14px;list-style:none;display:grid;gap:8px">{pr}</ul></div>
<div>{sg}</div>
</div></section>
<section class="dark" id="arosa"><div class="w">
<div class="g2" style="align-items:end;gap:32px"><div><span class="eb">Proyecto · Arosa, Suiza · 2025</span><h2>Una pista de pádel <em>sobre un lago de los Alpes</em></h2></div>
<p class="lead" style="color:#d5d9df">En 2025 instalamos en el lago de Arosa una <a href="{pg.u('pistas/berilio-full-panoramic/')}" style="color:#fff;text-decoration:underline">Berilio Full Panoramic</a> sobre nuestra plataforma flotante, anclada al fondo y con pasarela de acceso desde la orilla. Un proyecto promovido por Padelta junto a Emmi Energy Milk y Nivea Sun.</p></div>
<div class="flt">
<figure class="f1">{picture(pg, 'flotante-arosa-amanecer', 'Pista de pádel Berilio Full Panoramic de GIMPADEL sobre una plataforma flotante en el lago de Arosa, Suiza, al amanecer', '(max-width:860px) 100vw, 420px')}</figure>
<figure>{picture(pg, 'flotante-arosa-juego', 'Partido en la pista de pádel flotante de Arosa con pasarela de acceso desde la orilla', '(max-width:860px) 100vw, 560px')}<figcaption>Partidos con público en la orilla y acceso por pasarela.</figcaption></figure>
<figure>{picture(pg, 'flotante-arosa-bosque', 'Pista de pádel Berilio Full Panoramic flotante en el lago de Arosa rodeada de bosque', '(max-width:860px) 50vw, 280px')}<figcaption>Full Panoramic: sin pilares en las esquinas, el lago entra en el juego.</figcaption></figure>
<figure>{picture(pg, 'flotante-arosa-montaje', 'Montaje de la plataforma flotante para la pista de pádel en el lago de Arosa', '(max-width:860px) 50vw, 280px')}<figcaption>Montaje modular de la plataforma sobre el agua.</figcaption></figure>
</div>
</div></section>
<section class="soft"><div class="w"><span class="eb">Para quién</span><h2>Pensada para <em>sorprender</em></h2><div class="vt4">{pv}</div></div></section>
<section><div class="w prose">
<h2>Especificaciones de la plataforma flotante</h2>
<table class="spec"><caption class="hp">Especificaciones de la plataforma flotante para pistas de pádel</caption><tbody>{sp}</tbody></table>
<h2>Más que una pista</h2>
<p>Sobre la plataforma caben varias pistas, pasarelas, zonas de servicio, bar, terraza, vestuarios o amarres para barcos. También se pueden añadir redes de extensión, puertas y zonas alrededor de la pista para jugar con más seguridad y comodidad. La distribución se define contigo en el estudio previo, antes de pedir los permisos.</p>
</div></section>
<section class="soft"><div class="w g2" style="align-items:start">
<div><span class="eb">Cómo trabajamos</span><h2>Un único interlocutor, <em>de la orilla a la pista</em></h2>
<p class="lead">Cada proyecto flotante es único: sus condiciones, su presupuesto y su plan de negocio. Por eso empezamos con un estudio previo que ahorra mucho dinero al final.</p></div>
<div>{capas}</div>
</div></section>
{ficha}
<section><div class="w prose">
<h2>Preguntas frecuentes sobre la plataforma flotante</h2>{faq_html(faq)}
<p style="margin-top:32px"><a class="btn b1" href="{pg.u('contacto/')}">Cuéntanos tu proyecto →</a></p>
<p style="margin-top:20px">¿Buscas instalar la pista en tierra sin obra civil? Mira nuestra <a href="{pg.u('plataforma-portatil-pista-padel/')}" style="text-decoration:underline">plataforma portátil</a>.</p>
</div></section>
</main>
{footer(pg)}
{BASE_JS}
{FICHA_JS}
</body></html>'''
    prod = {'@context': 'https://schema.org', '@type': 'Product', 'name': 'Plataforma flotante para pistas de pádel', 'description': desc, 'brand': {'@id': SITE + '/#org'},
            'category': 'Plataformas para pistas de pádel', 'url': pg.canonical, 'image': SITE + '/assets/img/proyecto-arosa-lago-flotante-og.jpg',
            'additionalProperty': [{'@type': 'PropertyValue', 'name': n, 'value': d} for n, d in spec]}
    schema = [prod, faq_ld(faq), crumbs_ld(pg, [('Inicio', ''), ('Plataformas', 'plataformas-pista-padel/'), ('Plataforma flotante', pg.path)])]
    return pg, head(pg, title, desc, schema, og_img='proyecto-arosa-lago-flotante') + body


def _ic(d):
    return f'<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'

ACC_IC = {
    'entrada': _ic('<rect x="10" y="8" width="44" height="48" rx="2"/><path d="M10 20h44"/><rect x="18" y="11" width="28" height="6" rx="1" fill="currentColor" stroke="none" opacity=".35"/><path d="M32 20v36"/>'),
    'bancos': _ic('<path d="M8 30h48M8 38h48"/><path d="M12 38v14M52 38v14M12 30V20h40v10"/><path d="M8 46h48"/>'),
    'papeleras': _ic('<path d="M16 18h32l-3 38H19z"/><path d="M12 18h40M26 18v-6h12v6"/><path d="M26 28v20M38 28v20"/>'),
    'marcadores': _ic('<rect x="8" y="14" width="48" height="32" rx="3"/><path d="M32 14v32"/><path d="M17 24h6v12h-6zM41 24h6v12h-6z"/><path d="M24 46l-4 8M40 46l4 8"/>'),
}

ACCESORIOS = [
    ('entrada', 'Logo en la entrada', 'Rótulo personalizado en la puerta de acceso a la pista, con la imagen de tu club o de tu patrocinador. Integrado en la estructura y en el color de la pista.', 'entrada'),
    ('bancos', 'Bancos para pistas de pádel', 'Bancos para el descanso de los jugadores entre juegos, a juego con la pista. Preparados para interior y exterior.', 'bancos'),
    ('papeleras', 'Papeleras', 'Papeleras para pista y zonas comunes del club, coordinadas con el color de la pista para mantener una imagen limpia y cuidada.', 'papeleras'),
    ('marcadores', 'Marcadores de juego', 'Marcadores para seguir el resultado del partido desde la pista. Ideales para clubes, torneos y ligas.', 'marcadores'),
]


def page_accesorios():
    pg = Page('accesorios-pistas-padel/')
    title = 'Accesorios personalizados para pistas de pádel | GIMPADEL'
    desc = 'Accesorios para pistas de pádel con el logo de tu club: protecciones, bancos, iluminación LED perimetral, rótulos de entrada, papeleras y marcadores.'
    cards = ''.join(f'<article class="acc" id="{k}">{ACC_IC[k]}<h3>{esc(t)}</h3><p>{esc(d)}</p><a class="go" href="{pg.u("?extra=" + q + "#configurador")}">Añadir al presupuesto →</a></article>' for k, t, d, q in ACCESORIOS)
    faq = [('¿Puedo poner el logo de mi club en la pista?', 'Sí. La protección de la red y el rótulo de la entrada se personalizan con el logo de tu club, de tu patrocinador o de tu marca. Puedes verlo en el configurador 3D antes de pedir presupuesto.'),
           ('¿Qué es la iluminación LED perimetral?', 'Son líneas LED suspendidas sobre el perímetro de cada pista que la dibujan con un rectángulo de luz. Dan al club una imagen premium, especialmente en instalaciones indoor, y lucen en fotos, vídeos y redes. Puedes añadirla en el configurador 3D.'),
           ('¿Los accesorios van a juego con la pista?', 'Sí. Coordinamos los accesorios con el color RAL de la estructura para que pista, bancos, papeleras y rótulos formen un conjunto.'),
           ('¿Puedo pedir solo accesorios para una pista que ya tengo?', 'Sí. Cuéntanos qué pista tienes y qué necesitas y te preparamos una propuesta.'),
           ('¿Cómo pido presupuesto de accesorios?', 'Márcalos en el paso «Personalización y accesorios» del configurador 3D o escríbenos por WhatsApp. Te respondemos en menos de 24 h.')]
    body = f"""{header(pg, 'accesorios', solid=True)}
<main id="main">
<section class="ph-hero"><div class="w shero"><div><nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span>Accesorios para pistas de pádel</nav>
<span class="eb">Accesorios personalizados</span><h1>Accesorios para pistas de pádel: <em>tu marca en cada detalle</em></h1>
<p class="lead">Protecciones con tu logo, rótulos de entrada, bancos, papeleras y marcadores. Todo a juego con tu pista y en un único presupuesto.</p>
<div class="ctas" style="margin-top:28px"><a class="btn b2" href="{pg.u('?extra=red#configurador')}">Pedir presupuesto</a><a class="btn b3" href="#catalogo">Ver accesorios</a></div></div>
<div class="shi">{picture(pg, 'detalle-red-gimpadel', 'Protección de la red de una pista de pádel personalizada con logo', '(max-width:960px) 100vw, 560px', eager=True)}</div></div></section>
<section id="protecciones"><div class="w g2" style="align-items:center">
<div><span class="eb">Protecciones personalizadas</span><h2>Protecciones con el logo <em>de tu club</em></h2>
<p class="lead">La protección de la red es el elemento más visible de la pista en fotos, vídeos y retransmisiones. Personalízala con tu logo o el de tu patrocinador.</p>
<p style="margin-top:16px"><a class="btn b1" href="{pg.u('?extra=red#configurador')}">Pruébalo en el configurador 3D →</a></p></div>
<div class="cb"><span class="fam">Qué puedes personalizar</span><ul><li>Logo del club o del patrocinador en la protección de la red</li><li>Colores de la protección a juego con tu imagen</li><li>Rótulo con tu logo en la puerta de acceso</li><li>Estructura en cualquier color RAL</li></ul></div>
</div></section>
<section class="soft" id="bancos"><div class="w g2" style="align-items:center">
<div class="ph rv bnc">{picture(pg, 'banco-gimpadel', 'Banco de acero GIMPADEL para pista de pádel con el logo cortado en los laterales', '(max-width:960px) 100vw, 600px')}</div>
<div><span class="eb">Bancos personalizados</span><h2>Bancos de acero <em>con tu logo</em></h2>
<p class="lead">Bancos de chapa de acero lacada para el descanso entre juegos, con el logo cortado en los laterales y en el travesaño. Se fabrican en el mismo color RAL que la estructura de la pista.</p>
<ul class="chk" style="margin-top:20px;list-style:none;display:grid;gap:8px"><li>✓ Logo de tu club cortado en el acero</li><li>✓ A juego con el color de la pista</li><li>✓ Para interior y exterior</li></ul>
<p style="margin-top:24px"><a class="btn b1" href="{pg.u('?extra=bancos#configurador')}">Añadir bancos en el configurador 3D →</a></p></div>
</div>
</div><div class="w bacab"><h3>Dos acabados para el logo de tu club</h3><div class="bacg">
<figure>{picture(pg, 'banco-acabado-grabado', 'Banco de pista con el logo del club grabado en relieve, tono sobre tono en RAL 9005', '(max-width:960px) 100vw, 560px')}<figcaption><b>A · Grabado sin color</b>Logo en relieve sobre el lacado, tono sobre tono. Elegante y discreto.</figcaption></figure>
<figure>{picture(pg, 'banco-acabado-blanco', 'Banco de pista con el logo del club en blanco en laterales y travesaño', '(max-width:960px) 100vw, 560px')}<figcaption><b>B · Logo en blanco</b>Logo en blanco en los laterales y el travesaño. Máxima visibilidad para el club o el patrocinador.</figcaption></figure>
</div><p class="bacn">Ejemplos reales de bancos personalizados para clubes. Te preparamos la propuesta con tu logo antes de fabricar.</p></div>
</section>
<section class="dark" id="iluminacion-perimetral"><div class="w g2" style="align-items:center">
<div><span class="eb">Iluminación LED perimetral</span><h2>Cada pista, <em>dibujada con luz</em></h2>
<p class="lead">Líneas LED suspendidas que siguen el contorno de cada pista y la marcan con un rectángulo de luz desde el techo. Tu club gana una imagen premium que destaca nada más entrar y en cada foto, vídeo y publicación.</p>
<ul class="chk" style="margin-top:20px;list-style:none;display:grid;gap:8px;color:#d5d9df"><li>✓ El contorno de cada pista, marcado con luz</li><li>✓ Imagen de club premium, ideal para instalaciones indoor</li><li>✓ Destaca en fotos, vídeos y redes sociales</li></ul>
<p style="margin-top:24px"><a class="btn b2" href="{pg.u('?extra=perimetral#configurador')}">Añadir al presupuesto →</a></p></div>
<div class="rv">{svg_led()}</div>
</div>
</section>
<section class="soft" id="catalogo"><div class="w">
<span class="eb">Equipamiento</span><h2>Equipa tu pista <em>y tu club</em></h2>
<div class="acg">{cards}</div></div></section>
<section><div class="w prose">
<h2>Preguntas frecuentes sobre los accesorios</h2>{faq_html(faq)}
<p style="margin-top:32px"><a class="btn b1" href="{pg.u('?extra=red,bancos,papeleras#configurador')}">Configura tu pista con accesorios →</a></p>
</div></section>
</main>
{footer(pg)}
{BASE_JS}
</body></html>"""
    items = [{'@type': 'ListItem', 'position': 1, 'item': {'@type': 'Product', 'name': 'Protección de red personalizada con logo', 'brand': {'@id': SITE + '/#org'}, 'image': SITE + '/assets/img/detalle-red-gimpadel-og.jpg'}}]
    items += [{'@type': 'ListItem', 'position': i + 2, 'item': {'@type': 'Product', 'name': t, 'description': d, 'brand': {'@id': SITE + '/#org'}}} for i, (k, t, d, q) in enumerate(ACCESORIOS)]
    il = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Accesorios para pistas de pádel', 'url': pg.canonical, 'itemListElement': items}
    schema = [il, faq_ld(faq), crumbs_ld(pg, [('Inicio', ''), ('Accesorios para pistas de pádel', pg.path)])]
    return pg, head(pg, title, desc, schema, og_img='detalle-red-gimpadel') + body


def ilum_section(pg):
    ic = {
        '200': '<path d="M14 37V9h8"/><rect class="ac" x="21" y="6" width="8" height="6" rx="1"/><path class="ry" d="M25 15v6M21.5 14l-2.5 5M28.5 14l2.5 5"/>',
        '240': '<path d="M20 37V9"/><path d="M9 9h22"/><rect class="ac" x="9" y="7" width="22" height="3" rx="1.5"/><path class="ry" d="M12 14v5M20 14v6M28 14v5"/>',
        '320': '<path d="M20 37V9"/><path d="M8 9h24"/><rect class="ac" x="8" y="7" width="24" height="3" rx="1.5"/><path class="ry" d="M10 14v6M15 14v7M20 14v8M25 14v7M30 14v6"/>',
        'perimetral': '<rect class="ac" x="6" y="9" width="28" height="14" rx="1.5"/><path class="ry" d="M10 27v4M16 27v5M24 27v5M30 27v4"/><path d="M6 36h28"/>'}
    blog = 'blog-pistas-de-padel/iluminacion-pistas-de-padel/'
    luces = [('200', 'LED 200 W', '579 lx · Clase II', blog, ''), ('240', 'LED 240 W', '697 lx · Clase II', blog, ''),
             ('320', 'LED 320 W', '788 lx · Clase I', blog, ''), ('perimetral', 'LED perimetral', '1.000 lx · Clase I', 'accesorios-pistas-padel/#iluminacion-perimetral', 'Nuevo')]
    lt = ''.join(f'<a class="ilk{" ilp" if k == "perimetral" else ""}" href="{pg.u(u)}">{f"<em>{n}</em>" if n else ""}<svg viewBox="0 0 40 40" aria-hidden="true">{ic[k]}</svg><b>{t}</b><small>{d}</small></a>' for k, t, d, u, n in luces)
    return f'''<section id="iluminacion" class="ils" aria-labelledby="il-t"><div class="w"><div class="ilw"><div class="ilh"><span class="eb">Iluminación LED</span><h2 id="il-t">Tipos de <em>iluminación</em></h2><p>8 focos LED por pista o línea LED perimetral. Niveles de iluminación y clase según UNE-EN 12193.</p></div><div class="ilg">{lt}</div></div></div></section>
'''


def home_soluciones(pg):
    def card(href, h, p, img, alt):
        return (f'<a class="shs" href="{pg.u(href)}">{picture(pg, img, alt, "(max-width:960px) 100vw, 420px")}'
                f'<div class="sst"><h3>{h}</h3><p>{p}</p><span class="sxg">Ver <i aria-hidden="true">→</i></span></div></a>')
    return f'''<section id="cubiertas" class="sxw" aria-labelledby="sol-t"><div class="w">
<div class="ssh"><span class="eb">Más allá de la pista</span><h2 id="sol-t">Completa tu <em>proyecto</em></h2></div>
<div class="ssg">
{card('cubiertas-pistas-padel/', 'Cubiertas', 'Juega los 12 meses', 'cubierta-gimpadel-club-card', 'Cubierta GIMPADEL de membrana blanca y cerramiento transparente sobre las pistas de un club')}
{card('plataformas-pista-padel/', 'Bases portátiles', 'Tu pista, sin obra', 'plataforma-terraza-card', 'Pista de pádel GIMPADEL sobre plataforma portátil en una terraza urbana')}
{card('accesorios-pistas-padel/', 'Accesorios', 'Tu marca en cada detalle', 'detalle-red-gimpadel', 'Protección de red personalizada con logo en una pista de pádel')}
</div>
</div></section>
'''

# ------------------------------------------------------------------ CONTACTO
CON_CSS = """
.cog{display:grid;grid-template-columns:.95fr 1.05fr;gap:48px;align-items:start}
.coc{display:grid;gap:14px}.coc a,.coc div.ci{display:flex;gap:16px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:18px;padding:20px 22px;transition:box-shadow .25s,transform .25s,border-color .25s}
.coc a:hover{box-shadow:0 16px 36px rgba(10,10,11,.08);transform:translateY(-2px);border-color:var(--steel)}
.coc .ic{flex:none;width:48px;height:48px;border-radius:14px;display:grid;place-items:center;background:var(--grad);color:#fff}.coc .ic svg{width:24px;height:24px;fill:currentColor}
.coc b{display:block;font-size:1.02rem}.coc span{color:var(--mut);font-size:.9rem}.coc i{font-style:normal;margin-left:auto;color:var(--steel);font-weight:700}
.cfm{background:#fff;border:1px solid var(--line);border-radius:22px;padding:32px;box-shadow:0 24px 60px rgba(10,10,11,.06)}
.cfm form{display:grid;grid-template-columns:1fr 1fr;gap:12px}.cfm .full{grid-column:1/-1}
.cfm label.l{display:block;font-size:.8rem;font-weight:700;margin-bottom:5px;color:var(--ink)}
.cfm input,.cfm select,.cfm textarea{width:100%%;padding:.8rem 1rem;border:1px solid #d6dae0;border-radius:10px;background:#fff;font:inherit}
.cfm input:focus,.cfm select:focus,.cfm textarea:focus{outline:2px solid var(--cyan);outline-offset:1px;border-color:transparent}
.cfm textarea{min-height:130px;resize:vertical}.cfm .btn{width:100%%}.cfm .ck input{width:auto}
.cot{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:6px}.cot label{cursor:pointer}.cot input{position:absolute;opacity:0;width:1px;height:1px}
.cot span{display:inline-block;padding:.5rem .95rem;border:1px solid var(--line);border-radius:999px;font-size:.85rem;font-weight:600;transition:all .2s}
.cot input:checked+span{background:var(--k);border-color:var(--k);color:#fff}.cot input:focus-visible+span{outline:2px solid var(--cyan)}
.cop{margin-top:22px;padding:22px;border-radius:18px;background:var(--k);color:#fff;display:flex;gap:16px;align-items:center;justify-content:space-between;flex-wrap:wrap}
.cop p{color:#b6bcc6;font-size:.9rem;margin:0}.cop b{font-size:1.05rem}
@media(max-width:960px){.cog{grid-template-columns:1fr}}@media(max-width:600px){.cfm{padding:22px}.cfm form{grid-template-columns:1fr}}
"""
CSS += CON_CSS

CON_PAISES = [('ES', 'España'), ('IT', 'Italia'), ('PT', 'Portugal'), ('FR', 'Francia'), ('BE', 'Bélgica'), ('CH', 'Suiza'), ('DE', 'Alemania'), ('NL', 'Países Bajos'),
              ('GB', 'Reino Unido'), ('CZ', 'Rep. Checa'), ('SE', 'Suecia'), ('US', 'Estados Unidos'), ('MX', 'México'), ('AE', 'Emiratos Árabes'), ('', 'Otro')]
CON_TIPOS = ['Presupuesto de pistas', 'Cubiertas o plataforma', 'Quiero ser distribuidor', 'Postventa y mantenimiento', 'Otra consulta']
CON_IC = {
    'mail': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm1 2.3V17h16V7.3l-8 5.4-8-5.4zM5.6 7l6.4 4.3L18.4 7H5.6z"/></svg>',
    'pin': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 1 7 7c0 5.2-7 13-7 13S5 14.2 5 9a7 7 0 0 1 7-7zm0 4.5A2.5 2.5 0 1 0 12 11.5 2.5 2.5 0 0 0 12 6.5z"/></svg>',
    'clock': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 1 1 0 20 10 10 0 0 1 0-20zm0 2a8 8 0 1 0 0 16 8 8 0 0 0 0-16zm1 3v4.6l3.4 2-1 1.7L11 12.7V7h2z"/></svg>',
}
CON_JS = r"""<script>
(function(){var f=document.getElementById('cf');if(!f)return;var m=document.getElementById('cmsg'),b=document.getElementById('csend'),lb=b.textContent;
var q=new URLSearchParams(location.search).get('tipo');if(q){var r=f.querySelector('input[name=tipo][value="'+q+'"]');if(r)r.checked=true}
f.addEventListener('submit',function(e){e.preventDefault();if(!f.checkValidity()){f.reportValidity();return}
m.className='msg';b.disabled=true;b.textContent='Enviando…';
var d=Object.fromEntries(new FormData(f));d.canal='contacto';d.configuracion={'Tipo de consulta':d.tipo,'Modelo':'Consulta web'};d.origen=location.href;d.idioma=document.documentElement.lang||'es';d.utm=Object.fromEntries(new URLSearchParams(location.search));
var demo=location.protocol==='file:';
(demo?Promise.reject({demo:1}):fetch('/api/odoo-lead.php',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(function(r){return r.json().then(function(j){if(!r.ok||!j.ok)throw j})}))
.then(function(){m.className='msg ok';m.textContent='¡Gracias! Te respondemos en menos de 24 h laborables.';b.textContent='Mensaje enviado';window.gtag&&gtag('event','generate_lead',{form:'contacto'})})
.catch(function(err){b.disabled=false;b.textContent=lb;m.className=err&&err.demo?'msg ok':'msg err';
m.textContent=err&&err.demo?'Modo demo: en el servidor este mensaje se crea como lead en Odoo CRM con la etiqueta «Formulario de contacto».':'No hemos podido enviar el mensaje. Escríbenos a EMAILX o por WhatsApp.'})})})();
</script>"""

def page_contacto():
    pg = Page('contacto/')
    title = 'Contacto | GIMPADEL, fabricante de pistas de pádel'
    desc = 'Contacta con GIMPADEL, fabricante de pistas de pádel: WhatsApp +34 747 74 94 60 o sales@gimpadel.com. Presupuestos, distribución, cubiertas y posventa.'
    E = EMPRESA
    wa = 'https://wa.me/' + E['tel_link'] + '?text=' + 'Hola%20GIMPADEL%2C%20quiero%20informaci%C3%B3n%20sobre%20vuestras%20pistas%20de%20p%C3%A1del'
    maps = 'https://www.google.com/maps/search/?api=1&amp;query=' + 'GIMPADEL%20C%2F%20Hospicio%204%2C%2024003%20Le%C3%B3n'
    tipos = ''.join(f'<label><input type="radio" name="tipo" value="{esc(t)}"{" checked" if i == 0 else ""}><span>{esc(t)}</span></label>' for i, t in enumerate(CON_TIPOS))
    po = ''.join(f'<option value="{c}"{" selected" if c == "ES" else ""}>{n}</option>' for c, n in CON_PAISES)
    body = f"""{header(pg, 'contacto', solid=True)}
<main id="main">
<section class="ph-hero" style="padding-bottom:56px"><div class="w"><nav class="crumb" aria-label="Migas de pan"><a href="{pg.u('')}">Inicio</a><span>/</span>Contacto</nav>
<span class="eb">Contacto</span><h1>Hablemos de <em>tu pista de pádel</em></h1>
<p class="lead" style="max-width:640px">Presupuestos, distribución, cubiertas o postventa: te atiende directamente el equipo técnico de fábrica. Respondemos en menos de 24 h laborables.</p></div></section>
<section class="soft"><div class="w cog">
<div>
<div class="coc">
<a href="{wa}" rel="noopener"><span class="ic">{ICONS['wa']}</span><span><b>WhatsApp y teléfono</b><span>{E['tel']} · la vía más rápida</span></span><i>→</i></a>
<a href="mailto:{E['email']}"><span class="ic">{CON_IC['mail']}</span><span><b>Email</b><span>{E['email']}</span></span><i>→</i></a>
<a href="{maps}" rel="noopener"><span class="ic">{CON_IC['pin']}</span><span><b>Oficinas en León</b><span>{E['direccion']}, {E['cp']} {E['ciudad']} (España) · Cómo llegar</span></span><i>→</i></a>
<div class="ci"><span class="ic">{CON_IC['clock']}</span><span><b>Horario</b><span>Lunes a viernes · respuesta en menos de 24 h laborables</span></span></div>
</div>
<div class="cop"><div><b>¿Buscas presupuesto de pistas?</b><p>Diseña tu pista en el configurador 3D y recibe el precio con tu configuración.</p></div><a class="btn b2 sm" href="{pg.u('#configurador')}">Ir al configurador 3D →</a></div>
</div>
<div class="cfm"><h2 style="font-size:1.6rem;margin-bottom:6px">Escríbenos</h2><p class="sm2" style="margin-bottom:18px">Los campos con * son obligatorios.</p>
<form id="cf" novalidate>
<fieldset class="full" style="border:0;padding:0;margin:0"><legend class="l" style="font-size:.8rem;font-weight:700;margin-bottom:8px">¿Sobre qué nos escribes?</legend><div class="cot">{tipos}</div></fieldset>
<div><label class="l" for="c-n">Nombre *</label><input id="c-n" name="nombre" required autocomplete="name"></div>
<div><label class="l" for="c-e">Club o empresa</label><input id="c-e" name="empresa" autocomplete="organization"></div>
<div><label class="l" for="c-m">Email *</label><input id="c-m" name="email" type="email" required autocomplete="email"></div>
<div><label class="l" for="c-t">Teléfono / WhatsApp</label><input id="c-t" name="telefono" type="tel" autocomplete="tel"></div>
<div class="full"><label class="l" for="c-p">País</label><select id="c-p" name="pais">{po}</select></div>
<div class="full"><label class="l" for="c-x">Mensaje *</label><textarea id="c-x" name="mensaje" required placeholder="Cuéntanos qué necesitas: número de pistas, ubicación, plazos…"></textarea></div>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<label class="ck full"><input type="checkbox" name="rgpd" required><span>Acepto la <a href="{pg.u('politica-de-privacidad/')}">política de privacidad</a> y que GIMPADEL me contacte sobre esta consulta.</span></label>
<button class="btn b1 full" type="submit" id="csend">Enviar mensaje</button>
<div class="msg full" id="cmsg" role="status" aria-live="polite"></div>
<div class="full">{rgpd_capa(pg)}</div>
</form></div>
</div></section>
</main>
{footer(pg)}
{BASE_JS}
{CON_JS.replace('EMAILX', E['email'])}
</body></html>"""
    cp = {'@context': 'https://schema.org', '@type': 'ContactPage', 'name': 'Contacto GIMPADEL', 'url': pg.canonical, 'about': {'@id': SITE + '/#org'},
          'mainEntity': {'@id': SITE + '/#org'}}
    org = {'@context': 'https://schema.org', '@type': 'Organization', '@id': SITE + '/#org', 'name': 'GIMPADEL', 'email': E['email'], 'telephone': E['tel'],
           'contactPoint': [{'@type': 'ContactPoint', 'contactType': 'sales', 'telephone': E['tel'], 'email': E['email'], 'availableLanguage': ['es', 'en', 'it', 'fr', 'pt']}]}
    schema = [cp, org, crumbs_ld(pg, [('Inicio', ''), ('Contacto', pg.path)])]
    return pg, head(pg, title, desc, schema) + body
