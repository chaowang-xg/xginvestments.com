"""Drives the built site the way a visitor would and prints what it finds. A line that ends in '<-- check' needs a look."""
import os, threading, http.server, functools, socketserver
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
from playwright.sync_api import sync_playwright
SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs'); OUT = '/tmp/xg-site-check/'; os.makedirs(OUT, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=SITE)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = f'http://127.0.0.1:{port}/'
FLAG = '  <-- check'
def ok(good): return 'OK' if good else 'WRONG' + FLAG
def to(pg, sel, gap=90):
    """Put an element just under the slim header, without the smooth scroll."""
    pg.evaluate('([s, g]) => scrollTo({ top: document.querySelector(s).getBoundingClientRect().top + scrollY - g, behavior: "instant" })', [sel, gap])

CAP = '() => [document.querySelector(".cap-label").textContent, document.querySelector(".cap-name").textContent, document.querySelector(".cap-line").textContent.slice(0,50), document.querySelector(".ocap-name").textContent, getComputedStyle(document.querySelector(".spoke")).opacity, document.querySelector(".spoke").style.transform, document.querySelectorAll(".mnode.is-lit").length, document.querySelectorAll(".mnode.is-hot").length]'
PHONE = '() => [document.querySelector(".ocap-name").textContent, document.querySelector(".oline-label").textContent, document.querySelector(".oline-line").textContent.slice(0, 44), document.querySelector(".gpanel.is-on").dataset.group, document.querySelectorAll(".onode.is-lit").length, document.querySelectorAll(".onode.is-hot").length]'
# nothing in the portfolio may move when the caption text changes: every lens and every industry, at each layout
TOPS = '() => [...document.querySelectorAll("#portfolio .tbtn, #portfolio .cap, #portfolio .map, #portfolio .orbit, #portfolio .oline-slot, #portfolio .otabs, #portfolio .ghead, #portfolio .gpanels, #portfolio .chip, #portfolio .ai-btn, #portfolio .note, #innobridge")].filter(e => e.getBoundingClientRect().width).map(e => Math.round(e.getBoundingClientRect().top + scrollY) + ":" + Math.round(e.getBoundingClientRect().height)).join(",")'
BAR = '() => { const b = document.querySelector("[data-topbar]"), h = document.querySelector("[data-header]"); return [b.classList.contains("is-on"), b.hasAttribute("inert"), h.hasAttribute("inert"), [...b.querySelectorAll("nav a[aria-current]")].map(a => a.textContent).join("+")]; }'

with sync_playwright() as p:
    b = p.chromium.launch()

    # ---- desktop: the map, its lenses and the caption
    c = b.new_context(viewport={'width': 1280, 'height': 900}); pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
    print('start', pg.evaluate(CAP))
    # hero: the plates drift with the pointer, nodes near it brighten, a click sends a pulse through the network
    pg.mouse.move(1000, 200); pg.wait_for_timeout(200)
    print('drift', pg.evaluate('() => [document.querySelector(".hero-art").style.getPropertyValue("--px"), getComputedStyle(document.querySelector(".art-wide .drift")).transform]'))
    hub = pg.evaluate('() => { const r = [...document.querySelectorAll(".hero-art .art")].find(s => s.getBoundingClientRect().width).querySelector("[data-n=F]").getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }')
    pg.wait_for_timeout(2600)   # let the opening pulse finish
    pg.mouse.move(hub[0] + 40, hub[1] - 30); pg.wait_for_timeout(300)
    near = pg.evaluate('() => document.querySelectorAll("[data-n].is-near").length')
    pg.mouse.click(hub[0] - 80, hub[1] + 50); pg.wait_for_timeout(150)
    pulse = pg.evaluate('() => document.getAnimations().filter(a => !a.animationName && a.playState == "running").length')
    print('hero network: near', near, 'pulse', pulse, ok(near > 0 and pulse > 0))
    to(pg, '#portfolio .map'); pg.wait_for_timeout(1300)   # the map draws itself in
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
    # slim header: on once the page header is gone, one menu at a time takes the keyboard, the current section is marked
    bar = pg.evaluate(BAR); print('slim header in portfolio', bar, ok(bar == [True, False, True, 'Portfolio']))
    pg.keyboard.press('Shift+Tab'); pg.keyboard.press('Shift+Tab'); pg.focus('.tbtn[data-lens="public"]'); pg.keyboard.press('Shift+Tab'); pg.wait_for_timeout(200)
    back = pg.evaluate('() => [!!document.activeElement.closest("[data-topbar]"), document.activeElement.textContent, Math.round(scrollY) > 1000]')
    print('shift+tab from the map lands on', back, ok(back == [True, 'InnoBridge', True]))
    # compass: the needle follows the pointer over the cards and swings home when it leaves
    to(pg, '.cards', 160); pg.wait_for_timeout(3200)
    NEEDLE = '() => { const n = document.querySelector("[data-needle]"); return [n.classList.contains("is-led"), n.style.transform, getComputedStyle(n).transform]; }'
    box = pg.evaluate('() => { const r = document.querySelector(".cards").getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }')
    pg.mouse.move(box[0] + 60, box[1] + 60); pg.wait_for_timeout(500); led = pg.evaluate(NEEDLE)
    pg.mouse.move(box[0] + box[2] / 2, box[1] - 110); pg.wait_for_timeout(1700); home = pg.evaluate(NEEDLE)
    print('compass led', led[:2], 'home', home, ok(led[0] and led[1].startswith('rotate(') and home == [False, '', 'none']))
    pg.evaluate('scrollTo({ top: 0, behavior: "instant" })'); pg.wait_for_timeout(400)
    bar = pg.evaluate(BAR); print('slim header at the top', bar[:3], ok(bar[:3] == [False, True, False]))
    print('errors desk', errs, FLAG if errs else ''); c.close()

    # ---- desktop: the map tours itself once, and nothing moves while it does
    c = b.new_context(viewport={'width': 1280, 'height': 900}); pg = c.new_page(); pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
    to(pg, '#portfolio .map'); pg.wait_for_timeout(1400); seen = {pg.evaluate(TOPS)}; names = []
    for _ in range(11):
        pg.wait_for_timeout(700); names.append(pg.evaluate('() => document.querySelector(".cap-name").textContent')); seen.add(pg.evaluate(TOPS))
    stops = list(dict.fromkeys(names))
    live = pg.evaluate('() => [...document.querySelectorAll("#portfolio [aria-live]")].map(e => e.getAttribute("aria-live")).join(",")')
    print('tour', stops, ok(len(stops) >= 5 and stops[-1] == 'Public equities' and len(seen) == 1 and 'off' not in live))
    pg.evaluate('scrollTo({ top: 0, behavior: "instant" })'); pg.wait_for_timeout(300); to(pg, '#portfolio .map'); pg.wait_for_timeout(2600)
    print('tour runs once', ok(pg.evaluate('() => document.querySelectorAll("#portfolio .is-hot").length') == 0)); c.close()

    # ---- phone with touch: tabs, industries, the AI stack and the markers on the map
    c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2); pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
    to(pg, '#portfolio .orbit', 64); pg.wait_for_timeout(1200)
    pg.tap('.ghead[data-lens="private"]'); pg.wait_for_timeout(300); s = pg.evaluate(PHONE); print('tap private', s, ok(s[0] == 'Private equity' and s[3] == 'private'))
    pg.tap('.chip[data-id="vet"]'); pg.wait_for_timeout(400); s = pg.evaluate(PHONE); print('tap vet', s, ok(s[0] == 'Veterinary care' and s[1] == 'Private equity' and s[5] == 1))
    pg.tap('.ghead[data-lens="vc"]'); pg.wait_for_timeout(300); s = pg.evaluate(PHONE); print('tap vc', s, pg.evaluate('() => document.querySelector(".oring.is-edge").dataset.t'), ok(s[3] == 'vc' and s[5] == 0))
    pg.tap('.pf-narrow .ai-btn'); pg.wait_for_timeout(300); s = pg.evaluate(PHONE)
    view = pg.evaluate('() => { const v = e => { const r = e.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; }; return [v(document.querySelector(".orbit")), v(document.querySelector(".pf-narrow .ai-btn")), [...document.querySelectorAll(".chip.is-lit")].filter(c => getComputedStyle(c).visibility == "visible" && v(c)).length]; }')
    print('tap ai', s, 'map, button and lit industries on screen', view, ok(s[0] == 'The AI stack' and view[0] and view[1] and view[2] >= 3))
    pg.screenshot(path=OUT + 'i-phone-orbit.png')
    pg.locator('.onode[data-id="vet"]').tap(force=True); pg.wait_for_timeout(300); s = pg.evaluate(PHONE); print('tap a marker of another group', s, ok(s[0] == 'Veterinary care' and s[3] == 'private'))
    # the turning rings must not widen the page
    pg.wait_for_timeout(5000); wide = pg.evaluate('() => [document.documentElement.scrollWidth, innerWidth]'); print('page width after the rings turn', wide, ok(wide == [390, 390]))
    bar = pg.evaluate(BAR); print('slim header on the phone', bar, ok(bar[0] and bar[3] == 'Portfolio'))
    # a tap on the compass card swings the needle
    to(pg, '.card-2', 80); pg.wait_for_timeout(3200); pg.tap('.card-2 h3'); pg.wait_for_timeout(120)
    led = pg.evaluate('() => document.querySelector("[data-needle]").classList.contains("is-led")'); pg.wait_for_timeout(2300)
    print('compass on touch', ok(led and not pg.evaluate('() => document.querySelector("[data-needle]").classList.contains("is-led")')))
    print('drift phone', pg.evaluate('() => document.querySelector(".hero-art").style.getPropertyValue("--px")'))
    print('errors phone', errs, FLAG if errs else ''); c.close()

    # ---- steady: with motion at rest, walk every lens and every industry at each layout and compare positions
    for w in (951, 1024, 1100, 1280, 1920):
        c = b.new_context(viewport={'width': w, 'height': 900}, reduced_motion='reduce'); pg = c.new_page(); pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
        seen = set()
        for lens in ('public', 'private', 'vc', 'ai'):
            pg.click('.pf-wide .ai-btn' if lens == 'ai' else f'.tbtn[data-lens="{lens}"]'); pg.wait_for_timeout(60); seen.add(pg.evaluate(TOPS))
        for iid in pg.evaluate('() => [...document.querySelectorAll(".mnode")].map(n => n.dataset.id)'):
            pg.focus(f'.mnode[data-id="{iid}"]'); pg.wait_for_timeout(40); seen.add(pg.evaluate(TOPS))
        print('steady desk', w, 'cap', pg.evaluate('() => Math.round(document.querySelector(".cap").getBoundingClientRect().height)'), 'OK' if len(seen) == 1 else f'MOVES ({len(seen)} layouts){FLAG}')
        c.close()
    for w in (320, 360, 390, 430, 600, 669, 820):
        c = b.new_context(viewport={'width': w, 'height': 844}, has_touch=True, is_mobile=True, reduced_motion='reduce'); pg = c.new_page(); pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
        seen = set(); fit = []
        for lens in ('public', 'private', 'vc'):
            pg.tap(f'.ghead[data-lens="{lens}"]'); pg.wait_for_timeout(60); seen.add(pg.evaluate(TOPS))
            for iid in pg.evaluate('(t) => [...document.querySelectorAll(`.chip[data-t="${t}"]`)].map(n => n.dataset.id)', lens):
                pg.tap(f'.chip[data-id="{iid}"]'); pg.wait_for_timeout(40); seen.add(pg.evaluate(TOPS))
                # the text in the middle of the orbit must stay inside the innermost ring
                fit.append(pg.evaluate('() => { const o = document.querySelector(".ocap").getBoundingClientRect(); const ys = [...document.querySelectorAll(".ocap > *")].map(e => e.getBoundingClientRect()).filter(r => r.width); return Math.round(Math.max(...ys.map(r => r.bottom)) - Math.min(...ys.map(r => r.top))) / Math.round(o.height); }'))
        pg.tap('.pf-narrow .ai-btn'); pg.wait_for_timeout(60); seen.add(pg.evaluate(TOPS))
        for iid in pg.evaluate('() => [...document.querySelectorAll(".onode")].map(n => n.dataset.id)'):
            pg.locator(f'.onode[data-id="{iid}"]').tap(force=True); pg.wait_for_timeout(40); seen.add(pg.evaluate(TOPS))
        head = pg.evaluate('() => new Set([...document.querySelectorAll("header nav a")].map(a => Math.round(a.getBoundingClientRect().top))).size')
        print('steady phone', w, 'OK' if len(seen) == 1 else f'MOVES ({len(seen)} layouts){FLAG}', 'orbit text fill', round(max(fit), 2), '' if max(fit) <= 1.12 else FLAG, 'menu lines', head, '' if head == 1 else FLAG)
        c.close()

    # ---- the opening sentence must be on the first screen of a short laptop
    for w, h in ((1366, 650), (1280, 720), (1536, 730), (1440, 790), (1920, 950)):
        c = b.new_context(viewport={'width': w, 'height': h}); pg = c.new_page(); pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
        bottom = pg.evaluate('() => Math.round(document.querySelector(".hero-sub").getBoundingClientRect().bottom)')
        print('first screen', f'{w}x{h}', 'sentence ends at', bottom, ok(bottom <= h)); c.close()

    # ---- no JS: everything is readable, the phone shows all three groups, nothing waits to be revealed
    for name, w, h, mob in (('desk', 1280, 900, False), ('phone', 390, 844, True)):
        c = b.new_context(viewport={'width': w, 'height': h}, java_script_enabled=False, has_touch=mob, is_mobile=mob); pg = c.new_page(); pg.goto(URL, wait_until='networkidle')
        pg.locator('#portfolio').scroll_into_view_if_needed(); pg.wait_for_timeout(300); pg.screenshot(path=OUT + ('i-nojs.png' if name == 'desk' else 'i-nojs-phone.png'), full_page=mob)
        c.close()
    c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True); pg = c.new_page()
    pg.route('**/main.js*', lambda r: r.abort()); pg.goto(URL, wait_until='networkidle')   # the same page when the script never arrives
    plain = pg.evaluate('() => [[...document.querySelectorAll(".chip")].filter(c => getComputedStyle(c).visibility == "visible").length, document.querySelectorAll(".chip").length, [...document.querySelectorAll("[data-reveal]")].filter(e => getComputedStyle(e).opacity != "1").length, getComputedStyle(document.querySelector(".otabs")).display, getComputedStyle(document.querySelector("[data-topbar]")).visibility]')
    print('no script', plain, ok(plain[0] == plain[1] and plain[2] == 0 and plain[3] == 'none' and plain[4] == 'hidden')); c.close()

    # ---- reduced motion: nothing animates, nothing is held back, the map does not tour
    c = b.new_context(viewport={'width': 1280, 'height': 900}, reduced_motion='reduce'); pg = c.new_page(); pg.goto(URL, wait_until='networkidle')
    print('reduced', pg.evaluate('() => [getComputedStyle(document.querySelector(".net-flow")).animationName, getComputedStyle(document.querySelector(".float")).animationName, getComputedStyle(document.querySelector(".hand")).animationName]'))
    to(pg, '#portfolio .map'); pg.wait_for_timeout(3000)
    calm = pg.evaluate('() => [document.documentElement.classList.contains("js-motion"), [...document.querySelectorAll("[data-reveal]")].filter(e => getComputedStyle(e).opacity != "1").length, document.querySelectorAll("#portfolio .is-hot").length, document.getAnimations().filter(a => !a.animationName && a.playState == "running").length]')
    print('reduced: motion class, held back, tour, pulses', calm, ok(calm == [False, 0, 0, 0]))
    c.close()

    # ---- 404
    c = b.new_context(viewport={'width': 1280, 'height': 700}); pg = c.new_page(); pg.goto(URL + '404.html', wait_until='networkidle'); pg.screenshot(path=OUT + 'i-404.png'); c.close()
    b.close()
srv.shutdown()
tot = 0
for root, _, fs in os.walk(SITE):
    for f in fs: tot += os.path.getsize(os.path.join(root, f))
print('site bytes', tot)
