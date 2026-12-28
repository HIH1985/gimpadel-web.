"""Traducción de las páginas generadas en español a otros idiomas.

La web se genera en español y este módulo sustituye cada texto visible (bloques de texto con
sus etiquetas en línea, atributos alt/aria-label/title/placeholder, metadatos, JSON-LD y
mensajes del configurador) por su traducción en src/i18n/<idioma>.tsv.

Formato de los .tsv: «id<TAB>traducción», una línea por segmento. El id es un hash del texto
español normalizado; src/i18n/es.tsv contiene todos los segmentos en español como referencia.
En los segmentos, las etiquetas con atributos se escriben como <a1>, <span2>… y se restauran al
traducir; las etiquetas sin atributos (<b>, <em>, <br>…) se escriben tal cual.
  python3 src/i18n.py extract   -> regenera es.tsv desde web/ y lista lo que falta por idioma
"""
import hashlib, html, json, os, re, sys

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'i18n')
INLINE = {'a', 'b', 'strong', 'em', 'i', 'small', 'br', 'sup', 'sub', 'abbr', 'u', 'mark', 'code', 'wbr'}
ATTRS = ('alt', 'aria-label', 'title', 'placeholder')
TOKEN = re.compile(r'<!--.*?-->|<(script|style)\b[^>]*>.*?</\1\s*>|<[^>]+>|[^<]+', re.S)
LETTER = re.compile(r'[A-Za-zÀ-ÿĀ-žА-я]')
UNITS = re.compile(r'^[\s\d.,:;+\-–−×x%/()°·~≈≥≤<>=mMWkKgcsnhlLuxRALVIP]*$')
# textos que no se traducen nunca (marcas, nombres de modelos, normas)
KEEP = re.compile(r'^(GIMPADEL|Berilio( (Pro|Panoramic|Full Panoramic))?|Mondo|Realturf|ACT Sports?|Smartpadel|Playtomic|Ludipadel|WhatsApp|Email|'
                  r'(UNE-)?EN [\d\-: ]+|ISO \d+|RAL \d+|LED|WPT|Odoo|Line Club|Line Competition|Arena Competition|Arena Premier|VIROC|'
                  r'Padel Arena Perugia|Padel Club Village Napoli|ABD Padel|Anxa Sport Sintra|Roca Llisa|Treseizero Indoor Padel Club|Fabs Padel Center|Quadrifoglio Padel Center|'
                  r'Passione Paddle|Padelprix León|Bamvolea León|Bamvolea|Misano World Circuit|OLAMA|Colors Play District|Club Sport House Baroni|Padelta Thun|Excelsior T\.C\.|Italian Padel Awards|'
                  r'Worldwide|sales|Portugal|Cookies|Eurocódigos?|ADOK Certificación|Award to THE BEST PADEL CLUB IN ITALY|(© \d{4} )?(GIMPADEL · )?Top padel courts for top padel clubs|'
                  r'\d{1,2} de [a-z]+ de \d{4}|\d{1,2}\.? [^\W\d]+ \d{4}( г\.)?|UNE[- ][\w\-/ ]+|'
                  r'LED \d+ W [A-Za-z ]+|Instagram|LinkedIn|YouTube|Facebook|[A-Z]{2}|[A-Z]{2} (English|Español|Deutsch|Français|Italiano|Português|Nederlands|Русский))$')


def norm(s): return re.sub(r'\s+', ' ', s).strip()
def sid(s): return hashlib.sha1(norm(s).encode()).hexdigest()[:10]


def translatable(s):
    t = norm(html.unescape(re.sub(r'<[^>]+>', ' ', s)))
    return bool(t) and bool(LETTER.search(t)) and not UNITS.match(t) and not KEEP.match(t)


def tagname(t):
    m = re.match(r'</?\s*([a-zA-Z0-9]+)', t)
    return m.group(1).lower() if m else ''


def _peel(toks):
    """Quita etiquetas de los extremos que no forman parte del texto (envoltorios y huérfanas)."""
    while toks:
        f, l = toks[0], toks[-1]
        if f[3] == 'tag' and (f[2].startswith('</') or tagname(f[2]) in ('br', 'wbr')): toks = toks[1:]; continue
        if l[3] == 'tag' and not l[2].startswith('</'): toks = toks[:-1]; continue
        if f[3] == 'tag' and l[3] == 'tag' and l[2].startswith('</') and tagname(f[2]) == tagname(l[2]):
            d = 0; ok = True
            for k, t in enumerate(toks):
                if t[3] != 'tag' or tagname(t[2]) != tagname(f[2]): continue
                d += -1 if t[2].startswith('</') else 1
                if d == 0 and k != len(toks) - 1: ok = False; break
            if ok: toks = toks[1:-1]; continue
        if f[3] == 'tag' and not f[2].startswith('</'):  # apertura sin cierre dentro
            n = tagname(f[2]); d = 0
            for t in toks:
                if t[3] == 'tag' and tagname(t[2]) == n: d += -1 if t[2].startswith('</') else 1
            if d > 0: toks = toks[1:]; continue
        if l[3] == 'tag' and l[2].startswith('</'):  # cierre sin apertura dentro
            n = tagname(l[2]); d = 0
            for t in toks:
                if t[3] == 'tag' and tagname(t[2]) == n: d += -1 if t[2].startswith('</') else 1
            if d < 0: toks = toks[:-1]; continue
        if f[3] == 'text' and not f[2].strip(): toks = toks[1:]; continue
        if l[3] == 'text' and not l[2].strip(): toks = toks[:-1]; continue
        break
    return toks


def runs(doc):
    """Devuelve [(ini, fin, núcleo)] de cada bloque de texto en línea del documento."""
    out, cur = [], []
    def flush():
        toks = _peel(list(cur))
        if any(t[3] == 'text' and t[2].strip() for t in toks):
            a = toks[0][0] + (len(toks[0][2]) - len(toks[0][2].lstrip()) if toks[0][3] == 'text' else 0)
            b = toks[-1][1] - (len(toks[-1][2]) - len(toks[-1][2].rstrip()) if toks[-1][3] == 'text' else 0)
            out.append((a, b, doc[a:b]))
        cur.clear()
    for m in TOKEN.finditer(doc):
        t = m.group(0)
        if t.startswith('<'):
            if not t.startswith('<!') and not m.group(1) and tagname(t) in INLINE:
                # dos enlaces/botones seguidos son bloques distintos
                if not t.startswith('</') and tagname(t) == 'a' and cur and cur[-1][3] == 'tag' and cur[-1][2] == '</a>': flush()
                cur.append((m.start(), m.end(), t, 'tag'))
                if t == '</a>' and 'class="btn' in ''.join(x[2] for x in cur[:1]): flush()
                continue
            flush()
        else:
            cur.append((m.start(), m.end(), t, 'text'))
    flush()
    return out


def mask(core):
    """Sustituye las etiquetas con atributos por <tagN>. Devuelve (texto, lista de etiquetas)."""
    tags = []
    def f(m):
        t = m.group(0)
        if t.startswith('</') or not re.search(r'\s\w', t[1:]): return t
        tags.append(t); return f'<{tagname(t)}{len(tags)}>'
    return re.sub(r'<[^>]+>', f, core), tags


def unmask(s, tags):
    return re.sub(r'<([a-z]+)(\d+)>', lambda m: tags[int(m.group(2)) - 1] if int(m.group(2)) <= len(tags) else '', s)


SKIP_LD = {'@type', 'unitCode', '@id', '@context', 'url', 'image', 'logo', 'email', 'telephone', 'addressCountry', 'postalCode', 'streetAddress', 'addressLocality',
           'sameAs', 'inLanguage', 'priceCurrency', 'item', 'mainEntityOfPage', 'dateModified', 'countryOfOrigin', 'contentUrl', 'thumbnailUrl', 'availableLanguage'}


def _nested(v):  # objeto anidado (p. ej. el producto dentro de «item»): sí se traduce
    return isinstance(v, dict) or (isinstance(v, list) and any(isinstance(x, dict) for x in v))


def ld_strings(obj, key=None):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k not in SKIP_LD or _nested(v): yield from ld_strings(v, k)
    elif isinstance(obj, list):
        for v in obj: yield from ld_strings(v, key)
    elif isinstance(obj, str) and key and not obj.startswith('http'):
        yield obj


def ld_map(obj, f, key=None):
    if isinstance(obj, dict): return {k: (v if k in SKIP_LD and not _nested(v) else ld_map(v, f, k)) for k, v in obj.items()}
    if isinstance(obj, list): return [ld_map(v, f, key) for v in obj]
    if isinstance(obj, str) and key and not obj.startswith('http'): return f(obj)
    return obj


META = re.compile(r'(<meta (?:name="description"|property="og:(?:title|description)") content=")([^"]*)(")')
ATTR = re.compile(r'(\s(?:' + '|'.join(ATTRS) + r')=")([^"]*)(")')
LDS = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
DATA_JSON = re.compile(r"(\sdata-(?:info|names)=')([^']*)(')")
DATA_ALT = re.compile(r'(\sdata-alt=")([^"]*)(")')


def segments(doc, extra=()):
    """Todos los textos traducibles de un documento (para extraer)."""
    segs = []
    body = LDS.sub('', doc)
    for a, b, core in runs(body):
        m, _ = mask(core)
        if translatable(m): segs.append(norm(m))
    for rx in (ATTR, META):
        for m in rx.finditer(doc):
            v = html.unescape(m.group(2))
            if translatable(v): segs.append(norm(v))
    for m in DATA_ALT.finditer(doc): segs += segments(html.unescape(m.group(2)))
    for m in DATA_JSON.finditer(doc):
        for v in json.loads(html.unescape(m.group(2))).values():
            if translatable(v): segs.append(norm(v))
    t = re.search(r'<title>(.*?)</title>', doc, re.S)
    if t and translatable(html.unescape(t.group(1))): segs.append(norm(html.unescape(t.group(1))))
    for m in LDS.finditer(doc):
        for s in ld_strings(json.loads(m.group(2))):
            if translatable(s): segs.append(norm(s))
    for s in extra:
        if translatable(s): segs.append(norm(s))
    return segs


def load(lang):
    d = {}
    import glob
    for p in sorted(glob.glob(os.path.join(DIR, lang + '.tsv')) + glob.glob(os.path.join(DIR, lang + '.*.tsv'))):
        for line in open(p, encoding='utf-8'):
            line = line.rstrip('\n')
            if '\t' in line and not line.startswith('#'):
                k, v = line.split('\t', 1); d[k] = v
    return d


class Translator:
    def __init__(self, lang):
        self.lang, self.d, self.missing = lang, load(lang), {}

    def tx(self, s):
        """Traduce un texto ya enmascarado/plano. Si falta, lo deja en español y lo anota."""
        n = norm(s)
        if not translatable(n): return self.num(s)
        k = sid(n)
        if k in self.d: return self.d[k]
        self.missing[k] = n
        return s

    def num(self, s):
        if self.lang == 'en' and not LETTER.search(re.sub(r'\b(mm|m|W|kg|h|cm|RAL|x)\b', '', s)):
            return re.sub(r'(\d)[.,](\d)', lambda m: m.group(1) + ('.' if m.group(0)[1] == ',' else ',') + m.group(2), s)
        if self.lang in ('fr', 'pt') and not LETTER.search(s):   # millares con espacio fino: 1 800
            return re.sub(r'(\d)\.(\d{3})\b', '\\1\u00a0\\2', s)
        return s

    def attr(self, v):  # valor de atributo escapado
        if "'+" in v or "+'" in v: return v   # atributo construido en JavaScript: no se toca
        return html.escape(self.tx(html.unescape(v)), quote=True)

    def page(self, doc, tr_keys=(), js_str=(), js_txt=()):
        # JSON-LD
        doc = LDS.sub(lambda m: m.group(1) + json.dumps(ld_map(json.loads(m.group(2)), self.tx), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + m.group(3), doc)
        doc = re.sub(r'<title>(.*?)</title>', lambda m: '<title>' + self.attr(m.group(1)) + '</title>', doc, count=1, flags=re.S)
        doc = META.sub(lambda m: m.group(1) + self.attr(m.group(2)) + m.group(3), doc)
        doc = DATA_JSON.sub(lambda m: m.group(1) + html.escape(json.dumps({k: self.tx(v) for k, v in json.loads(html.unescape(m.group(2))).items()}, ensure_ascii=False), quote=True) + m.group(3), doc)
        doc = DATA_ALT.sub(lambda m: m.group(1) + html.escape(self.body(html.unescape(m.group(2))), quote=True) + m.group(3), doc)
        doc = self.body(doc)
        # textos del configurador (JS)
        for s in js_str:
            doc = doc.replace("'" + s + "'", "'" + self.tx(s).replace("'", "\\'") + "'")
        if js_txt:
            fr = sorted(js_txt, key=len, reverse=True)
            def scr(m):
                t = m.group(0)
                for x in fr:
                    if x in t:
                        y = self.tx(x)
                        if y != x: t = t.replace(x, y.replace("'", "\\'"))
                return t
            doc = re.sub(r'<script>.*?</script>', scr, doc, flags=re.S)
        if '/*TR*/{}' in doc:
            doc = doc.replace('/*TR*/{}', json.dumps({k: self.tx(k) for k in tr_keys if translatable(k)}, ensure_ascii=False))
        return doc

    def body(self, doc):
        # bloques de texto (fuera de <head>, scripts y JSON-LD: runs() ya salta script/style)
        hs = doc.find('<body')
        start = hs if hs >= 0 else 0
        out, last = [], 0
        for a, b, core in runs(doc):
            if a < start: continue
            m, tags = mask(core)
            t = self.tx(m)
            if t is m: continue
            out.append(doc[last:a]); out.append(unmask(t, tags)); last = b
        out.append(doc[last:])
        doc = ''.join(out)
        return ATTR.sub(lambda m: m.group(1) + self.attr(m.group(2)) + m.group(3), doc)


if __name__ == '__main__' and sys.argv[1:2] == ['extract']:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    root = os.path.dirname(DIR).rsplit(os.sep, 1)[0]
    import glob
    seen = {}
    extra = json.load(open(os.path.join(DIR, '_extra.json'), encoding='utf-8')) if os.path.exists(os.path.join(DIR, '_extra.json')) else []
    files = [f for f in glob.glob(os.path.join(root, 'web', '**', 'index.html'), recursive=True)
             if not re.search(r'/web/(en|de|fr|it|pt|nl|ru)/', f)]
    for f in sorted(files):
        for s in segments(open(f, encoding='utf-8').read(), extra):
            seen.setdefault(sid(s), s)
    with open(os.path.join(DIR, 'es.tsv'), 'w', encoding='utf-8') as fh:
        fh.write('# id\ttexto en español (generado; no editar)\n')
        for k, v in seen.items(): fh.write(f'{k}\t{v}\n')
    print(len(seen), 'segmentos', sum(len(v.split()) for v in seen.values()), 'palabras')
    for l in ('en', 'it', 'fr', 'de', 'pt'):
        d = load(l); print(l, 'faltan', sum(1 for k in seen if k not in d))
