# Simple Scratch pen simulator for step / result images
import math, colorsys, random

def hsv_hex(c, s=100, v=100):
    r, g, b = colorsys.hsv_to_rgb((c % 100) / 100, s / 100, v / 100)
    return '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))

def hex_color(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hh, s, v = colorsys.rgb_to_hsv(r, g, b)
    return hh * 100, s * 100, v * 100

PROCS = {}   # proccode -> (param names, body)

def run(script, st=None):
    st = st or {}
    S = dict(x=0, y=0, dir=90, down=False, color=66.66, sat=100, bri=100, width=1, size=100, rnd=random.Random(3))
    S.update(st)
    segs = []
    frames = [{}]
    def val(v):
        if isinstance(v, tuple):
            if v[0] == 'random': return S['rnd'].randint(val(v[1]), val(v[2]))
            if v[0] == 'size': return S['size']
            if v[0] == 'param': return frames[-1][v[1]]
            if v[0] == 'add': return val(v[1]) + val(v[2])
            if v[0] == 'sub': return val(v[1]) - val(v[2])
            if v[0] == 'mul': return val(v[1]) * val(v[2])
            if v[0] == 'div': return val(v[1]) / val(v[2])
            if v[0] == 'x': return S['x']
            if v[0] == 'y': return S['y']
        return v
    def goto(nx, ny):
        if S['down']:
            segs.append((S['x'], S['y'], nx, ny, hsv_hex(S['color'], S['sat'], S['bri']), S['width']))
        S['x'], S['y'] = nx, ny
    def ex(bs):
        for b in bs:
            op, a = b[0], b[1:]
            if op == 'clear': segs.clear()
            elif op == 'pendown': S['down'] = True; goto(S['x'], S['y'])
            elif op == 'penup': S['down'] = False
            elif op == 'gotoxy': goto(val(a[0]), val(a[1]))
            elif op == 'point': S['dir'] = val(a[0])
            elif op == 'turnleft': S['dir'] -= val(a[0])
            elif op == 'turnright': S['dir'] += val(a[0])
            elif op == 'move':
                d = val(a[0]); r = math.radians(90 - S['dir'])
                goto(S['x'] + d * math.cos(r), S['y'] + d * math.sin(r))
            elif op == 'repeat':
                for _ in range(int(val(a[0]))): ex(a[1])
            elif op == 'call':
                names, body = PROCS[a[0]]
                frames.append({n: val(v) for n, v in zip(names, a[1])})
                ex(body); frames.pop()
            elif op == 'changex': goto(S['x'] + val(a[0]), S['y'])
            elif op == 'changey': goto(S['x'], S['y'] + val(a[0]))
            elif op == 'setx': goto(val(a[0]), S['y'])
            elif op == 'sety': goto(S['x'], val(a[0]))
            elif op == 'pencolor': S['color'], S['sat'], S['bri'] = hex_color(a[0])
            elif op == 'setparam' and a[0] == 'color': S['color'] = val(a[1])
            elif op == 'changeparam' and a[0] == 'color': S['color'] += val(a[1])
            elif op == 'pensize': S['width'] = val(a[0])
            elif op == 'changepensize': S['width'] += val(a[0])
            elif op == 'setsize': S['size'] = val(a[0])
            elif op == 'changesize': S['size'] += val(a[0])
    ex(script)
    return segs, S
