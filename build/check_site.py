"""Renders the built site at many widths, light and dark, and reports layout problems."""
import json, os, sys, threading, http.server, functools, socketserver
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
from playwright.sync_api import sync_playwright

SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs')
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/xg-site-check'
os.makedirs(OUT, exist_ok=True)
WIDTHS = [int(w) for w in (sys.argv[2].split(',') if len(sys.argv) > 2 else '320,382,390,430,600,669,820,951,1024,1100,1280,1440,1920'.split(','))]
SCHEMES = (sys.argv[3].split(',') if len(sys.argv) > 3 else ['light', 'dark'])

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=SITE))
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{port}/'

PROBE = r'''() => {
  const vw = document.documentElement.clientWidth;
  const out = { vw, sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight, over: [] };
  const fonts = [...document.fonts].map(f => f.family + ':' + f.style + ':' + f.status);
  out.fonts = fonts;
  for (const el of document.querySelectorAll('body *')) {
    if (el.closest('.wordmark-wrap, .hero-art, svg')) continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || getComputedStyle(el).visibility === 'hidden' || getComputedStyle(el).opacity === '0') continue;
    if (r.right > vw + 0.5 || r.left < -0.5) out.over.push([el.tagName + '.' + (el.className.baseVal ?? el.className), Math.round(r.left), Math.round(r.right)]);
  }
  out.over = out.over.slice(0, 12);
  const h1 = [...document.querySelectorAll('h1 .ln')].map(s => Math.round(s.getBoundingClientRect().height / parseFloat(getComputedStyle(s).lineHeight)));
  out.h1lines = h1;
  return out;
}'''

WALK = r'''async () => {
  let widest = 0;
  for (let y = 0; y < document.documentElement.scrollHeight; y += 600) {
    scrollTo({ top: y, behavior: 'instant' });
    await new Promise(r => setTimeout(r, 180));
    widest = Math.max(widest, document.documentElement.scrollWidth);
  }
  scrollTo({ top: 0, behavior: 'instant' });
  return widest;
}'''

report = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for scheme in SCHEMES:
        for w in WIDTHS:
            ctx = b.new_context(viewport={'width': w, 'height': 900}, color_scheme=scheme, device_scale_factor=1)
            pg = ctx.new_page(); errs = []
            pg.on('console', lambda m, errs=errs: m.type == 'error' and errs.append(m.text))
            pg.on('pageerror', lambda e, errs=errs: errs.append('uncaught: ' + str(e)))
            pg.on('requestfailed', lambda r, errs=errs: errs.append('failed: ' + r.url))
            pg.goto(URL, wait_until='networkidle')
            pg.evaluate('document.fonts.ready')
            # walk down the page so that every block arrives, noting the widest the page gets on the way, then come back up
            widest = pg.evaluate(WALK)
            pg.dispatch_event('#portfolio', 'pointerdown')   # the map's tour would otherwise light an industry in the picture
            pg.wait_for_timeout(1600)
            info = pg.evaluate(PROBE); info['errors'] = errs; info['sw'] = max(info['sw'], widest)
            pg.screenshot(path=f'{OUT}/{scheme}-{w}.png', full_page=True)
            report[f'{scheme}-{w}'] = info
            ctx.close()
    b.close()
srv.shutdown()
for k, v in report.items():
    flag = '' if (v['sw'] <= v['vw'] and not v['over'] and not v['errors'] and v['h1lines'] in ([1, 1, 1],)) else '  <-- check'
    print(k, 'sw', v['sw'], 'vw', v['vw'], 'h', v['sh'], 'h1', v['h1lines'], 'over', v['over'][:4], 'err', v['errors'][:3], flag)
print('fonts', report[next(iter(report))]['fonts'])
