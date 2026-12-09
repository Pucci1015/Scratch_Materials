"""教材を作り直すコマンド。

使い方（Scratch_Materials フォルダで）:
  python3 _tools/build.py 11            ユニット11を全部（HTML・sb3・画像・PDF）作り直す
  python3 _tools/build.py 11 12         複数ユニット
  python3 _tools/build.py all           全ユニット
  python3 _tools/build.py 11 --no-pdf   PDFは作らない（確認だけしたいとき）
  python3 _tools/build.py 11 --no-images
ユニットを新しく足したときは、前のユニットも作り直す（「次へ」ボタンのため）。
"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths
from units import UNITS

args = [a for a in sys.argv[1:] if not a.startswith('--')]
opts = {a for a in sys.argv[1:] if a.startswith('--')}
if not args:
    sys.exit(__doc__)
nums = sorted(UNITS, key=int) if args == ['all'] else args

def pdf(html):
    out = html[:-5] + '.pdf'
    subprocess.run([paths.chrome(), '--headless=new', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                    '--virtual-time-budget=8000', f'--print-to-pdf={out}', paths.file_url(html)],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out

for n in nums:
    mod, udir, title, _ = UNITS[n]
    print(f'== {title}')
    subprocess.run([sys.executable, os.path.join(HERE, 'gen.py'), n], check=True)
    U = os.path.join(paths.ROOT, udir)
    if '--no-images' not in opts:
        subprocess.run([sys.executable, os.path.join(HERE, 'images2.py'), os.path.join(U, 'images')],
                       check=True, env={**os.environ, 'CONTENT': mod})
    if '--no-pdf' not in opts:
        htmls = [os.path.join(U, d, f) for d in ('student', 'teacher') for f in sorted(os.listdir(os.path.join(U, d))) if f.endswith('.html')]
        with ThreadPoolExecutor(4) as ex:
            for o in ex.map(pdf, htmls):
                print('  pdf', os.path.relpath(o, paths.ROOT))
