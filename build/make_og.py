import os, sys, threading, http.server, functools, socketserver
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_site
from playwright.sync_api import sync_playwright
SITE = build_site.OUT
html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><link rel="stylesheet" href="styles.css">
<style>
html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#f4efe8;color-scheme:light}}
.og{{position:relative;width:1200px;height:630px;padding:56px 64px;box-sizing:border-box}}
.og .brand{{font-size:22px;gap:14px}} .og .brand img{{width:34px;height:34px}}
.og h1 .ln{{display:block}} .og h1{{font-family:var(--serif);font-weight:400;color:#1f2a24;font-size:80px;line-height:82px;letter-spacing:-0.015em;margin-top:64px;position:relative;z-index:1}}
.og h1 em{{color:#566b5a}} .og .label{{margin-top:44px;font-size:15px}}
.og .art-box{{position:absolute;right:64px;top:36px;width:410px}}
.og .art-wide{{display:block}}
</style></head><body><div class="og">
<p class="brand"><img src="assets/xg-symbol.svg" alt=""><span>XG Investments</span></p>
<h1><span class="ln">Generational growth,</span><span class="ln">across sectors,</span><span class="ln">through the <em>AI shift.</em></span></h1>
<p class="label">A private evergreen fund · Boston</p>
<div class="art-box">{build_site.art('wide')}</div>
</div></body></html>'''
open(SITE + 'og.html', 'w').write(html)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=SITE)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1200, 'height': 630}, reduced_motion='reduce')
    pg.goto(f'http://127.0.0.1:{port}/og.html', wait_until='networkidle'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'og-image.png')); b.close()
srv.shutdown(); os.remove(SITE + 'og.html'); print('og ok')
