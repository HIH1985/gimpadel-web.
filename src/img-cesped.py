# Texturas de césped para el configurador 3D a partir de fotos de muestras (repetibles, 512 px ≈ 1 m)
import sys, numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
SRC = sys.argv[1]
CROPS = {'terracota': ('42.jpg', (220, 260, 1100, 1140)), 'rojo': ('43.jpg', (300, 500, 1180, 1380)), 'violeta': ('44.jpg', (220, 300, 1100, 1180)),
         'azul': ('45.jpg', (300, 380, 1180, 1260)), 'negro': ('46.jpg', (380, 380, 1160, 1160)),
         'verde': ('47.jpg', (330, 220, 1210, 1100)), 'gris': ('48.jpg', (330, 330, 1210, 1210))}
def tile(im):
    a = np.asarray(im).astype(np.float32)
    low = np.asarray(im.filter(ImageFilter.GaussianBlur(60))).astype(np.float32)
    a = a / np.maximum(low, 1) * low.reshape(-1, 3).mean(0)            # aplana la luz de la foto
    t = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS)
    top = Image.new('RGB', (512, 512)); m = ImageOps.mirror(t)
    top.paste(t, (0, 0)); top.paste(m, (256, 0)); top.paste(ImageOps.flip(t), (0, 256)); top.paste(ImageOps.flip(m), (256, 256))
    return top
GAIN = {'verde': 1.32, 'gris': 0.68}
SAT = {'verde': 1.5}
CH = {'verde': (0.72, 1.06, 0.9)}       # quita el tono oliva: menos rojo, algo más de verde                 # el verde de la foto sale apagado: más saturación   # corrige la exposición de cada foto para acercarla al color real
out = {}
for k, (f, box) in CROPS.items():
    t = tile(Image.open(f'{SRC}/{f}').convert('RGB').crop(box))
    if k in GAIN: t = Image.fromarray(np.clip(np.asarray(t).astype(np.float32) * GAIN[k], 0, 255).astype(np.uint8))
    if k in CH: t = Image.fromarray(np.clip(np.asarray(t).astype(np.float32) * np.array(CH[k]), 0, 255).astype(np.uint8))
    if k in SAT: t = ImageEnhance.Color(t).enhance(SAT[k])
    out[k] = t
for k, t in out.items():
    t.save(f'web/assets/img/cesped/{k}.jpg', quality=78, optimize=True, progressive=True)
    print(k, '#%02x%02x%02x' % tuple(int(c) for c in np.asarray(t).reshape(-1, 3).mean(0)))
