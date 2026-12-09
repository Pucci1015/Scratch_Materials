import json, os, subprocess
import paths
L = paths.LIBJSON; D = paths.ASSETS
SP = {s['name'].strip(): s for s in json.load(open(f'{L}/sprites.json'))}
BD = {b['name'].strip(): b for b in json.load(open(f'{L}/backdrops.json'))}
def fetch(md5ext):
    p = f'{D}/{md5ext}'
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        subprocess.run(['curl', '-sS', '-o', p, f'https://assets.scratch.mit.edu/internalapi/asset/{md5ext}/get/'], check=True)
    return open(p, 'rb').read()
# ペンで描く作品用：鉛筆の先をコスチュームの中心にする
CENTER = {'pencil-a': (1.5, 118.3), 'pencil-b': (1.3, 132.0)}
def sprite(name):
    s = SP[name]
    for c in s['costumes']:
        if c['name'] in CENTER: c['rotationCenterX'], c['rotationCenterY'] = CENTER[c['name']]
    for c in s['costumes'] + s['sounds']: fetch(c['md5ext'])
    return s
def backdrop(name):
    b = BD[name]; fetch(b['md5ext']); return b
SN = {x['name'].strip(): x for x in json.load(open(f'{L}/sounds.json'))}
CO = {x['name'].strip(): x for x in json.load(open(f'{L}/costumes.json'))}
def sound(name):
    x = SN[name]; fetch(x['md5ext']); return x
def costume(name):
    x = CO[name]; fetch(x['md5ext']); return x
