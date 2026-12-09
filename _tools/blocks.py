# Block DSL -> scratchblocks (ja) text, ruby reading, category, and sb3 JSON
import json, hashlib, uuid, zipfile, io, re

KEYNAME = {'right arrow': '右向き矢印', 'left arrow': '左向き矢印', 'up arrow': '上向き矢印',
           'down arrow': '下向き矢印', 'space': 'スペース'}
KEYRUBY = {'right arrow': '{右向|みぎむ}き{矢印|やじるし}', 'left arrow': '{左向|ひだりむ}き{矢印|やじるし}',
           'up arrow': '{上向|うえむ}き{矢印|やじるし}', 'down arrow': '{下向|したむ}き{矢印|やじるし}', 'space': 'スペース'}

CAT = {'motion': ('動き', 'うごき', '#4C97FF'), 'looks': ('見た目', 'みため', '#9966FF'),
       'sound': ('音', 'おと', '#CF63CF'), 'event': ('イベント', '', '#FFBF00'),
       'control': ('制御', 'せいぎょ', '#FFAB19'), 'sensing': ('調べる', 'しらべる', '#5CB1D6'),
       'operators': ('演算', 'えんざん', '#59C059'), 'variables': ('変数', 'へんすう', '#FF8C1A'), 'pen': ('ペン', '', '#0fBD8C'), 'myblocks': ('ブロック{定義|ていぎ}', '', '#FF6680'), 'music': ('音楽', 'おんがく', '#0fBD8C')}

DRUMS = {1: 'スネアドラム', 2: 'バスドラム', 3: 'サイドスティック', 4: 'クラッシュシンバル', 5: 'オープンハイハット',
         6: 'クローズハイハット', 7: 'タンバリン', 8: '手拍子', 9: 'クラーベ', 10: 'ウッドブロック', 11: 'カウベル',
         12: 'トライアングル', 13: 'ボンゴ', 14: 'コンガ', 15: 'カバサ', 16: 'ギロ', 17: 'ビブラスラップ', 18: 'クイーカ'}
INSTR = {1: 'ピアノ', 2: '電子ピアノ', 3: 'オルガン', 4: 'ギター', 5: 'エレキギター', 6: 'ベース', 7: 'ピチカート',
         8: 'チェロ', 9: 'トロンボーン', 10: 'クラリネット', 11: 'サクソフォン', 12: 'フルート', 13: '木管フルート',
         14: 'バスーン', 15: '合唱団', 16: 'ビブラフォン', 17: 'ミュージックボックス', 18: 'スチールドラム',
         19: 'マリンバ', 20: 'シンセリード', 21: 'シンセパッド'}
PARAM = {'color': '色', 'saturation': '鮮やかさ', 'brightness': '明るさ', 'transparency': '透明度'}

OBJNAME = {'_mouse_': 'マウスのポインター', '_edge_': '端', '_myself_': '自分自身', '_random_': 'どこかの場所'}
EFFECT = {'brightness': '明るさ', 'ghost': '幽霊', 'color': '色'}

def fmt(n):
    if isinstance(n, tuple):
        k = n[0]
        if k == 'random': return f'({fmt(n[1])}) から ({fmt(n[2])}) までの乱数'
        if k == 'size': return '大きさ'
        if k == 'x': return 'x座標'
        if k == 'y': return 'y座標'
        if k == 'var': return n[1]
        if k == 'backdropnum': return '背景の [番号 v]'
        if k == 'costumenum': return 'コスチュームの [番号 v]'
        if k == 'answer': return '答え'
        if k == 'timer': return 'タイマー'
        if k == 'mousex': return 'マウスのx座標'
        if k == 'mousey': return 'マウスのy座標'
        if k == 'param': return f'{n[1]} :: custom-arg'
        if k == 'list': return f'{n[1]} :: list'
        if k in ('add', 'sub', 'mul', 'div'):
            o = {'add': '+', 'sub': '-', 'mul': '*', 'div': '/'}[k]
            return f'{arg(n[1])} {o} {arg(n[2])}'
        if k == 'join': return f'{sarg(n[1])} と {sarg(n[2])}'
        if k == 'mod': return f'{arg(n[1])} を {arg(n[2])} で割った余り'
        if k == 'round': return f'{arg(n[1])} を四捨五入'
        if k == 'item': return f'({n[2]} v) の {arg(n[1])} 番目'
        if k == 'length': return f'({n[1]} v) の長さ'
        if k == 'distance': return f'({OBJNAME.get(n[1], n[1])} v) までの距離'
        raise ValueError(n)
    return str(n)

def arg(v):
    # value in a round slot
    return f'({fmt(v)})'

def sarg(v):
    # value in a text slot
    if isinstance(v, tuple) and v[0] in BOOL: return cond(v)
    return f'({fmt(v)})' if isinstance(v, tuple) else f'[{v}]'

BOOL = {'touch', 'touchcolor', 'keyp', 'mousedown', 'eq', 'lt', 'gt', 'and', 'or', 'not', 'contains'}

def cond(c):
    k = c[0]
    if k == 'touch': return f'<({OBJNAME.get(c[1], c[1])} v) に触れた>'
    if k == 'touchcolor': return f'<[{c[1]}] 色に触れた>'
    if k == 'keyp': return f'<({KEYNAME.get(c[1], c[1])} v) キーが押された>'
    if k == 'mousedown': return '<マウスが押された>'
    if k == 'and': return f'<{cond(c[1])} かつ {cond(c[2])}>'
    if k == 'or': return f'<{cond(c[1])} または {cond(c[2])}>'
    if k == 'not': return f'<{cond(c[1])} ではない>'
    if k == 'contains': return f'<({c[1]} v) に {sarg(c[2])} が含まれる :: list>'
    if k in ('eq', 'lt', 'gt'):
        o = {'eq': '=', 'lt': '<', 'gt': '>'}[k]
        return f'<{sarg(c[1])} {o} {sarg(c[2])}>'
    raise ValueError(c)

def sb_text(b, ind=0):
    op, a = b[0], b[1:]
    t = {
        'flag': lambda: '@greenFlag が押されたとき',
        'key': lambda: f'[{KEYNAME.get(a[0], a[0])} v] キーが押されたとき',
        'clicked': lambda: 'このスプライトが押されたとき',
        'recv': lambda: f'({a[0]} v) を受け取ったとき',
        'bcast': lambda: f'({a[0]} v) を送る',
        'move': lambda: f'({fmt(a[0])}) 歩動かす',
        'bounce': lambda: 'もし端に着いたら、跳ね返る',
        'say': lambda: f'{sarg(a[0])} と ({fmt(a[1])}) 秒言う',
        'sayfree': lambda: f'{sarg(a[0])} と言う',
        'gotomouse': lambda: '(マウスのポインター v) へ行く',
        'pointto': lambda: f'({OBJNAME.get(a[0], a[0])} v) へ向ける',
        'changex': lambda: f'x座標を {arg(a[0])} ずつ変える',
        'changey': lambda: f'y座標を {arg(a[0])} ずつ変える',
        'setx': lambda: f'x座標を {arg(a[0])} にする',
        'sety': lambda: f'y座標を {arg(a[0])} にする',
        'seteffect': lambda: f'[{EFFECT[a[0]]} v] の効果を {arg(a[1])} にする',
        'changeeffect': lambda: f'[{EFFECT[a[0]]} v] の効果を {arg(a[1])} ずつ変える',
        'front': lambda: '[最前面 v] へ移動する',
        'setvar': lambda: f'[{a[0]} v] を {sarg(a[1])} にする',
        'changevar': lambda: f'[{a[0]} v] を {arg(a[1])} ずつ変える',
        'showvar': lambda: f'変数 [{a[0]} v] を表示する',
        'hidevar': lambda: f'変数 [{a[0]} v] を隠す',
        'bcastwait': lambda: f'({a[0]} v) を送って待つ',
        'backdropis': lambda: f'背景が [{a[0]} v] になったとき',
        'waituntil': lambda: f'{cond(a[0])} まで待つ',
        'stopall': lambda: '[すべてを止める v]',
        'think': lambda: f'[{a[0]}] と ({fmt(a[1])}) 秒考える',
        'wait': lambda: f'({fmt(a[0])}) 秒待つ',
        'point': lambda: (f'({fmt(a[0])}) 度に向ける' if isinstance(a[0], tuple) else f'({fmt(a[0])} v) 度に向ける'),
        'rotstyle': lambda: '回転方法を [左右のみ v] にする',
        'next': lambda: '次のコスチュームにする',
        'sound': lambda: f'({a[0]} v) の音を鳴らす',
        'gotoxy': lambda: f'x座標を {arg(a[0])} 、y座標を {arg(a[1])} にする',
        'goto_random': lambda: '(どこかの場所 v) へ行く',
        'glidexy': lambda: f'({fmt(a[0])}) 秒でx座標を ({fmt(a[1])}) に、y座標を ({fmt(a[2])}) に変える',
        'glide_random': lambda: f'({fmt(a[0])}) 秒で (どこかの場所 v) へ行く',
        'changesize': lambda: f'大きさを ({fmt(a[0])}) ずつ変える',
        'coloreffect': lambda: f'[色 v] の効果を ({fmt(a[0])}) ずつ変える',
        'setsize': lambda: f'大きさを ({fmt(a[0])}) %にする',
        'cleareffects': lambda: '画像効果をなくす',
        'show': lambda: '表示する',
        'hide': lambda: '隠す',
        'playuntil': lambda: f'終わるまで ({a[0]} v) の音を鳴らす',
        'switchcostume': lambda: f'コスチュームを ({a[0]} v) にする',
        'nextbackdrop': lambda: '次の背景にする',
        'switchbackdrop': lambda: f'背景を ({a[0]} v) にする',
        'stageclicked': lambda: 'ステージが押されたとき',
        'turnleft': lambda: f'@turnLeft ({fmt(a[0])}) 度回す',
        'turnright': lambda: f'@turnRight ({fmt(a[0])}) 度回す',
        'clear': lambda: '全部消す',
        'pendown': lambda: 'ペンを下ろす',
        'penup': lambda: 'ペンを上げる',
        'pencolor': lambda: f'ペンの色を [{a[0]}] にする',
        'setparam': lambda: f'ペンの ({PARAM[a[0]]} v) を ({fmt(a[1])}) にする',
        'changeparam': lambda: f'ペンの ({PARAM[a[0]]} v) を ({fmt(a[1])}) ずつ変える',
        'pensize': lambda: f'ペンの太さを ({fmt(a[0])}) にする',
        'changepensize': lambda: f'ペンの太さを ({fmt(a[0])}) ずつ変える',
        'note': lambda: f'({fmt(a[0])}) の音符を ({fmt(a[1])}) 拍鳴らす',
        'drum': lambda: f'(\\({a[0]}\\) {DRUMS[a[0]]} v) のドラムを ({fmt(a[1])}) 拍鳴らす',
        'rest': lambda: f'({fmt(a[0])}) 拍休む',
        'instrument': lambda: f'楽器を (\\({a[0]}\\) {INSTR[a[0]]} v) にする',
        'tempo': lambda: f'テンポを ({fmt(a[0])}) にする',
        'volume': lambda: f'音量を ({fmt(a[0])}) %にする',
        'stopsounds': lambda: 'すべての音を止める',
        'ask': lambda: f'{sarg(a[0])} と聞いて待つ',
        'additem': lambda: f'{sarg(a[0])} を [{a[1]} v] に追加する',
        'delitem': lambda: f'[{a[1]} v] の {arg(a[0])} 番目を削除する',
        'delall': lambda: f'[{a[0]} v] のすべてを削除する',
        'showlist': lambda: f'リスト [{a[0]} v] を表示する',
        'hidelist': lambda: f'リスト [{a[0]} v] を隠す',
        'clone': lambda: f'({OBJNAME.get(a[0], a[0])} v) のクローンを作る',
        'whenclone': lambda: 'クローンされたとき',
        'delclone': lambda: 'このクローンを削除する',
        'resettimer': lambda: 'タイマーをリセット',
        'stopthis': lambda: '[このスクリプトを止める v]',
        'gotosprite': lambda: f'({OBJNAME.get(a[0], a[0])} v) へ行く',
        'back': lambda: '[最背面 v] へ移動する',
        'define': lambda: '定義 ' + _proclabel(a[0], a[1], True),
        'call': lambda: _proclabel(a[0], a[1], False) + ' :: custom',
        'rotnone': lambda: '回転方法を [回転しない v] にする',
        'rotall': lambda: '回転方法を [自由に回転 v] にする',
    }
    if op == 'switchcostume' and isinstance(a[0], tuple):
        return f'コスチュームを {arg(a[0])} にする'
    if op == 'until':
        return f'{cond(a[0])} まで繰り返す\n' + '\n'.join(sb_text(x) for x in a[1]) + '\nend'
    if op == 'forever':
        return 'ずっと\n' + '\n'.join(sb_text(x) for x in a[0]) + '\nend'
    if op == 'if':
        return f'もし {cond(a[0])} なら\n' + '\n'.join(sb_text(x) for x in a[1]) + '\nend'
    if op == 'ifelse':
        return (f'もし {cond(a[0])} なら\n' + '\n'.join(sb_text(x) for x in a[1]) + '\nでなければ\n'
                + '\n'.join(sb_text(x) for x in a[2]) + '\nend')
    if op == 'repeat':
        return f'({fmt(a[0])}) 回繰り返す\n' + '\n'.join(sb_text(x) for x in a[1]) + '\nend'
    return t[op]()

def _proclabel(name, args, define):
    # name may contain %s placeholders for args, e.g. '家 %s'
    parts = name.split('%s')
    out = parts[0]
    for k, p in enumerate(parts[1:]):
        v = args[k]
        out += (f'({v} :: custom-arg)' if define else arg(v)) + p
    return out.strip()

def script_text(script):
    return '\n'.join(sb_text(b) for b in script)

READ = {
    'flag': '（{旗|はた}）が{押|お}されたとき', 'key': 'キーが{押|お}されたとき', 'clicked': 'このスプライトが{押|お}されたとき',
    'move': '{歩|ほ}{動|うご}かす', 'bounce': 'もし{端|はし}に{着|つ}いたら、{跳|は}ね{返|かえ}る',
    'say': 'と　{秒|びょう}{言|い}う', 'think': 'と　{秒|びょう}{考|かんが}える', 'wait': '{秒|びょう}{待|ま}つ',
    'point': '{度|ど}に{向|む}ける', 'rotstyle': '{回転方法|かいてんほうほう}を{左右|さゆう}のみにする',
    'next': '{次|つぎ}のコスチュームにする', 'sound': 'の{音|おと}を{鳴|な}らす',
    'gotoxy': 'x{座標|ざひょう}を　、y{座標|ざひょう}を　にする', 'goto_random': 'どこかの{場所|ばしょ}へ{行|い}く',
    'glidexy': '{秒|びょう}でx{座標|ざひょう}を　に、y{座標|ざひょう}を　に{変|か}える',
    'glide_random': '{秒|びょう}で　どこかの{場所|ばしょ}へ{行|い}く',
    'changesize': '{大|おお}きさを　ずつ{変|か}える', 'coloreffect': '{色|いろ}の{効果|こうか}を　ずつ{変|か}える',
    'setsize': '{大|おお}きさを　%にする', 'cleareffects': '{画像効果|がぞうこうか}をなくす',
    'show': '{表示|ひょうじ}する', 'hide': '{隠|かく}す', 'forever': 'ずっと',
}
OPCAT = {'flag': 'event', 'key': 'event', 'clicked': 'event', 'recv': 'event', 'bcast': 'event',
         'move': 'motion', 'bounce': 'motion', 'point': 'motion', 'rotstyle': 'motion', 'gotoxy': 'motion',
         'goto_random': 'motion', 'glidexy': 'motion', 'glide_random': 'motion',
         'say': 'looks', 'think': 'looks', 'next': 'looks', 'changesize': 'looks', 'coloreffect': 'looks',
         'setsize': 'looks', 'cleareffects': 'looks', 'show': 'looks', 'hide': 'looks',
         'sound': 'sound', 'wait': 'control', 'forever': 'control', 'playuntil': 'sound', 'switchcostume': 'looks', 'nextbackdrop': 'looks', 'switchbackdrop': 'looks', 'stageclicked': 'event',
         'repeat': 'control', 'turnleft': 'motion', 'turnright': 'motion',
         'clear': 'pen', 'pendown': 'pen', 'penup': 'pen', 'pencolor': 'pen', 'setparam': 'pen', 'changeparam': 'pen',
         'pensize': 'pen', 'changepensize': 'pen',
         'note': 'music', 'drum': 'music', 'rest': 'music', 'instrument': 'music', 'tempo': 'music',
         'volume': 'sound', 'stopsounds': 'sound',
         'sayfree': 'looks', 'gotomouse': 'motion', 'pointto': 'motion', 'changex': 'motion', 'changey': 'motion',
         'setx': 'motion', 'sety': 'motion', 'seteffect': 'looks', 'changeeffect': 'looks', 'front': 'looks',
         'setvar': 'variables', 'changevar': 'variables', 'showvar': 'variables', 'hidevar': 'variables',
         'bcastwait': 'event', 'backdropis': 'event', 'waituntil': 'control', 'stopall': 'control',
         'if': 'control', 'ifelse': 'control',
         'ask': 'sensing', 'additem': 'variables', 'delitem': 'variables', 'delall': 'variables', 'showlist': 'variables',
         'hidelist': 'variables', 'clone': 'control', 'whenclone': 'control', 'delclone': 'control', 'resettimer': 'sensing',
         'stopthis': 'control', 'gotosprite': 'motion', 'back': 'looks', 'define': 'myblocks', 'call': 'myblocks',
         'until': 'control', 'rotnone': 'motion', 'rotall': 'motion'}
RCAT = {'random': 'operators', 'size': 'looks', 'x': 'motion', 'y': 'motion', 'var': 'variables', 'backdropnum': 'looks',
        'touch': 'sensing', 'touchcolor': 'sensing', 'keyp': 'sensing', 'mousedown': 'sensing',
        'eq': 'operators', 'lt': 'operators', 'gt': 'operators',
        'costumenum': 'looks', 'answer': 'sensing', 'timer': 'sensing', 'mousex': 'sensing', 'mousey': 'sensing',
        'param': 'myblocks', 'list': 'variables', 'add': 'operators', 'sub': 'operators', 'mul': 'operators', 'div': 'operators',
        'join': 'operators', 'mod': 'operators', 'round': 'operators', 'item': 'variables', 'length': 'variables',
        'distance': 'sensing', 'and': 'operators', 'or': 'operators', 'not': 'operators', 'contains': 'variables'}

def reporters(b):
    for x in b[1:]:
        if isinstance(x, tuple):
            yield x
            yield from reporters(x)

def flatten_all(script):
    # every op and reporter category in a script (for the 'block family' chips)
    for b in flatten(script):
        yield OPCAT[b[0]]
        for r in reporters(b):
            yield RCAT[r[0]]

def flatten(script):
    for b in script:
        yield b
        if b[0] == 'forever':
            yield from flatten(b[1])
        if b[0] in ('repeat', 'until'):
            yield from flatten(b[2])
        if b[0] in ('if', 'ifelse'):
            yield from flatten(b[2])
        if b[0] == 'ifelse':
            yield from flatten(b[3])

# ---------------- sb3 -----------------
def _num(v, kind=4):
    return [1, [kind, str(v)]]

def vid(name):
    return 'var_' + hashlib.md5(name.encode()).hexdigest()[:12]
def lid(name):
    return 'list_' + hashlib.md5(name.encode()).hexdigest()[:12]
def aid(proc, name):
    return 'arg_' + hashlib.md5((proc + '/' + name).encode()).hexdigest()[:12]
def pid(proc):
    return proc.replace('%s', '%s')
def bid(name):
    return 'msg_' + hashlib.md5(name.encode()).hexdigest()[:12]
KEYOPT = lambda k: k
PROCS = {}   # proccode -> arg names (filled by make_sb3)

class Builder:
    def __init__(self):
        self.blocks = {}
        self.n = 0
    def nid(self):
        self.n += 1
        return f'b{self.n:03d}' + uuid.uuid4().hex[:8]
    def shadow(self, opcode, field, value, parent):
        i = self.nid()
        self.blocks[i] = {'opcode': opcode, 'next': None, 'parent': parent, 'inputs': {},
                          'fields': {field: [value, None]}, 'shadow': True, 'topLevel': False}
        return i
    def rep(self, r, parent):
        i = self.nid()
        if r[0] == 'random':
            self.blocks[i] = None
            ins = {'FROM': self.num(r[1], i), 'TO': self.num(r[2], i)}
            self.blocks[i] = {'opcode': 'operator_random', 'next': None, 'parent': parent, 'inputs': ins,
                              'fields': {}, 'shadow': False, 'topLevel': False}
        elif r[0] in ('size', 'x', 'y', 'mousedown'):
            op = {'size': 'looks_size', 'x': 'motion_xposition', 'y': 'motion_yposition', 'mousedown': 'sensing_mousedown'}[r[0]]
            self.blocks[i] = {'opcode': op, 'next': None, 'parent': parent, 'inputs': {},
                              'fields': {}, 'shadow': False, 'topLevel': False}
        elif r[0] == 'backdropnum':
            self.blocks[i] = {'opcode': 'looks_backdropnumbername', 'next': None, 'parent': parent, 'inputs': {},
                              'fields': {'NUMBER_NAME': ['number', None]}, 'shadow': False, 'topLevel': False}
        elif r[0] == 'touch':
            self.blocks[i] = None
            self.blocks[i] = {'opcode': 'sensing_touchingobject', 'next': None, 'parent': parent,
                              'inputs': {'TOUCHINGOBJECTMENU': [1, self.shadow('sensing_touchingobjectmenu', 'TOUCHINGOBJECTMENU', r[1], i)]},
                              'fields': {}, 'shadow': False, 'topLevel': False}
        elif r[0] == 'touchcolor':
            self.blocks[i] = {'opcode': 'sensing_touchingcolor', 'next': None, 'parent': parent,
                              'inputs': {'COLOR': [1, [9, r[1]]]}, 'fields': {}, 'shadow': False, 'topLevel': False}
        elif r[0] == 'keyp':
            self.blocks[i] = None
            self.blocks[i] = {'opcode': 'sensing_keypressed', 'next': None, 'parent': parent,
                              'inputs': {'KEY_OPTION': [1, self.shadow('sensing_keyoptions', 'KEY_OPTION', r[1], i)]},
                              'fields': {}, 'shadow': False, 'topLevel': False}
        elif r[0] in ('eq', 'lt', 'gt'):
            self.blocks[i] = None
            op = {'eq': 'operator_equals', 'lt': 'operator_lt', 'gt': 'operator_gt'}[r[0]]
            self.blocks[i] = {'opcode': op, 'next': None, 'parent': parent,
                              'inputs': {'OPERAND1': self.txt(r[1], i), 'OPERAND2': self.txt(r[2], i)},
                              'fields': {}, 'shadow': False, 'topLevel': False}
        elif r[0] in ('costumenum',):
            self.blocks[i] = {'opcode': 'looks_costumenumbername', 'next': None, 'parent': parent, 'inputs': {},
                              'fields': {'NUMBER_NAME': ['number', None]}, 'shadow': False, 'topLevel': False}
        elif r[0] in ('answer', 'timer', 'mousex', 'mousey'):
            op = {'answer': 'sensing_answer', 'timer': 'sensing_timer', 'mousex': 'sensing_mousex', 'mousey': 'sensing_mousey'}[r[0]]
            self.blocks[i] = {'opcode': op, 'next': None, 'parent': parent, 'inputs': {}, 'fields': {}, 'shadow': False, 'topLevel': False}
        elif r[0] == 'param':
            self.blocks[i] = {'opcode': 'argument_reporter_string_number', 'next': None, 'parent': parent, 'inputs': {},
                              'fields': {'VALUE': [r[1], None]}, 'shadow': False, 'topLevel': False}
        elif r[0] in ('add', 'sub', 'mul', 'div', 'mod'):
            self.blocks[i] = None
            op = {'add': 'operator_add', 'sub': 'operator_subtract', 'mul': 'operator_multiply', 'div': 'operator_divide', 'mod': 'operator_mod'}[r[0]]
            self.blocks[i] = {'opcode': op, 'next': None, 'parent': parent,
                              'inputs': {'NUM1': self.num(r[1], i, default=''), 'NUM2': self.num(r[2], i, default='')},
                              'fields': {}, 'shadow': False, 'topLevel': False}
        elif r[0] == 'round':
            self.blocks[i] = None
            self.blocks[i] = {'opcode': 'operator_round', 'next': None, 'parent': parent, 'inputs': {'NUM': self.num(r[1], i, default='')},
                              'fields': {}, 'shadow': False, 'topLevel': False}
        elif r[0] == 'join':
            self.blocks[i] = None
            self.blocks[i] = {'opcode': 'operator_join', 'next': None, 'parent': parent,
                              'inputs': {'STRING1': self.txt(r[1], i), 'STRING2': self.txt(r[2], i)},
                              'fields': {}, 'shadow': False, 'topLevel': False}
        elif r[0] in ('and', 'or'):
            self.blocks[i] = None
            self.blocks[i] = {'opcode': 'operator_' + r[0], 'next': None, 'parent': parent,
                              'inputs': {'OPERAND1': self.cnd(r[1], i), 'OPERAND2': self.cnd(r[2], i)},
                              'fields': {}, 'shadow': False, 'topLevel': False}
        elif r[0] == 'not':
            self.blocks[i] = None
            self.blocks[i] = {'opcode': 'operator_not', 'next': None, 'parent': parent,
                              'inputs': {'OPERAND': self.cnd(r[1], i)}, 'fields': {}, 'shadow': False, 'topLevel': False}
        elif r[0] == 'item':
            self.blocks[i] = None
            self.blocks[i] = {'opcode': 'data_itemoflist', 'next': None, 'parent': parent,
                              'inputs': {'INDEX': self.num(r[1], i, 7, '1')}, 'fields': {'LIST': [r[2], lid(r[2])]},
                              'shadow': False, 'topLevel': False}
        elif r[0] == 'length':
            self.blocks[i] = {'opcode': 'data_lengthoflist', 'next': None, 'parent': parent, 'inputs': {},
                              'fields': {'LIST': [r[1], lid(r[1])]}, 'shadow': False, 'topLevel': False}
        elif r[0] == 'contains':
            self.blocks[i] = None
            self.blocks[i] = {'opcode': 'data_listcontainsitem', 'next': None, 'parent': parent,
                              'inputs': {'ITEM': self.txt(r[2], i)}, 'fields': {'LIST': [r[1], lid(r[1])]},
                              'shadow': False, 'topLevel': False}
        elif r[0] == 'distance':
            self.blocks[i] = None
            self.blocks[i] = {'opcode': 'sensing_distanceto', 'next': None, 'parent': parent,
                              'inputs': {'DISTANCETOMENU': [1, self.shadow('sensing_distancetomenu', 'DISTANCETOMENU', r[1], i)]},
                              'fields': {}, 'shadow': False, 'topLevel': False}
        else:
            raise ValueError(r)
        return i
    def num(self, v, parent, kind=4, default='10'):
        if isinstance(v, tuple):
            if v[0] == 'var': return [3, [12, v[1], vid(v[1])], [kind, default]]
            if v[0] == 'list': return [3, [13, v[1], lid(v[1])], [kind, default]]
            return [3, self.rep(v, parent), [kind, default]]
        return [1, [kind, str(v)]]
    def txt(self, v, parent):
        if isinstance(v, tuple):
            if v[0] == 'var': return [3, [12, v[1], vid(v[1])], [10, '']]
            if v[0] == 'list': return [3, [13, v[1], lid(v[1])], [10, '']]
            if v[0] in BOOL: return [2, self.rep(v, parent)]
            return [3, self.rep(v, parent), [10, '']]
        return [1, [10, str(v)]]
    def cnd(self, c, parent):
        return [2, self.rep(c, parent)]
    def block(self, b, parent):
        op, a = b[0], b[1:]
        i = self.nid()
        inputs, fields = {}, {}
        opcode = None
        self.blocks[i] = None
        N = lambda v, kind=4: self.num(v, i, kind)
        if op == 'flag': opcode = 'event_whenflagclicked'
        elif op == 'key': opcode = 'event_whenkeypressed'; fields['KEY_OPTION'] = [a[0], None]
        elif op == 'clicked': opcode = 'event_whenthisspriteclicked'
        elif op == 'move': opcode = 'motion_movesteps'; inputs['STEPS'] = N(a[0])
        elif op == 'bounce': opcode = 'motion_ifonedgebounce'
        elif op == 'say': opcode = 'looks_sayforsecs'; inputs['MESSAGE'] = self.txt(a[0], i); inputs['SECS'] = N(a[1])
        elif op == 'sayfree': opcode = 'looks_say'; inputs['MESSAGE'] = self.txt(a[0], i)
        elif op == 'gotomouse': opcode = 'motion_goto'; inputs['TO'] = [1, self.shadow('motion_goto_menu', 'TO', '_mouse_', i)]
        elif op == 'pointto': opcode = 'motion_pointtowards'; inputs['TOWARDS'] = [1, self.shadow('motion_pointtowards_menu', 'TOWARDS', a[0], i)]
        elif op == 'changex': opcode = 'motion_changexby'; inputs['DX'] = N(a[0])
        elif op == 'changey': opcode = 'motion_changeyby'; inputs['DY'] = N(a[0])
        elif op == 'setx': opcode = 'motion_setx'; inputs['X'] = N(a[0])
        elif op == 'sety': opcode = 'motion_sety'; inputs['Y'] = N(a[0])
        elif op == 'seteffect': opcode = 'looks_seteffectto'; fields['EFFECT'] = [a[0].upper(), None]; inputs['VALUE'] = N(a[1])
        elif op == 'changeeffect': opcode = 'looks_changeeffectby'; fields['EFFECT'] = [a[0].upper(), None]; inputs['CHANGE'] = N(a[1])
        elif op == 'front': opcode = 'looks_gotofrontback'; fields['FRONT_BACK'] = ['front', None]
        elif op == 'setvar': opcode = 'data_setvariableto'; fields['VARIABLE'] = [a[0], vid(a[0])]; inputs['VALUE'] = self.txt(a[1], i)
        elif op == 'changevar': opcode = 'data_changevariableby'; fields['VARIABLE'] = [a[0], vid(a[0])]; inputs['VALUE'] = N(a[1])
        elif op == 'showvar': opcode = 'data_showvariable'; fields['VARIABLE'] = [a[0], vid(a[0])]
        elif op == 'hidevar': opcode = 'data_hidevariable'; fields['VARIABLE'] = [a[0], vid(a[0])]
        elif op == 'recv': opcode = 'event_whenbroadcastreceived'; fields['BROADCAST_OPTION'] = [a[0], bid(a[0])]
        elif op in ('bcast', 'bcastwait'):
            opcode = 'event_broadcast' if op == 'bcast' else 'event_broadcastandwait'
            inputs['BROADCAST_INPUT'] = [1, [11, a[0], bid(a[0])]]
        elif op == 'backdropis': opcode = 'event_whenbackdropswitchesto'; fields['BACKDROP'] = [a[0], None]
        elif op == 'waituntil': opcode = 'control_wait_until'; inputs['CONDITION'] = self.cnd(a[0], i)
        elif op == 'stopall': opcode = 'control_stop'; fields['STOP_OPTION'] = ['all', None]
        elif op in ('if', 'ifelse'):
            opcode = 'control_if' if op == 'if' else 'control_if_else'
            inputs['CONDITION'] = self.cnd(a[0], i)
            inputs['SUBSTACK'] = [2, self.chain(a[1], i)]
            if op == 'ifelse': inputs['SUBSTACK2'] = [2, self.chain(a[2], i)]
        elif op == 'think': opcode = 'looks_thinkforsecs'; inputs['MESSAGE'] = [1, [10, a[0]]]; inputs['SECS'] = N(a[1])
        elif op == 'wait': opcode = 'control_wait'; inputs['DURATION'] = N(a[0], 5)
        elif op == 'point': opcode = 'motion_pointindirection'; inputs['DIRECTION'] = N(a[0], 8)
        elif op == 'rotstyle': opcode = 'motion_setrotationstyle'; fields['STYLE'] = ['left-right', None]
        elif op == 'next': opcode = 'looks_nextcostume'
        elif op == 'sound':
            opcode = 'sound_play'; inputs['SOUND_MENU'] = [1, self.shadow('sound_sounds_menu', 'SOUND_MENU', a[0], i)]
        elif op == 'gotoxy': opcode = 'motion_gotoxy'; inputs['X'] = N(a[0]); inputs['Y'] = N(a[1])
        elif op == 'goto_random':
            opcode = 'motion_goto'; inputs['TO'] = [1, self.shadow('motion_goto_menu', 'TO', '_random_', i)]
        elif op == 'glidexy':
            opcode = 'motion_glidesecstoxy'; inputs['SECS'] = N(a[0]); inputs['X'] = N(a[1]); inputs['Y'] = N(a[2])
        elif op == 'glide_random':
            opcode = 'motion_glideto'; inputs['SECS'] = N(a[0])
            inputs['TO'] = [1, self.shadow('motion_glideto_menu', 'TO', '_random_', i)]
        elif op == 'changesize': opcode = 'looks_changesizeby'; inputs['CHANGE'] = N(a[0])
        elif op == 'coloreffect': opcode = 'looks_changeeffectby'; fields['EFFECT'] = ['COLOR', None]; inputs['CHANGE'] = N(a[0])
        elif op == 'setsize': opcode = 'looks_setsizeto'; inputs['SIZE'] = N(a[0])
        elif op == 'cleareffects': opcode = 'looks_cleargraphiceffects'
        elif op == 'show': opcode = 'looks_show'
        elif op == 'hide': opcode = 'looks_hide'
        elif op == 'playuntil':
            opcode = 'sound_playuntildone'; inputs['SOUND_MENU'] = [1, self.shadow('sound_sounds_menu', 'SOUND_MENU', a[0], i)]
        elif op == 'switchcostume':
            opcode = 'looks_switchcostumeto'
            if isinstance(a[0], tuple):
                inputs['COSTUME'] = [3, self.rep(a[0], i) if a[0][0] != 'var' else [12, a[0][1], vid(a[0][1])], self.shadow('looks_costume', 'COSTUME', '', i)]
            else:
                inputs['COSTUME'] = [1, self.shadow('looks_costume', 'COSTUME', a[0], i)]
        elif op == 'nextbackdrop': opcode = 'looks_nextbackdrop'
        elif op == 'switchbackdrop':
            opcode = 'looks_switchbackdropto'; inputs['BACKDROP'] = [1, self.shadow('looks_backdrops', 'BACKDROP', a[0], i)]
        elif op == 'stageclicked': opcode = 'event_whenstageclicked'
        elif op == 'turnleft': opcode = 'motion_turnleft'; inputs['DEGREES'] = N(a[0])
        elif op == 'turnright': opcode = 'motion_turnright'; inputs['DEGREES'] = N(a[0])
        elif op == 'clear': opcode = 'pen_clear'
        elif op == 'pendown': opcode = 'pen_penDown'
        elif op == 'penup': opcode = 'pen_penUp'
        elif op == 'pencolor': opcode = 'pen_setPenColorToColor'; inputs['COLOR'] = [1, [9, a[0]]]
        elif op in ('setparam', 'changeparam'):
            opcode = 'pen_setPenColorParamTo' if op == 'setparam' else 'pen_changePenColorParamBy'
            inputs['COLOR_PARAM'] = [1, self.shadow('pen_menu_colorParam', 'colorParam', a[0], i)]
            inputs['VALUE'] = N(a[1])
        elif op == 'pensize': opcode = 'pen_setPenSizeTo'; inputs['SIZE'] = N(a[0])
        elif op == 'changepensize': opcode = 'pen_changePenSizeBy'; inputs['SIZE'] = N(a[0])
        elif op == 'note':
            opcode = 'music_playNoteForBeats'
            if isinstance(a[0], tuple): inputs['NOTE'] = [3, self.rep(a[0], i), self.shadow('note', 'NOTE', 60, i)]
            else: inputs['NOTE'] = [1, self.shadow('note', 'NOTE', a[0], i)]
            inputs['BEATS'] = N(a[1])
        elif op == 'drum':
            opcode = 'music_playDrumForBeats'; inputs['DRUM'] = [1, self.shadow('music_menu_DRUM', 'DRUM', str(a[0]), i)]; inputs['BEATS'] = N(a[1])
        elif op == 'rest': opcode = 'music_restForBeats'; inputs['BEATS'] = N(a[0])
        elif op == 'instrument': opcode = 'music_setInstrument'; inputs['INSTRUMENT'] = [1, self.shadow('music_menu_INSTRUMENT', 'INSTRUMENT', str(a[0]), i)]
        elif op == 'tempo': opcode = 'music_setTempo'; inputs['TEMPO'] = N(a[0])
        elif op == 'volume': opcode = 'sound_setvolumeto'; inputs['VOLUME'] = N(a[0])
        elif op == 'stopsounds': opcode = 'sound_stopallsounds'
        elif op == 'ask': opcode = 'sensing_askandwait'; inputs['QUESTION'] = self.txt(a[0], i)
        elif op == 'additem': opcode = 'data_addtolist'; inputs['ITEM'] = self.txt(a[0], i); fields['LIST'] = [a[1], lid(a[1])]
        elif op == 'delitem': opcode = 'data_deleteoflist'; inputs['INDEX'] = N(a[0], 7); fields['LIST'] = [a[1], lid(a[1])]
        elif op == 'delall': opcode = 'data_deletealloflist'; fields['LIST'] = [a[0], lid(a[0])]
        elif op == 'showlist': opcode = 'data_showlist'; fields['LIST'] = [a[0], lid(a[0])]
        elif op == 'hidelist': opcode = 'data_hidelist'; fields['LIST'] = [a[0], lid(a[0])]
        elif op == 'clone':
            opcode = 'control_create_clone_of'
            inputs['CLONE_OPTION'] = [1, self.shadow('control_create_clone_of_menu', 'CLONE_OPTION', a[0], i)]
        elif op == 'whenclone': opcode = 'control_start_as_clone'
        elif op == 'delclone': opcode = 'control_delete_this_clone'
        elif op == 'resettimer': opcode = 'sensing_resettimer'
        elif op == 'stopthis': opcode = 'control_stop'; fields['STOP_OPTION'] = ['this script', None]
        elif op == 'gotosprite': opcode = 'motion_goto'; inputs['TO'] = [1, self.shadow('motion_goto_menu', 'TO', a[0], i)]
        elif op == 'back': opcode = 'looks_gotofrontback'; fields['FRONT_BACK'] = ['back', None]
        elif op == 'rotnone': opcode = 'motion_setrotationstyle'; fields['STYLE'] = ["don't rotate", None]
        elif op == 'rotall': opcode = 'motion_setrotationstyle'; fields['STYLE'] = ['all around', None]
        elif op == 'define':
            opcode = 'procedures_definition'
            names = list(a[1]); ids = [aid(a[0], n) for n in names]
            self.blocks[i] = {}
            pr = self.nid()
            pin = {}
            for n, k in zip(names, ids):
                ar = self.nid()
                self.blocks[ar] = {'opcode': 'argument_reporter_string_number', 'next': None, 'parent': pr, 'inputs': {},
                                   'fields': {'VALUE': [n, None]}, 'shadow': True, 'topLevel': False}
                pin[k] = [1, ar]
            self.blocks[pr] = {'opcode': 'procedures_prototype', 'next': None, 'parent': i, 'inputs': pin, 'fields': {},
                               'shadow': True, 'topLevel': False,
                               'mutation': {'tagName': 'mutation', 'children': [], 'proccode': a[0],
                                            'argumentids': json.dumps(ids), 'argumentnames': json.dumps(names, ensure_ascii=False),
                                            'argumentdefaults': json.dumps(['' for _ in names]), 'warp': 'false'}}
            inputs['custom_block'] = [1, pr]
        elif op == 'call':
            opcode = 'procedures_call'
            pnames = PROCS.get(a[0], [])
            ids = [aid(a[0], n) for n in pnames]
            for k, v in zip(ids, a[1]): inputs[k] = self.num(v, i, 10, '')
        elif op == 'until':
            opcode = 'control_repeat_until'; inputs['CONDITION'] = self.cnd(a[0], i)
            inputs['SUBSTACK'] = [2, self.chain(a[1], i)]
        elif op == 'repeat':
            opcode = 'control_repeat'; inputs['TIMES'] = N(a[0], 6)
            first = self.chain(a[1], i)
            inputs['SUBSTACK'] = [2, first]
        elif op == 'forever':
            opcode = 'control_forever'
            self.blocks[i] = None
            first = self.chain(a[0], i)
            inputs['SUBSTACK'] = [2, first]
        else:
            raise ValueError(op)
        self.blocks[i] = {'opcode': opcode, 'next': None, 'parent': parent, 'inputs': inputs,
                          'fields': fields, 'shadow': False, 'topLevel': False}
        if op == 'call':
            pnames = PROCS.get(a[0], [])
            self.blocks[i]['mutation'] = {'tagName': 'mutation', 'children': [], 'proccode': a[0],
                                          'argumentids': json.dumps([aid(a[0], n) for n in pnames]), 'warp': 'false'}
        if op == 'stopthis':
            self.blocks[i]['mutation'] = {'tagName': 'mutation', 'children': [], 'hasnext': 'false'}
        if op == 'stopall':
            self.blocks[i]['mutation'] = {'tagName': 'mutation', 'children': [], 'hasnext': 'false'}
        return i
    def chain(self, script, parent):
        first = prev = None
        for b in script:
            i = self.block(b, prev if prev else parent)
            if prev: self.blocks[prev]['next'] = i
            else: first = i
            prev = i
        return first
    def add_script(self, script, x, y):
        first = self.chain(script, None)
        self.blocks[first]['topLevel'] = True
        self.blocks[first]['parent'] = None
        self.blocks[first]['x'] = x; self.blocks[first]['y'] = y
        return first

def asset_entry(name, data, fmt, extra):
    md5 = hashlib.md5(data).hexdigest()
    e = {'name': name, 'assetId': md5, 'md5ext': f'{md5}.{fmt}', 'dataFormat': fmt}
    e.update(extra)
    return e, (f'{md5}.{fmt}', data)

LS = []
def _walk_names(scripts):
    vs, ms = [], []
    del LS[:]
    def addl(n):
        if n not in LS: LS.append(n)
    def rep(x):
        if isinstance(x, tuple):
            if x[0] == 'var' and x[1] not in vs: vs.append(x[1])
            if x[0] in ('list', 'length'): addl(x[1])
            if x[0] == 'item': addl(x[2])
            if x[0] == 'contains': addl(x[1])
            for y in x[1:]: rep(y)
        if isinstance(x, list):
            for y in x: rep(y)
    for sc in scripts:
        for b in flatten(sc):
            if b[0] in ('setvar', 'changevar', 'showvar', 'hidevar') and b[1] not in vs: vs.append(b[1])
            if b[0] in ('recv', 'bcast', 'bcastwait') and b[1] not in ms: ms.append(b[1])
            if b[0] in ('additem', 'delitem'): addl(b[2])
            if b[0] in ('delall', 'showlist', 'hidelist'): addl(b[1])
            if b[0] == 'define': PROCS[b[1]] = list(b[2])
            for y in b[1:]: rep(y)
    return vs, ms

def make_sb3(path, stage_bg, sprites, stage_scripts=(), shown=None, lists=None, listmon=None, local=None):
    """stage_bg: (name, svgbytes). sprites: list of dict(name, costumes=[(name,bytes,cx,cy)],
    sounds=[(name,bytes,rate,count)], scripts=[script...], x,y,size,direction,rotationStyle)"""
    files = {}
    targets = []
    bes = []
    for (bn, bdata, bfmt, bcx, bcy, bres) in stage_bg:
        be, f = asset_entry(bn, bdata, bfmt, {'rotationCenterX': bcx, 'rotationCenterY': bcy, 'bitmapResolution': bres})
        files[f[0]] = f[1]; bes.append(be)
    sb = Builder(); yy = 20
    for s_ in stage_scripts:
        sb.add_script(s_, 20, yy); yy += 60 + 52 * sum(1 for _ in flatten(s_))
    allsc = list(stage_scripts) + [x for sp in sprites for x in sp['scripts']]
    PROCS.clear()
    VS, MS = _walk_names(allsc)
    lists = lists or {}
    LSALL = list(LS) + [l for l in lists if l not in LS]
    LOCAL = {}
    for sp in sprites:
        for v in sp.get('local', []): LOCAL[v] = sp['name']
    GV = [v for v in VS if v not in LOCAL]
    # sb3 blocks must be rebuilt after PROCS is known
    sb = Builder(); yy = 20
    for s_ in stage_scripts:
        sb.add_script(s_, 20, yy); yy += 60 + 52 * sum(1 for _ in flatten(s_))
    targets.append({'isStage': True, 'name': 'Stage', 'variables': {vid(v): [v, 0] for v in GV},
                    'lists': {lid(l): [l, list(lists.get(l, []))] for l in LSALL},
                    'broadcasts': {bid(m): m for m in MS},
                    'blocks': sb.blocks, 'comments': {}, 'currentCostume': 0, 'costumes': bes, 'sounds': [],
                    'volume': 100, 'layerOrder': 0, 'tempo': 60, 'videoTransparency': 50,
                    'videoState': 'on', 'textToSpeechLanguage': None})
    for li, sp in enumerate(sprites):
        bld = Builder()
        y = 20
        for s in sp['scripts']:
            bld.add_script(s, 20, y)
            y += 60 + 52 * sum(1 for _ in flatten(s))
        costumes = []
        for (cn, data, cx, cy, *rest) in sp['costumes']:
            fmt_, res_ = (rest + ['svg', 1])[:2] if rest else ('svg', 1)
            e, f = asset_entry(cn, data, fmt_, {'bitmapResolution': res_, 'rotationCenterX': cx, 'rotationCenterY': cy})
            files[f[0]] = f[1]; costumes.append(e)
        sounds = []
        for (sn, data, rate, cnt) in sp.get('sounds', []):
            e, f = asset_entry(sn, data, 'wav', {'format': '', 'rate': rate, 'sampleCount': cnt})
            files[f[0]] = f[1]; sounds.append(e)
        targets.append({'isStage': False, 'name': sp['name'], 'variables': {vid(v): [v, 0] for v in sp.get('local', [])}, 'lists': {}, 'broadcasts': {},
                        'blocks': bld.blocks, 'comments': {}, 'currentCostume': sp.get('costume', 0), 'costumes': costumes,
                        'sounds': sounds, 'volume': 100, 'layerOrder': li + 1,
                        'x': sp.get('x', 0), 'y': sp.get('y', 0), 'size': sp.get('size', 100),
                        'visible': sp.get('visible', True),
                        'direction': sp.get('direction', 90), 'draggable': False,
                        'rotationStyle': sp.get('rotationStyle', 'all around')})
    exts = sorted({b['opcode'].split('_')[0] for t in targets for b in t['blocks'].values()} & {'pen', 'music'})
    shown = GV if shown is None else shown
    mons = [{'id': vid(v), 'mode': 'default', 'opcode': 'data_variable', 'params': {'VARIABLE': v}, 'spriteName': None,
             'value': 0, 'width': 0, 'height': 0, 'x': 5, 'y': 5 + 27 * k, 'visible': True,
             'sliderMin': 0, 'sliderMax': 100, 'isDiscrete': True} for k, v in enumerate(shown)]
    for k, (l, pos) in enumerate((listmon or {}).items()):
        x, y, w, h = pos
        mons.append({'id': lid(l), 'mode': 'list', 'opcode': 'data_listcontents', 'params': {'LIST': l}, 'spriteName': None,
                     'value': list(lists.get(l, [])), 'width': w, 'height': h, 'x': x, 'y': y, 'visible': True})
    proj = {'targets': targets, 'monitors': mons, 'extensions': exts,
            'meta': {'semver': '3.0.0', 'vm': '0.2.0', 'agent': 'scratch-materials-generator'}}
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('project.json', json.dumps(proj, ensure_ascii=False))
        for n, d in files.items():
            z.writestr(n, d)
