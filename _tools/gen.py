import os, re, shutil, struct, math, io, wave, html, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from blocks import *
import importlib
from units import UNITS
UNO = sys.argv[1] if len(sys.argv) > 1 else '1'
MOD, UDIR, UTITLE, TFILE = UNITS[UNO]
WORKS = importlib.import_module(MOD).WORKS

def _fn(w):
    return f"{w['id']}_{re.sub(r'\{([^|{}]+)\|([^{}]+)\}', r'\1', w['title']).replace('：', '_')}"
ALL = []      # (id, plain title, unit dir, file name) in curriculum order
for _k in sorted(UNITS, key=int):
    _m, _d, _t, _tf = UNITS[_k]
    if not os.path.exists(os.path.join(paths.HERE, f'{_m}.py')): continue
    for _w in importlib.import_module(_m).WORKS:
        ALL.append((_w['id'], re.sub(r'\{([^|{}]+)\|([^{}]+)\}', r'\1', _w['title']), _d, _fn(_w)))
TALL = [(UNITS[k][2], UNITS[k][1], UNITS[k][3]) for k in sorted(UNITS, key=int) if os.path.exists(os.path.join(paths.HERE, f'{UNITS[k][0]}.py'))]

ROOT = paths.ROOT
C = f'{ROOT}/common'
U = f'{ROOT}/{UDIR}'
os.makedirs(f'{C}/fonts', exist_ok=True)
for d in ['student', 'teacher', 'sb3', 'images']:
    os.makedirs(f'{U}/{d}', exist_ok=True)

def ruby(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\[([→←↑↓])\]', r'<span class="kbd">\1</span>', s)
    return re.sub(r'\{([^|{}]+)\|([^{}]+)\}', r'<ruby>\1<rt>\2</rt></ruby>', s)

def plain(s):
    return re.sub(r'\{([^|{}]+)\|([^{}]+)\}', r'\1', s)

FLAGSVG = '<svg class="flag" viewBox="0 0 24 24" width="22" height="22"><line x1="4" y1="2" x2="4" y2="22" stroke="#2e7d32" stroke-width="2.5"/><path d="M4 3 q5 -2 9 1 q4 3 8 1 v9 q-4 2 -8 -1 q-4 -3 -9 -1z" fill="#4caf50" stroke="#2e7d32" stroke-width="1.5"/></svg>'

CSS = """
@font-face{font-family:'BIZ UDPGothic L';src:url(fonts/biz-udpgothic-japanese-400-normal.woff2) format('woff2');font-weight:400}
@font-face{font-family:'BIZ UDPGothic L';src:url(fonts/biz-udpgothic-japanese-700-normal.woff2) format('woff2');font-weight:700}
@font-face{font-family:'BIZ UDPGothic L';src:url(fonts/biz-udpgothic-latin-400-normal.woff2) format('woff2');font-weight:400;unicode-range:U+0000-00FF}
@font-face{font-family:'BIZ UDPGothic L';src:url(fonts/biz-udpgothic-latin-700-normal.woff2) format('woff2');font-weight:700;unicode-range:U+0000-00FF}
@page{size:A4;margin:11mm 12mm}
*{box-sizing:border-box}
body{font-family:'BIZ UDPGothic L','BIZ UDPGothic','Hiragino Maru Gothic ProN','Hiragino Sans',sans-serif;font-size:15.5px;line-height:2.05;color:#222;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{max-width:186mm;margin:0 auto}
@media screen{body{background:#eee}.page{background:#fff;padding:12mm;margin:10px auto;box-shadow:0 1px 4px #0003}}
rt{font-size:.5em;font-weight:400;color:inherit}
.top{display:flex;align-items:center;gap:12px;border-bottom:3px solid #4C97FF;padding-bottom:4px;margin-bottom:8px}
.num{background:#4C97FF;color:#fff;font-weight:700;font-size:22px;border-radius:10px;padding:2px 12px;line-height:1.5}
.top h1{font-size:26px;margin:0;flex:1;line-height:1.7}
.name{font-size:14px;white-space:nowrap}.name span{display:inline-block;width:42mm;border-bottom:1.5px solid #555}
.make{display:flex;gap:14px;align-items:flex-start;border:2px solid #ffbf00;border-radius:12px;padding:10px;background:#fffbea;break-inside:avoid}
.make img{width:78mm;border:1px solid #ccc;border-radius:6px;flex:none}
.make h2{font-size:17px;margin:0;color:#b26a00}.make h3{font-size:14px;margin:6px 0 0;color:#b26a00}
.make p{margin:0}
.words{display:flex;flex-wrap:wrap;gap:6px;margin-top:2px}.words span{border:2px solid #9966ff;border-radius:8px;padding:0 10px;font-size:19px;font-weight:700;background:#fff;line-height:1.9}
.step{border:2px solid #c9d3e6;border-radius:12px;margin-top:10px;padding:6px 12px 8px;break-inside:avoid}
.sh{display:flex;align-items:center;gap:10px;border-bottom:1.5px dashed #c9d3e6;margin:0 -4px 4px;padding-bottom:2px}
.badge{background:#4C97FF;color:#fff;border-radius:999px;padding:0 12px;font-weight:700;font-size:14px;line-height:1.9;white-space:nowrap}
.badge.intro{background:#888}.badge.b2{background:#2e9e6b}.badge.b3{background:#e07b00}
.stitle{font-weight:700;font-size:18px;flex:1}
.done{font-size:13px;white-space:nowrap;color:#555}.done b{display:inline-block;width:20px;height:20px;border:2px solid #555;border-radius:4px;vertical-align:middle;margin-left:4px}
.step p{margin:0}
.blk{display:flex;flex-wrap:wrap;gap:14px 26px;align-items:flex-start;margin:6px 0 2px 6px}
.blk svg{display:block}.blk>*{max-width:100%;min-width:0}
.read{font-size:12.5px;color:#555;line-height:2.1;margin-left:6px}.read span{display:inline-block;margin-right:12px}
.chips{font-size:13px;margin:2px 0}.chip rt{color:inherit}.kbd{display:inline-block;font-family:'Hiragino Sans','IPAGothic',sans-serif;border:1.5px solid #666;border-radius:5px;padding:0 5px;margin:0 2px;line-height:1.4;font-size:1.05em;background:#f6f6f6}.chip{display:inline-block;border-radius:10px;color:#fff;padding:3px 10px 1px;margin-right:6px;font-weight:700;line-height:1.5;vertical-align:middle}
.check{margin-top:6px;background:#eaf7ec;border-radius:8px;padding:6px 10px;font-weight:700;display:flex;align-items:center;gap:12px}.sg{display:flex;gap:10px;align-items:flex-start}.sl{flex:1;min-width:0}.sr{flex:none;width:60mm;padding-top:4px}.sr img{width:100%;border:1px solid #bbb;border-radius:4px;display:block}.check .flag{vertical-align:middle;margin-right:4px}
.check .flag{flex:none}
.tips{font-size:13.5px;color:#444;margin:4px 0 0;padding-left:1.2em}.tips li{list-style:'💡 '}
ul.bul{margin:4px 0;padding-left:1.4em;font-size:16.5px;font-weight:700;line-height:2.2}ul.bul li{list-style:'・'}
.bulbox{display:flex;gap:10px;flex-wrap:wrap}.bulbox ul{flex:1;min-width:70mm;background:#f4f8ff;border-radius:8px;padding:2px 10px 2px 1.6em;margin:4px 0}
.hint{border:2px dashed #2e9e6b;border-radius:10px;padding:2px 10px 6px;margin-top:6px}.hint .h{font-size:13px;color:#2e9e6b;font-weight:700}
.want{font-size:18px;font-weight:700;background:#fff4e0;border-radius:8px;padding:4px 12px;margin:4px 0}
.intro-img{display:flex;gap:12px;align-items:flex-start}.intro-img img{width:96mm;border:1px solid #ccc;border-radius:6px}
.intro-img ol,.intro-img ul{margin:0;padding-left:0;list-style:none;font-size:14.5px}
.intro-img.c img{width:70mm}.intro-img ul li,.intro-list li{margin-bottom:2px}
ul.intro-list{margin:2px 0;padding-left:1.3em;font-size:14.5px}ul.intro-list li{list-style:'・'}
.intro-img.c ul li{padding-left:1em;text-indent:-1em}.intro-img.c ul li::before{content:'・'}
.back{break-before:page}
.back .top{border-color:#e07b00}.back .num{background:#e07b00}
.arrange{border:2px solid #cf63cf;border-radius:12px;padding:6px 12px;margin-top:10px;background:#fdf2fd;break-inside:avoid}
.arrange h2{margin:0;font-size:17px;color:#a43ea4}
.arrange ul{margin:0;padding-left:1.4em}
.foot{font-size:11px;color:#999;text-align:right;margin-top:8px}
.nav{display:flex;justify-content:space-between;gap:10px;max-width:186mm;margin:10px auto;font-size:15px;line-height:1.6}
.nav a{background:#4C97FF;color:#fff;text-decoration:none;border-radius:999px;padding:6px 16px;font-weight:700}
.nav a:hover{background:#3373cc}
@media print{.nav{display:none}}
"""

def sbpre(script, cls='blocks'):
    return f'<pre class="{cls}">{html.escape(script_text(script))}</pre>'

def readings(scripts, seen=None):
    seen = set() if seen is None else seen
    out = []
    for s in scripts:
        for b in flatten(s):
            op = b[0]
            sk = op + (str(b[1]) if op == 'key' else '')
            if sk in seen: continue
            seen.add(sk)
            if op == 'key':
                k = b[1]
                r = (KEYRUBY.get(k, k) + ' ' if k in KEYRUBY else '') + READ['key']
                out.append(r)
            elif op in READ and op != 'forever':
                out.append(READ[op])
    return '<div class="read">よみかた：' + ''.join(f'<span>{ruby(r)}</span>' for r in out) + '</div>' if out else ''

def chips(cats):
    return ''.join(f'<span class="chip" style="background:{CAT[c][2]}">{ruby("{" + CAT[c][0] + "|" + CAT[c][1] + "}" if CAT[c][1] else CAT[c][0])}</span>' for c in cats)

def chips_for(scripts):
    cs = []
    for s in scripts:
        for c in flatten_all(s):
            if c not in cs: cs.append(c)
    return '<div class="chips">' + ruby('{使|つか}うブロックの{仲間|なかま}：') + chips(cs) + '</div>'

def check_html(c, img=None):
    if not c: return ''
    icon = FLAGSVG if '旗' in c else ''
    lab = ruby('{試|ため}してみよう：')
    return f'<div class="check"><div>{icon}{lab}{ruby(c)}</div></div>'

def tips_html(t):
    return '<ul class="tips">' + ''.join(f'<li>{ruby(x)}</li>' for x in t) + '</ul>' if t else ''

def header(w, back=False):
    t = ruby(w['title'])
    sub = '　<small style="font-size:15px">' + ruby('{裏面|うらめん}（こまったら{見|み}よう）') + '</small>' if back else ''
    return f'<div class="top"><div class="num">{w["id"]}</div><h1>{t}{sub}</h1></div>'

def student(w):
    h = [header(w)]
    sp = ''.join(f'<p>・<b>{ruby(n)}</b>：{ruby(d)}</p>' for n, d in w['sprites'])
    words = ''
    if False and w['words']:
        words = '<h3>' + ruby('{使|つか}う{言葉|ことば}') + '</h3><div class="words">' + ''.join(f'<span>{ruby(x)}</span>' for x in w['words']) + '</div>'
    h.append(f'<section class="make"><img src="../images/{w["id"]}_kansei.png" alt="完成画面"><div><h2>{ruby("{作|つく}るもの")}</h2><p>{ruby(w["make"])}</p><h3>{ruby("{使|つか}うスプライト")}</h3>{sp}{words}</div></section>')
    n = 0
    back = []
    seen_ops = set()
    for st in w['steps']:
        k = st['kind']
        if k == 'intro':
            badge = '<span class="badge intro">' + ruby('はじめに') + '</span>'
        else:
            n += 1
            cls = {'bullet': ' b2', 'hint': ' b3'}.get(k, '')
            badge = f'<span class="badge{cls}">ステップ{n}</span>'
        done = ''
        img = f'{w["id"]}_step{n}.png' if (k != 'intro' and st.get('img')) else None
        body = ''
        bottom = ''   # tips (💡) and 試してみよう: always full width, below the text + picture
        if k == 'intro':
            items = ''.join(f'<li>{ruby(x)}</li>' for x in st['text'])
            if st.get('image'):
                body = f'<div class="intro-img{' c' if st.get('img') else ''}"><img src="../images/{st["image"]}"><ul>{items}</ul></div>'
            else:
                body = f'<ul class="intro-list">{items}</ul>'
            if st.get('scripts'):
                body += '<div class="blk">' + ''.join(sbpre(s) for s in st['scripts']) + '</div>'
            body += tips_html(st.get('tips'))
        elif k in ('copy', 'work'):
            body = ''.join(f'<p>{ruby(x)}</p>' for x in st['text'])
            if k == 'copy':
                body += chips_for(st['scripts'])
                body += '<div class="blk">' + ''.join(sbpre(s) for s in st['scripts']) + '</div>'
            bottom = tips_html(st.get('tips')) + check_html(st.get('check'), img)
        elif k == 'bullet':
            body = ''.join(f'<p>{ruby(x)}</p>' for x in st['text'])
            body += '<div class="bulbox">' + ''.join('<ul class="bul">' + ''.join(f'<li>{ruby(x)}</li>' for x in g) + '</ul>' for g in st['bullets']) + '</div>'
            body += '<div class="hint"><div class="h">' + ruby('ヒント：{使|つか}うブロック（つなぎ{方|かた}は{自分|じぶん}で{考|かんが}えよう）') + '</div><div class="blk">' + ''.join(sbpre(s, 'blocks hintb') for s in st['hints']) + '</div>' + '</div>'
            bottom = tips_html(st.get('tips')) + check_html(st.get('check'), img)
        elif k == 'hint':
            body = f'<div class="want">やりたいこと：{ruby(st["want"])}</div>'
            body += '<div class="chips">' + ruby('{使|つか}うブロックの{仲間|なかま}：') + chips(st['cats']) + '</div>'
            body += '<p style="font-size:13px;color:#555">' + ruby('{困|こま}ったら{裏面|うらめん}のステップ') + str(n) + ruby('を{見|み}よう。') + '</p>'
            bottom = check_html(st.get('check'), img)
            bb = '<div class="bulbox">' + ''.join('<ul class="bul">' + ''.join(f'<li>{ruby(x)}</li>' for x in g) + '</ul>' for g in st['bullets']) + '</div>'
            bb += '<div class="hint"><div class="h">' + ruby('ヒント：{使|つか}うブロック') + '</div><div class="blk">' + ''.join(sbpre(s, 'blocks hintb') for s in st['hints']) + '</div>' + '</div>'
            bb += tips_html(st.get('tipsback'))
            back.append(f'<section class="step"><div class="sh"><span class="badge b3">ステップ{n}</span><span class="stitle">{ruby(st["title"])}</span></div>{bb}</section>')
        if img:
            body = f'<div class="sg"><div class="sl">{body}</div><div class="sr"><img src="../images/{img}" alt=""></div></div>'
        body += bottom
        h.append(f'<section class="step"><div class="sh">{badge}<span class="stitle">{ruby(st["title"])}</span>{done}</div>{body}</section>')
    if w.get('arrange'):
        h.append('<section class="arrange"><h2>アレンジもできるよ</h2><ul>' + ''.join(f'<li>{ruby(x)}</li>' for x in w['arrange']) + '</ul></section>')
    main = '<div class="page">' + ''.join(h) + '</div>'
    if back:
        main += '<div class="page back">' + header(w, back=True) + ''.join(back) + '</div>'
    i = [a[0] for a in ALL].index(w['id'])
    prv = ALL[i - 1] if i > 0 else None
    nxt = ALL[i + 1] if i + 1 < len(ALL) else None
    lk = lambda a: (f'../../{a[2]}/student/{html.escape(a[3])}.html', f'{a[0]} {html.escape(a[1])}')
    return page(f'{w["id"]} {plain(w["title"])}', main, scale=0.85,
                nav=(lk(prv) if prv else None, lk(nxt) if nxt else None),
                foot=f'{w["id"]} {plain(w["title"])}')

def navbar(nav):
    if not nav: return ''
    p, n = nav
    a = f'<a class="prev" href="{p[0]}">◀ {p[1]}</a>' if p else '<span></span>'
    b = f'<a class="next" href="{n[0]}">{n[1]} ▶</a>' if n else '<span></span>'
    return f'<nav class="nav">{a}{b}</nav>'

def page(title, body, scale=0.72, bodycls='', nav=None, foot=''):
    css_foot = foot.replace('"', '')
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<link rel="stylesheet" href="../../common/style.css">
<style>@page{{@bottom-center{{content:"{css_foot}　　" counter(page) " / " counter(pages) " ページ";font-family:'BIZ UDPGothic L',sans-serif;font-size:9pt;color:#555}}}}</style>
<script src="../../common/scratchblocks.min.js"></script><script src="../../common/translations-all.js"></script>
</head><body class="{bodycls}" data-scale="{scale}">{navbar(nav)}{body}{navbar(nav)}
<script src="../../common/render.js"></script></body></html>'''

TCSS = """
.tw{margin-top:0;margin-bottom:14px;border-top:3px solid #4C97FF;padding-top:4px}
.tw h2{font-size:20px;margin:0;break-after:avoid}.meta{font-size:14px;color:#444;line-height:1.7}
.sp{margin:6px 0 0 4px}.sp h3{font-size:14.5px;margin:0;color:#4C97FF;break-after:avoid}.sp .blk>*{break-inside:avoid}
body.t{line-height:1.6;font-size:14px}body.t .blk{gap:10px 22px}body.t .blk svg{margin-bottom:4px}
@media print{body.t .blk svg{width:var(--pw)!important}body.t .cols{column-count:2;column-gap:7mm;column-rule:1px dashed #ccc}body.t .blk{display:block}body.t .tw{break-before:auto}body.t .sp h3,body.t .tw h2{break-after:avoid}}
"""

def teacher():
    h = [f'<div class="page"><div class="top"><div class="num">先生用</div><h1>{UTITLE}　完成プログラム</h1></div>',
         '<p style="font-size:13px">各作品の完成プログラムです。スプライトは役割名で書いています。生徒が別のスプライトを選んでいても、プログラムは同じです。</p><div class="cols">']
    for w in WORKS:
        sec = f'<section class="tw"><h2>{w["id"]}　{plain(w["title"])}</h2>'
        for sname, scripts in w['final'].items():
            sec += f'<div class="sp"><h3>{"" if sname == "ステージ" else "スプライト："}{plain(sname)}</h3><div class="blk">' + ''.join(sbpre(s) for s in scripts) + '</div></div>'
        if w.get('tnote'):
            sec += f'<div class="meta">{w["tnote"]}</div>'
        h.append(sec + '</section>')
    h.append('</div></div>')
    i = [t[1] for t in TALL].index(UDIR)
    lk = lambda t: (f'../../{t[1]}/teacher/{t[2]}.html', '先生用 ' + t[0])
    nav = (lk(TALL[i - 1]) if i > 0 else None, lk(TALL[i + 1]) if i + 1 < len(TALL) else None)
    return page(f'先生用 {UTITLE}', ''.join(h), scale=0.7, bodycls='t', nav=nav, foot=f'先生用 {UTITLE}')

open(f'{C}/style.css', 'w').write('/* 生徒用・先生用テキスト共通のスタイル */' + CSS + TCSS)
open(f'{C}/render.js', 'w').write('''// pre.blocks に書いたブロックを、Scratch 3 の見た目（日本語）で描画する
(function () {
  var s = parseFloat(document.body.dataset.scale || '0.8');
  var opt = function (k) { return { style: 'scratch3', languages: ['en', 'ja'], scale: k }; };
  scratchblocks.renderMatching('pre.blocks:not(.hintb)', opt(s));
  scratchblocks.renderMatching('pre.hintb', opt(s * 0.85));
  // 枠からはみ出さないように、横幅を枠に合わせて縮める（縦横比はそのまま）
  document.querySelectorAll('.scratchblocks svg').forEach(function (g) {
    var w = parseFloat(g.getAttribute('width')), h = parseFloat(g.getAttribute('height'));
    if (!w || !h) return;
    if (!g.getAttribute('viewBox')) g.setAttribute('viewBox', '0 0 ' + w + ' ' + h);
    g.style.width = w + 'px'; g.style.maxWidth = '100%'; g.style.height = 'auto';
    // 印刷のとき、1ページ（1段）に入らない長いスクリプトは縮める
    var maxH = 800;
    g.style.setProperty('--pw', (h > maxH ? w * maxH / h : w) + 'px');
  });
  // 画像の横に収まらない広いブロックは、画像の下（横いっぱい）へ移す
  document.querySelectorAll('.sg').forEach(function (sg) {
    var sl = sg.querySelector('.sl'); if (!sl) return;
    var room = sl.clientWidth, after = sg;
    sl.querySelectorAll(':scope > .blk, :scope > .hint').forEach(function (b) {
      var wide = false;
      b.querySelectorAll('.scratchblocks svg').forEach(function (g) { if (parseFloat(g.style.width) > room - 30) wide = true; });
      if (wide) { after.parentNode.insertBefore(b, after.nextSibling); after = b; }
    });
  });
})();
''')
FN = {w['id']: f"{w['id']}_{plain(w['title']).replace('：', '_')}" for w in WORKS}
for w in WORKS:
    open(f'{U}/student/{FN[w["id"]]}.html', 'w').write(student(w))
open(f'{U}/teacher/{TFILE}.html', 'w').write(teacher())

# ---------------- sb3 -----------------
import lib
SV = paths.SVG
rd = lambda p: open(p, 'rb').read()
DEFAULT_CAT_SOUND = ('ニャー', lib.fetch('83c36d806dc92327b9e7049a565c6bff.wav'), 22050, 18688)
BLANK = ('背景1', b'<svg version="1.1" width="2" height="2" viewBox="-1 -1 2 2" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">\n  <!-- Exported by Scratch - http://scratch.mit.edu/ -->\n</svg>', 'svg', 240, 180, 1)

def lib_sprite(name, default_cat=False):
    s = lib.sprite(name)
    cos = [(('コスチューム%d' % (i + 1)) if default_cat else c['name'], lib.fetch(c['md5ext']), c['rotationCenterX'], c['rotationCenterY'], c['dataFormat'], c.get('bitmapResolution', 1) or 1) for i, c in enumerate(s['costumes'])]
    if default_cat:
        snd = [DEFAULT_CAT_SOUND]
    else:
        snd = [(x['name'], lib.fetch(x['md5ext']), x['rate'], x['sampleCount']) for x in s['sounds']]
    return cos, snd

for w in WORKS:
    cfg = w['sb3']
    bgs = [BLANK] if not cfg.get('backdrops') else []
    for bn in cfg.get('backdrops', []):
        if bn.startswith('file:'):
            nm, fn = bn[5:].split('=')
            bgs.append((nm, rd(f'{SV}/{fn}.svg'), 'svg', 240, 180, 1)); continue
        b = lib.backdrop(bn)
        bgs.append((b['name'].strip(), lib.fetch(b['md5ext']), b['dataFormat'], b['rotationCenterX'], b['rotationCenterY'], b.get('bitmapResolution', 1) or 1))
    sps = []
    for sp in cfg['sprites']:
        if sp.get('custom'):
            cos = [(n, rd(f'{SV}/{f}.svg'), cx, cy) for (n, f, cx, cy) in sp['custom']]
            snd = [('ポップ', lib.fetch('83a9787d4cb6f3b7632b4ddfebf74367.wav'), 44100, 1032)]
        else:
            cos, snd = lib_sprite(sp['lib'], sp.get('default_cat', False))
        if sp.get('only_costumes'):
            cos = [c for c in cos if c[0] in sp['only_costumes']]
        for cn in sp.get('extra_costumes', []):
            c = lib.costume(cn)
            cos.append((c['name'], lib.fetch(c['md5ext']), c['rotationCenterX'], c['rotationCenterY'], c['dataFormat'], c.get('bitmapResolution', 1) or 1))
        for sn in sp.get('extra_sounds', []):
            x = lib.sound(sn); snd.append((x['name'], lib.fetch(x['md5ext']), x['rate'], x['sampleCount']))
        d = dict(name=sp['name'], costumes=cos, sounds=snd, scripts=sp['scripts'])
        for k in ('x', 'y', 'size', 'direction', 'rotationStyle', 'costume', 'local', 'visible'):
            if k in sp: d[k] = sp[k]
        sps.append(d)
    make_sb3(f'{U}/sb3/{FN[w["id"]]}.sb3', bgs, sps, cfg.get('stage_scripts', []), cfg.get('shown'),
             cfg.get('lists'), cfg.get('listmon'))
    for fn in w.get('files', []):
        os.makedirs(f'{U}/sozai', exist_ok=True)
        shutil.copy(f'{SV}/{fn[1]}.svg', f'{U}/sozai/{fn[0]}.svg')
print('ok', list(FN.values()))
