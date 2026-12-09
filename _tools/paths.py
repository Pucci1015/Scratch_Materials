# 場所の設定。ほかのパソコンでもそのまま動くように、このファイルの場所から決める。
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))           # _tools フォルダ
ROOT = os.environ.get('SCRATCH_ROOT', os.path.dirname(HERE)) # 教材フォルダ（Scratch_Materials）
LIBJSON = os.path.join(HERE, 'libraries')                     # Scratch標準素材の一覧（scratch-gui の libraries/*.json）
SVG = os.path.join(HERE, 'svg')                               # 自作素材（sozai/ に配る元）
CACHE = os.environ.get('SCRATCH_CACHE', os.path.join(HERE, '.cache'))
ASSETS = os.path.join(CACHE, 'assets')                        # 標準素材のダウンロード置き場
TMP = os.path.join(CACHE, 'tmp')
COMMON = os.path.join(ROOT, 'common')
FONT = os.path.join(COMMON, 'fonts', 'biz-udpgothic-japanese-700-normal.woff2')
for d in (ASSETS, TMP):
    os.makedirs(d, exist_ok=True)

def chrome():
    """Google Chrome（または Chromium）の実行ファイルを探す。"""
    c = os.environ.get('CHROME')
    if c: return c
    for p in ('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              r'C:\Program Files\Google\Chrome\Application\chrome.exe',
              r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'):
        if os.path.exists(p): return p
    for n in ('google-chrome', 'chromium', 'chromium-browser', 'chrome'):
        if shutil.which(n): return shutil.which(n)
    sys.exit('Google Chrome が見つかりません。環境変数 CHROME に場所を入れてください。')

def file_url(p):
    from pathlib import Path
    return Path(p).resolve().as_uri()
