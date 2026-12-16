"""Avisa a los buscadores que usan IndexNow (Bing, Yandex, Seznam, Naver, Yep…) de todas las URL del sitemap.

Úsalo cuando la web esté publicada en www.gimpadel.com (no en pruebas) y tras cada cambio importante:
    python3 src/indexnow.py
La clave es pública por diseño: build.py publica /<clave>.txt para demostrar que el sitio es nuestro.
Google no usa IndexNow: para Google basta el sitemap en Search Console.
"""
import json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'src', 'build.py'), encoding='utf-8').read()
KEY = re.search(r"INDEXNOW_KEY = '([0-9a-f]+)'", src).group(1)
HOST = 'www.gimpadel.com'
urls = re.findall(r'<loc>([^<]+)</loc>', open(os.path.join(ROOT, 'web', 'sitemap.xml'), encoding='utf-8').read())
body = json.dumps({'host': HOST, 'key': KEY, 'keyLocation': f'https://{HOST}/{KEY}.txt', 'urlList': urls}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
try:
    with urllib.request.urlopen(req, timeout=30) as r: print(f'IndexNow: {len(urls)} URL enviadas · HTTP {r.status}')
except urllib.error.HTTPError as e:
    print(f'IndexNow respondió HTTP {e.code}: {e.read()[:200]!r}'); sys.exit(1)
