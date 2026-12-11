# Normaliza los logos de partners: un solo color corporativo, sin fondo y recortados al contenido.
#   python3 src/partners.py <archivo.svg|png|jpg|webp> "<Nombre del partner>"
# SVG: recolorea todos los rellenos y trazos. Imagen: separa el logo del fondo (color de las esquinas) y lo
# convierte en una silueta del color corporativo con transparencia (WebP + PNG a 2x de 40 px de alto).
import sys, os, re
COLOR = '#444242'  # gris corporativo GIMPADEL (en el pie se invierte a blanco por CSS)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'web', 'assets', 'partners')
src, name = sys.argv[1], sys.argv[2]
slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
os.makedirs(OUT, exist_ok=True)
if src.lower().endswith('.svg'):
    s = open(src, encoding='utf-8').read()
    if re.search(r'<script|<image|<foreignObject|\bon\w+=', s, re.I): sys.exit('SVG con contenido activo o imágenes incrustadas: no se procesa')
    s = re.sub(r'(fill|stroke)="(?!none)[^"]*"', lambda m: f'{m.group(1)}="{COLOR}"', s)
    s = re.sub(r'(fill|stroke):\s*(?!none)[^;"]+', lambda m: f'{m.group(1)}:{COLOR}', s)
    s = re.sub(r'<rect[^>]*(width="100%"|fill="#fff(fff)?")[^>]*/>', '', s)  # fondos explícitos
    open(os.path.join(OUT, slug + '.svg'), 'w', encoding='utf-8').write(s)
    print('svg', slug)
else:
    import numpy as np
    from PIL import Image
    im = np.asarray(Image.open(src).convert('RGB')).astype(float)
    c = np.concatenate([im[:4, :4].reshape(-1, 3), im[:4, -4:].reshape(-1, 3), im[-4:, :4].reshape(-1, 3), im[-4:, -4:].reshape(-1, 3)])
    bg = np.median(c, 0)
    d = np.sqrt(((im - bg) ** 2).sum(2))
    a = np.clip((d - 18) / 90, 0, 1)
    ys, xs = np.where(a > 0.05)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    r, g, b = (int(COLOR[i:i + 2], 16) for i in (1, 3, 5))
    out = np.zeros(a.shape + (4,), np.uint8); out[..., 0], out[..., 1], out[..., 2] = r, g, b; out[..., 3] = (a * 255).round()
    img = Image.fromarray(out, 'RGBA'); h = 80
    img = img.resize((max(1, round(img.width * h / img.height)), h), Image.LANCZOS)
    img.save(os.path.join(OUT, slug + '.webp'), quality=90, alpha_quality=95); img.save(os.path.join(OUT, slug + '.png'), optimize=True)
    print('raster', slug, img.size)
