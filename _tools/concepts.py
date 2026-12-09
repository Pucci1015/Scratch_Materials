# Raw SVG fragments (480x360 canvas) for concept pictures in 'はじめに' steps
import html as _html, re as _re

def rhtml(s):
    s = _html.escape(s, quote=False)
    return _re.sub(r'\{([^|{}]+)\|([^{}]+)\}', r'<ruby>\1<rt>\2</rt></ruby>', s)

def plen(s):
    return len(_re.sub(r'\{([^|{}]+)\|([^{}]+)\}', r'\1', s))

def T(x, y, s, size=20, color='#333', anchor='middle', bold=False):
    """Text with ruby ({漢字|よみ}); y is the baseline, like SVG <text>."""
    w = 'bold' if bold else 'normal'
    if anchor == 'middle': fx, fw, al = x - 300, 600, 'center'
    elif anchor == 'start': fx, fw, al = x, 600, 'left'
    else: fx, fw, al = x - 600, 600, 'right'
    top = y - size * 1.55
    return (f'<foreignObject x="{fx}" y="{top}" width="{fw}" height="{size * 2}">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" class="f" style="font-size:{size}px;color:{color};text-align:{al};'
            f'font-weight:{w};line-height:{size * 1.9}px;white-space:nowrap;padding-top:0">{rhtml(s)}</div></foreignObject>')

def arrow(x1, y1, x2, y2, c='#e65100', w=5):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" marker-end="url(#ah)" stroke-linecap="round"/>'

def box(x, y, w, h, fill='#fff', stroke='#888', r=10):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>'

# 向き（2-2, 3-2）
DIRECTION = (arrow(240, 190, 240, 75, '#1565c0') + arrow(240, 190, 375, 190) + arrow(240, 190, 240, 305, '#888') + arrow(240, 190, 105, 190, '#2e7d32')
             + T(240, 60, '0{度|ど}（{上|うえ}）') + T(420, 196, '90{度|ど}', 22, '#e65100') + T(420, 222, '（{右|みぎ}）', 16) + T(240, 340, '180{度|ど}（{下|した}）')
             + T(62, 196, '-90{度|ど}', 22, '#2e7d32') + T(62, 222, '（{左|ひだり}）', 16)
             + '<path d="M240 140 A50 50 0 0 1 290 190" fill="none" stroke="#c62828" stroke-width="3" stroke-dasharray="6 4"/>'
             + T(300, 140, '90{度回|どまわ}す', 16, '#c62828', 'start')
             + T(380, 345, 'ぐるっと1{周|しゅう}＝360{度|ど}', 16, '#555'))

# けんばん（2-5）
def keyboard():
    names = ['ド', 'レ', 'ミ', 'ファ', 'ソ', 'ラ', 'シ', 'ド']
    nums = [60, 62, 64, 65, 67, 69, 71, 72]
    o = ''
    x0, w = 40, 50
    for i in range(8):
        o += f'<rect x="{x0 + i * w}" y="90" width="{w}" height="170" fill="#fff" stroke="#333" stroke-width="2"/>'
        o += T(x0 + i * w + w / 2, 230, names[i], 18) + T(x0 + i * w + w / 2, 252, str(nums[i]), 16, '#c62828', bold=True)
    for i in [0, 1, 3, 4, 5]:
        o += f'<rect x="{x0 + i * w + 34}" y="90" width="32" height="100" fill="#333"/>'
    o += T(240, 50, '{音|おと}の{高|たか}さは{数|かず}で{決|き}める', 22) + T(240, 300, '1{拍|はく}＝{手拍子|てびょうし}1{回|かい}', 20, '#555')
    o += T(240, 330, '0.5{拍|はく}＝{半分|はんぶん}の{長|なが}さ', 18, '#555')
    return o
KEYBOARD = keyboard()

# もし（3-1）
def diamond(cx, cy, w, h, text, fill='#d8eff8'):
    return (f'<path d="M{cx - w / 2} {cy} L{cx - w / 2 + 22} {cy - h / 2} L{cx + w / 2 - 22} {cy - h / 2} L{cx + w / 2} {cy} L{cx + w / 2 - 22} {cy + h / 2} L{cx - w / 2 + 22} {cy + h / 2} Z" fill="{fill}" stroke="#5cb1d6" stroke-width="3"/>'
            + T(cx, cy + 7, text, 19))
IF_FLOW = (diamond(240, 80, 300, 70, 'ネズミに{触|ふ}れた？')
           + arrow(150, 118, 110, 190, '#2e7d32') + T(100, 160, 'はい', 20, '#2e7d32', bold=True)
           + box(20, 200, 200, 56, '#f3ecff', '#9966ff') + T(120, 235, '「つかまえた！」と{言|い}う', 18)
           + arrow(330, 118, 370, 190, '#c62828') + T(390, 160, 'いいえ', 20, '#c62828', bold=True)
           + box(270, 200, 190, 56, '#f5f5f5', '#bbb') + T(365, 235, '{何|なに}もしない', 18, '#777')
           + T(240, 320, '「ずっと」の{中|なか}で、{何度|なんど}もたしかめる', 19, '#555'))

# もし〜なら、でなければ（3-5）
IFELSE_FLOW = (diamond(240, 80, 340, 70, 'マウスが{触|ふ}れている？')
               + arrow(140, 118, 110, 190, '#2e7d32') + T(95, 160, 'はい', 20, '#2e7d32', bold=True)
               + box(20, 200, 200, 56, '#f3ecff', '#9966ff') + T(120, 235, '{明|あか}るくする', 18)
               + arrow(340, 118, 370, 190, '#c62828') + T(395, 160, 'いいえ', 20, '#c62828', bold=True)
               + box(260, 200, 200, 56, '#f3ecff', '#9966ff') + T(360, 235, '{元|もと}に{戻|もど}す', 18)
               + T(240, 320, '{必|かなら}ずどちらか{片方|かたほう}が{動|うご}く', 19, '#555'))

# くらべる（3-7）
COMPARE = (T(240, 50, 'ワニの{口|くち}は{大|おお}きいほうを{食|た}べる', 22)
           + T(150, 140, '5 ＞ 3', 46, '#2e7d32', bold=True) + T(150, 185, '{本当|ほんとう}', 22, '#2e7d32')
           + T(340, 140, '2 ＞ 7', 46, '#c62828', bold=True) + T(340, 185, 'ちがう', 22, '#c62828')
           + T(150, 270, '3 ＜ 5', 46, '#2e7d32', bold=True) + T(150, 315, '{本当|ほんとう}', 22, '#2e7d32')
           + T(340, 270, '4 ＝ 4', 46, '#2e7d32', bold=True) + T(340, 315, '{本当|ほんとう}', 22, '#2e7d32'))

# メッセージ（4-1）
MESSAGE = (box(130, 140, 220, 80, '#fff8e1', '#ffbf00') + '<path d="M130 140 L240 190 L350 140" fill="none" stroke="#ffbf00" stroke-width="3"/>'
           + T(240, 125, 'メッセージ「へんじ」', 22, '#b26a00', bold=True)
           + arrow(70, 260, 390, 260) + T(70, 300, '{送|おく}る', 22, '#e65100') + T(385, 300, '{受|う}け{取|と}ったとき', 22, '#e65100')
           + T(240, 50, '{他|ほか}のキャラへの「{合図|あいず}」', 24))

# 変数（5-1）
def varbox(x, label, value):
    return (f'<path d="M{x} 150 l25 -25 h120 l-25 25 z" fill="#ffd8b0" stroke="#ff8c1a" stroke-width="3"/>'
            + box(x, 150, 120, 110, '#ffe9d4', '#ff8c1a', 4) + T(x + 60, 222, value, 48, '#d35400', bold=True) + T(x + 60, 285, label, 20, '#333'))
VARIABLE = (T(240, 50, '{変数|へんすう}＝{名前|なまえ}のついた{箱|はこ}', 24)
            + varbox(10, '0にする', '0') + arrow(138, 205, 162, 205)
            + varbox(170, '1ずつ{変|か}える', '1') + arrow(298, 205, 322, 205)
            + varbox(330, 'もう1{回|かい}', '2')
            + T(240, 340, '{箱|はこ}の{中|なか}の{数|かず}は、ステージの{左上|ひだりうえ}に{出|で}る', 18, '#555'))

# ---- unit 6+
def _row(y, a, b, label):
    return (box(70, y - 34, 110, 48, '#fff', '#888') + T(125, y, a, 34, '#333', bold=True)
            + arrow(195, y - 10, 265, y - 10, '#59C059', 5)
            + box(280, y - 34, 110, 48, '#e8f7e8', '#59C059') + T(335, y, b, 34, '#2e7d32', bold=True)
            + T(440, y - 2, label, 16, '#555'))
ARITH = (T(240, 40, '{算数|さんすう}の{記号|きごう}とScratchの{記号|きごう}', 22)
         + T(125, 78, '{算数|さんすう}', 16, '#555') + T(335, 78, 'Scratch', 16, '#2e7d32')
         + _row(130, '＋', '+', '{足|た}し{算|ざん}') + _row(190, '−', '-', '{引|ひ}き{算|ざん}')
         + _row(250, '×', '*', 'かけ{算|ざん}') + _row(310, '÷', '/', '{割|わ}り{算|ざん}'))

def _cell(x, y, w, t, fill='#fc662c'):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="5" fill="{fill}" stroke="#e64d00" stroke-width="2"/>'
            + T(x + 14, y + 25, t, 20, '#fff', 'start'))
def _listbox(x, y, name, items, w=170):
    h = 44 + 40 * len(items) + 26
    o = box(x, y, w, h, '#e6f0ff', '#c4ccd9', 6) + T(x + w / 2, y + 28, name, 18, '#575e75', bold=True)
    for k, it in enumerate(items):
        o += T(x + 16, y + 68 + 40 * k, str(k + 1), 18, '#575e75') + _cell(x + 32, y + 44 + 40 * k, w - 44, it)
    return o + T(x + w / 2, y + h - 6, '{長|なが}さ ' + str(len(items)), 15, '#575e75')
LIST = (T(240, 36, 'リスト＝{番号|ばんごう}つきの{箱|はこ}が{並|なら}んだ{棚|たな}', 22)
        + _listbox(40, 60, 'おみくじ', ['{大吉|だいきち}', '{中吉|ちゅうきち}', '{小吉|しょうきち}', '{凶|きょう}'])
        + arrow(225, 152, 285, 152, '#ff661a', 5)
        + T(360, 120, '「おみくじ」の', 18) + T(360, 150, '2{番目|ばんめ}は？', 18)
        + box(300, 170, 120, 46, '#fff', '#fc662c') + T(360, 202, '{中吉|ちゅうきち}', 24, '#e64d00', bold=True)
        + T(360, 280, '{長|なが}さ＝{入|はい}っている{数|かず}', 16, '#555'))

def _gate(x, title, rows):
    o = T(x + 100, 52, title, 26, '#2e7d32', bold=True)
    for k, (a, b, r) in enumerate(rows):
        y = 100 + 58 * k
        col = '#2e7d32' if r == 'はい' else '#c62828'
        o += T(x + 20, y, a, 17, '#333', 'start') + T(x + 20, y + 24, b, 17, '#333', 'start') + T(x + 190, y + 12, '→ ' + r, 18, col, 'end', True)
    return o
LOGIC = (_gate(10, 'かつ', [('A：はい', 'B：はい', 'はい'), ('A：はい', 'B：いいえ', 'いいえ'), ('A：いいえ', 'B：はい', 'いいえ'), ('A：いいえ', 'B：いいえ', 'いいえ')])
         + '<line x1="240" y1="30" x2="240" y2="330" stroke="#ccc" stroke-width="2"/>'
         + _gate(250, 'または', [('A：はい', 'B：はい', 'はい'), ('A：はい', 'B：いいえ', 'はい'), ('A：いいえ', 'B：はい', 'はい'), ('A：いいえ', 'B：いいえ', 'いいえ')])
         + T(240, 345, '「ではない」は、はい と いいえ を{反対|はんたい}にする', 17, '#555'))

GRAVITY = (T(240, 36, 'ジャンプのしくみ（{重力|じゅうりょく}）', 22)
           + ''.join(f'<circle cx="{60 + k * 38}" cy="{300 - (12 * k - k * k) * 4.2}" r="9" fill="#4c97ff" opacity="{0.35 + k * 0.05}"/>' for k in range(0, 13))
           + T(70, 330, '{速|はや}さ 12', 15, '#555') + T(290, 125, '{速|はや}さ 0（てっぺん）', 15, '#555') + T(420, 330, '{速|はや}さ -12', 15, '#555')
           + T(240, 70, '{毎回|まいかい}「{速|はや}さ」だけ{上|うえ}へ{動|うご}き、{速|はや}さを1ずつ{減|へ}らす', 16, '#333'))

def _clonepic():
    o = T(240, 36, 'クローン＝{自分|じぶん}のコピー', 22)
    o += box(40, 120, 120, 120, '#fff4e0', '#ffab19') + T(100, 270, '{本物|ほんもの}（{親|おや}）', 16)
    for k in range(4):
        x = 230 + (k % 2) * 120; y = 80 + (k // 2) * 130
        o += box(x, y, 100, 100, '#fff', '#ffab19') + T(x + 50, y + 126, 'クローン', 14, '#b26a00')
    return o + arrow(165, 180, 222, 130, '#ffab19', 4) + arrow(165, 180, 222, 230, '#ffab19', 4)
CLONE = _clonepic()
