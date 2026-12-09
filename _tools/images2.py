import base64, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import lib
import importlib, pensim
WORKS = importlib.import_module(os.environ.get('CONTENT', 'content')).WORKS
from PIL import Image

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
FONT = paths.FONT
SV = paths.SVG

def kana(s):
    return re.sub(r'\{([^|{}]+)\|([^{}]+)\}', r'\2', s)

def b64(data, mime):
    return f'data:{mime};base64,' + base64.b64encode(data).decode()

def svg_dims(data):
    s = data.decode('utf-8', 'ignore')
    w = float(re.search(r'<svg[^>]*?\swidth="([\d.]+)', s).group(1)); h = float(re.search(r'<svg[^>]*?\sheight="([\d.]+)', s).group(1))
    return w, h

_cache = {}
def costume(sprite, idx):
    key = (sprite, idx)
    if key in _cache: return _cache[key]
    if isinstance(sprite, str) and sprite.startswith('svg:'):
        data = open(f'{SV}/{sprite[4:]}.svg', 'rb').read(); w, h = svg_dims(data)
        r = (b64(data, 'image/svg+xml'), w, h, w / 2, h / 2); _cache[key] = r; return r
    if isinstance(sprite, str) and sprite.startswith('co:'):
        c = lib.costume(sprite[3:]); data = lib.fetch(c['md5ext']); br = c.get('bitmapResolution', 1) or 1
        if c['dataFormat'] == 'svg':
            w, h = svg_dims(data); uri = b64(data, 'image/svg+xml')
        else:
            import io
            im = Image.open(io.BytesIO(data)); w, h = im.size; uri = b64(data, 'image/png')
        r = (uri, w / br, h / br, c['rotationCenterX'] / br, c['rotationCenterY'] / br); _cache[key] = r; return r
    if sprite == 'my':
        data = open(f'{SV}/mychara{idx + 1}.svg', 'rb').read(); w, h = svg_dims(data); r = (b64(data, 'image/svg+xml'), w, h, 45, 55)
    else:
        c = lib.sprite(sprite)['costumes'][idx]
        data = lib.fetch(c['md5ext']); br = c.get('bitmapResolution', 1) or 1
        if c['dataFormat'] == 'svg':
            w, h = svg_dims(data); uri = b64(data, 'image/svg+xml')
        else:
            import io
            im = Image.open(io.BytesIO(data)); w, h = im.size; uri = b64(data, 'image/png')
        r = (uri, w / br, h / br, c['rotationCenterX'] / br, c['rotationCenterY'] / br)
    _cache[key] = r
    return r

def backdrop(name):
    if name.startswith('file:'):
        return b64(open(f'{SV}/{name[5:].split("=")[1]}.svg', 'rb').read(), 'image/svg+xml')
    b = lib.backdrop(name); data = lib.fetch(b['md5ext'])
    return b64(data, 'image/svg+xml' if b['dataFormat'] == 'svg' else 'image/png')

def sx(x): return 240 + x
def sy(y): return 180 - y

def spr(sprite, idx, x, y, size, o):
    uri, w, h, cx, cy = costume(sprite, idx)
    s = size / 100
    tr = f'translate({sx(x)},{sy(y)})'
    if o.get('rot'): tr += f' rotate({o["rot"]})'
    if o.get('flip'): tr += ' scale(-1,1)'
    tr += f' scale({s}) translate({-cx},{-cy})'
    filt = f' style="filter:hue-rotate({o["hue"]}deg) saturate(1.6)"' if o.get('hue') else ''
    if o.get('bright'): filt = ' style="filter:brightness(1.45)"'
    return f'<g transform="{tr}" opacity="{o.get("op", 1)}"{filt}><image href="{uri}" width="{w}" height="{h}"/></g>'

def bubble(x, y, text, think):
    text = kana(text)
    w = len(text) * 20 + 28
    X, Y = sx(x), sy(y)
    X = min(X, 476 - w);
    if think:
        return (f'<rect x="{X}" y="{Y - 46}" width="{w}" height="40" rx="20" fill="#fff" stroke="#999" stroke-width="2"/>'
                f'<circle cx="{X - 6}" cy="{Y + 2}" r="6" fill="#fff" stroke="#999" stroke-width="2"/>'
                f'<circle cx="{X - 14}" cy="{Y + 14}" r="4" fill="#fff" stroke="#999" stroke-width="2"/>'
                f'<text x="{X + w / 2}" y="{Y - 19}" class="t" text-anchor="middle">{text}</text>')
    return (f'<path d="M{X} {Y - 46} h{w} a10 10 0 0 1 10 10 v20 a10 10 0 0 1 -10 10 h{-(w - 30)} l-14 14 l2 -14 h-18 '
            f'a10 10 0 0 1 -10 -10 v-20 a10 10 0 0 1 10 -10z" fill="#fff" stroke="#999" stroke-width="2"/>'
            f'<text x="{X + w / 2 + 5}" y="{Y - 19}" class="t" text-anchor="middle">{text}</text>')

def arrow(x1, y1, x2, y2, color, dash):
    d = 'stroke-dasharray="10 7"' if dash else ''
    return f'<line x1="{sx(x1)}" y1="{sy(y1)}" x2="{sx(x2)}" y2="{sy(y2)}" stroke="{color}" stroke-width="5" marker-end="url(#ah)" {d} stroke-linecap="round"/>'

def label(x, y, text, size, color):
    import concepts
    wdt = concepts.plen(text) * size * 0.95 + 14
    hr = size * 0.5 if '{' in text else 0
    return (f'<rect x="{sx(x) - wdt / 2}" y="{sy(y) - size - hr}" width="{wdt}" height="{size + 12 + hr}" rx="8" fill="#fff" opacity=".85"/>'
            + concepts.T(sx(x), sy(y), text, size, color))

def click(x, y):
    X, Y = sx(x), sy(y)
    return (f'<circle cx="{X}" cy="{Y}" r="16" fill="none" stroke="#ff6f00" stroke-width="3" opacity=".8"/>'
            f'<path d="M{X} {Y} l0 26 l7 -6 l5 11 l5 -2 l-5 -11 l9 -1 z" fill="#fff" stroke="#222" stroke-width="2" stroke-linejoin="round"/>')

def pen(script, sprite, idx, init=None, show=True):
    segs, S = pensim.run(script, init)
    o = ''
    for (x1, y1, x2, y2, col, w) in segs:
        o += f'<line x1="{sx(x1):.1f}" y1="{sy(y1):.1f}" x2="{sx(x2):.1f}" y2="{sy(y2):.1f}" stroke="{col}" stroke-width="{max(w, 2.2)}" stroke-linecap="round"/>'
    if show and sprite:
        o += spr(sprite, idx, S['x'], S['y'], S['size'], {'rot': S['dir'] - 90} if S['dir'] != 90 else {})
    return o

def monitor(name, value, idx=0):
    n = kana(name); v = str(value)
    w1 = len(n) * 13 + 14; w2 = max(len(v) * 10 + 14, 32)
    y = 6 + idx * 30
    return (f'<rect x="6" y="{y}" width="{w1 + w2 + 10}" height="24" rx="4" fill="#e6f0ff" stroke="#c4ccd9"/>'
            f'<text x="13" y="{y + 17}" font-size="13" class="f" fill="#575e75" font-weight="bold">{n}</text>'
            f'<rect x="{w1 + 6}" y="{y + 3}" width="{w2}" height="18" rx="4" fill="#ff8c1a"/>'
            f'<text x="{w1 + 6 + w2 / 2}" y="{y + 16}" font-size="13" class="f" fill="#fff" text-anchor="middle">{v}</text>')

def listmon(name, items, x, y, w=150, h=None):
    n = kana(name)
    rows = len(items)
    h = h or max(60, 26 + 26 * min(rows, 9) + 26)
    o = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#e6f0ff" stroke="#c4ccd9"/>'
         f'<text x="{x + w / 2}" y="{y + 17}" font-size="13" class="f" fill="#575e75" font-weight="bold" text-anchor="middle">{n}</text>')
    for k, it in enumerate(items[:9]):
        yy = y + 26 + 26 * k
        o += (f'<text x="{x + 12}" y="{yy + 16}" font-size="12" class="f" fill="#575e75" text-anchor="middle">{k + 1}</text>'
              f'<rect x="{x + 22}" y="{yy}" width="{w - 30}" height="22" rx="4" fill="#fc662c" stroke="#e64d00"/>'
              f'<text x="{x + 28}" y="{yy + 16}" font-size="13" class="f" fill="#fff">{kana(str(it))}</text>')
    if not items:
        o += f'<text x="{x + w / 2}" y="{y + h / 2 + 5}" font-size="12" class="f" fill="#575e75" text-anchor="middle">（{kana("{空|から}")}）</text>'
    o += f'<text x="{x + w / 2}" y="{y + h - 7}" font-size="12" class="f" fill="#575e75" text-anchor="middle">{kana("{長|なが}さ")} {len(items)}</text>'
    return o

def askbar(typed):
    return ('<rect x="10" y="308" width="460" height="44" rx="8" fill="#fff" stroke="#4c97ff" stroke-width="2"/>'
            '<rect x="18" y="316" width="400" height="28" rx="14" fill="#fff" stroke="#c4ccd9" stroke-width="2"/>'
            f'<text x="32" y="336" font-size="17" class="f" fill="#333">{kana(str(typed))}</text>'
            '<circle cx="446" cy="330" r="14" fill="#855cd6"/><path d="M439 330 l5 5 l9 -10" stroke="#fff" stroke-width="3" fill="none"/>')

DEFS = '<defs><marker id="ah" markerWidth="5" markerHeight="5" refX="3" refY="2.5" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L5,2.5 L0,5 z" fill="context-stroke"/></marker></defs>'

def scene(sc):
    out = f'<image href="{backdrop(sc["bg"])}" width="480" height="360" preserveAspectRatio="none"/>' if sc['bg'] else '<rect width="480" height="360" fill="#fff"/>'
    for it in sc['items']:
        k = it[0]
        if k == 's': out += spr(*it[1:])
        elif k == 'b': out += bubble(*it[1:])
        elif k == 'a': out += arrow(*it[1:])
        elif k == 'l': out += label(*it[1:])
        elif k == 'c': out += click(*it[1:])
        elif k == 'pen': out += pen(*it[1:])
        elif k == 'raw': out += it[1]
        elif k == 'var': out += monitor(*it[1:])
        elif k == 'list': out += listmon(*it[1:])
        elif k == 'ask': out += askbar(*it[1:])
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360">{DEFS}{out}<rect x="1" y="1" width="478" height="358" fill="none" stroke="#bbb" stroke-width="2"/></svg>'

def bgstrip(names):
    out = '<rect width="480" height="360" fill="#fff"/>'
    for i, n in enumerate(names):
        x = 12 + i * 160
        out += f'<image href="{backdrop(n)}" x="{x}" y="110" width="136" height="102" preserveAspectRatio="none"/><rect x="{x}" y="110" width="136" height="102" fill="none" stroke="#888" stroke-width="2"/>'
        if i < 2:
            out += f'<line x1="{x + 140}" y1="161" x2="{x + 154}" y2="161" stroke="#e65100" stroke-width="5" marker-end="url(#ah)"/>'
    out += click(140, 0) + '<text x="240" y="80" font-size="24" text-anchor="middle" class="f">ステージを クリック</text>'
    out += __import__('concepts').T(240, 270, '{背景|はいけい}が{次々|つぎつぎ}に{変|か}わる', 20, '#555')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360">{DEFS}{out}<rect x="1" y="1" width="478" height="358" fill="none" stroke="#bbb" stroke-width="2"/></svg>'

css = f"<style>@font-face{{font-family:U;src:url({paths.file_url(FONT)})}} body{{margin:0}} .f,.t{{font-family:U,sans-serif}} .t{{font-size:20px}} rt{{font-size:.5em}}</style>"
jobs = []
only = sys.argv[2] if len(sys.argv) > 2 else None
for w in WORKS:
    if only and w['id'] != only: continue
    jobs.append((f'{w["id"]}_kansei', bgstrip(['Blue Sky', 'Beach Malibu', 'Night City']) if w['kansei'] == 'bgstrip' else scene(w['kansei'])))
    n = 0
    for st in w['steps']:
        if st['kind'] == 'intro':
            if st.get('img'): jobs.append((st['image'][:-4], scene(st['img'])))
            continue
        n += 1
        if st.get('img'): jobs.append((f'{w["id"]}_step{n}', scene(st['img'])))
for name, svg in jobs:
    p = os.path.join(paths.TMP, f'img_{name}.html')
    open(p, 'w').write(f'<!doctype html><html><head><meta charset="utf-8">{css}</head><body>{svg}</body></html>')
    subprocess.run([paths.chrome(), '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                    '--window-size=480,360', '--force-device-scale-factor=2', '--virtual-time-budget=2000',
                    f'--screenshot={OUT}/{name}.png', paths.file_url(p)], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
print(len(jobs), 'images')
