import os, threading, http.server, functools, socketserver, json
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
from playwright.sync_api import sync_playwright
SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs'); OUT = '/tmp/xg-site-check/'; os.makedirs(OUT, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=SITE)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = f'http://127.0.0.1:{port}/'
CAP = '() => [document.querySelector(".cap-label").textContent, document.querySelector(".cap-name").textContent, document.querySelector(".cap-line").textContent.slice(0,50), document.querySelector(".ocap-name").textContent, getComputedStyle(document.querySelector(".spoke")).opacity, document.querySelector(".spoke").style.transform, document.querySelectorAll(".mnode.is-lit").length, document.querySelectorAll(".mnode.is-hot").length]'
with sync_playwright() as p:
    b = p.chromium.launch()
    # desktop
    c = b.new_context(viewport={'width': 1280, 'height': 900}); pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
    print('start', pg.evaluate(CAP))
    pg.locator('#portfolio .map').scroll_into_view_if_needed()
    pg.hover('.mnode[data-id="space"]'); pg.wait_for_timeout(400); print('hover space', pg.evaluate(CAP))
    pg.screenshot(path=OUT + 'i-desk-hover.png')
    pg.mouse.move(5, 5); pg.wait_for_timeout(300); print('leave', pg.evaluate(CAP))
    pg.click('.tbtn[data-lens="private"]'); pg.wait_for_timeout(300); print('private', pg.evaluate(CAP))
    pg.hover('.mnode[data-id="vet"]'); pg.wait_for_timeout(400); print('hover vet', pg.evaluate(CAP))
    pg.mouse.move(5, 5); pg.click('.pf-wide .ai-btn'); pg.wait_for_timeout(400); print('ai', pg.evaluate(CAP), pg.get_attribute('.pf-wide .ai-btn', 'aria-pressed'))
    pg.screenshot(path=OUT + 'i-desk-ai.png')
    pg.click('.pf-wide .ai-btn'); pg.wait_for_timeout(200); print('ai off', pg.evaluate(CAP))
    pg.keyboard.press('Tab')
    pg.focus('.mnode[data-id="robot"]'); pg.wait_for_timeout(200); print('focus robot', pg.evaluate(CAP))
    # hero drift
    pg.evaluate('window.scrollTo(0,0)'); pg.mouse.move(1000, 200); pg.wait_for_timeout(200)
    print('drift', pg.evaluate('() => [document.querySelector(".hero-art").style.getPropertyValue("--px"), getComputedStyle(document.querySelector(".art-wide .drift")).transform]'))
    print('errors desk', errs); c.close()
    # phone with touch
    c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2); pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
    pg.locator('.chip[data-id="vet"]').scroll_into_view_if_needed(); pg.tap('.chip[data-id="vet"]'); pg.wait_for_timeout(400)
    print('tap vet', pg.evaluate('() => [document.querySelector(".ocap-name").textContent, document.querySelector(\'[data-detail="private"]\').textContent, document.querySelector(\'.chip[data-id="vet"]\').className]'))
    pg.tap('.ghead[data-lens="vc"]'); pg.wait_for_timeout(300)
    print('tap vc', pg.evaluate('() => [document.querySelector(".ocap-name").textContent, document.querySelectorAll(".onode.is-lit").length, document.querySelectorAll(".oring.is-edge")[0].dataset.t]'))
    pg.locator('.orbit').scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    pg.screenshot(path=OUT + 'i-phone-orbit.png')
    print('drift phone', pg.evaluate('() => document.querySelector(".hero-art").style.getPropertyValue("--px")'))
    print('errors phone', errs); c.close()
    # nothing in the portfolio may move when the caption text changes: every lens and every industry, at each layout
    TOPS = '() => [...document.querySelectorAll("#portfolio .tbtn, #portfolio .cap, #portfolio .map, #portfolio .ghead, #portfolio .chip, #portfolio .ai-btn, #portfolio .note, #innobridge")].filter(e => e.getBoundingClientRect().width).map(e => Math.round(e.getBoundingClientRect().top + scrollY) + ":" + Math.round(e.getBoundingClientRect().height)).join(",")'
    for w in (951, 1024, 1100, 1280, 1920):
        c = b.new_context(viewport={'width': w, 'height': 900}); pg = c.new_page(); pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
        seen = set()
        for lens in ('public', 'private', 'vc', 'ai'):
            pg.click('.pf-wide .ai-btn' if lens == 'ai' else f'.tbtn[data-lens="{lens}"]'); pg.wait_for_timeout(60); seen.add(pg.evaluate(TOPS))
        for iid in pg.evaluate('() => [...document.querySelectorAll(".mnode")].map(n => n.dataset.id)'):
            pg.focus(f'.mnode[data-id="{iid}"]'); pg.wait_for_timeout(40); seen.add(pg.evaluate(TOPS))
        print('steady desk', w, 'cap', pg.evaluate('() => Math.round(document.querySelector(".cap").getBoundingClientRect().height)'), 'OK' if len(seen) == 1 else f'MOVES ({len(seen)} layouts)  <-- check')
        c.close()
    for w in (320, 390, 430, 600, 669, 820):
        c = b.new_context(viewport={'width': w, 'height': 844}, has_touch=True, is_mobile=True); pg = c.new_page(); pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
        seen = set(); fit = []
        for lens in ('public', 'private', 'vc'):
            pg.tap(f'.ghead[data-lens="{lens}"]'); pg.wait_for_timeout(60); seen.add(pg.evaluate(TOPS))
        pg.tap('.pf-narrow .ai-btn'); pg.wait_for_timeout(60); seen.add(pg.evaluate(TOPS))
        for iid in pg.evaluate('() => [...document.querySelectorAll(".chip")].map(n => n.dataset.id)'):
            pg.tap(f'.chip[data-id="{iid}"]'); pg.wait_for_timeout(40); seen.add(pg.evaluate(TOPS))
            # the text in the middle of the orbit must stay inside the innermost ring
            fit.append(pg.evaluate('() => { const o = document.querySelector(".ocap").getBoundingClientRect(); const ys = [...document.querySelectorAll(".ocap > *")].map(e => e.getBoundingClientRect()); return Math.round(Math.max(...ys.map(r => r.bottom)) - Math.min(...ys.map(r => r.top))) / Math.round(o.height); }'))
        print('steady phone', w, 'OK' if len(seen) == 1 else f'MOVES ({len(seen)} layouts)  <-- check', 'orbit text fill', round(max(fit), 2), '' if max(fit) <= 1.12 else ' <-- check')
        c.close()
    # no JS
    c = b.new_context(viewport={'width': 1280, 'height': 900}, java_script_enabled=False); pg = c.new_page(); pg.goto(URL, wait_until='networkidle')
    pg.locator('#portfolio').scroll_into_view_if_needed(); pg.wait_for_timeout(300); pg.screenshot(path=OUT + 'i-nojs.png')
    c.close()
    # reduced motion
    c = b.new_context(viewport={'width': 1280, 'height': 900}, reduced_motion='reduce'); pg = c.new_page(); pg.goto(URL, wait_until='networkidle')
    print('reduced', pg.evaluate('() => [getComputedStyle(document.querySelector(".net-flow")).animationName, getComputedStyle(document.querySelector(".float")).animationName]'))
    c.close()
    # 404
    c = b.new_context(viewport={'width': 1280, 'height': 700}); pg = c.new_page(); pg.goto(URL + '404.html', wait_until='networkidle'); pg.screenshot(path=OUT + 'i-404.png'); c.close()
    b.close()
srv.shutdown()
tot = 0
for root, _, fs in os.walk(SITE):
    for f in fs: tot += os.path.getsize(os.path.join(root, f))
print('site bytes', tot)
