"""Drives the built site the way a visitor would and prints what it finds. A line that ends in '<-- check' needs a look."""
import os, re, threading, http.server, functools, socketserver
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
# the thesis picture: its caption, and everything in the band that must stay put when the caption changes
LCAP = '() => [document.querySelector(".lcap-label").textContent, document.querySelector(".lcap-name").textContent, document.querySelector(".lcap-line").textContent.slice(0, 44)]'
LTOPS = '() => [...document.querySelectorAll("#thesis .statement, #thesis .layers-pic, #thesis .lkey, #thesis .lcap, #thesis .lcap-slot, #thesis .llink, #thesis .thesis-cols p, #approach")].map(e => Math.round(e.getBoundingClientRect().top + scrollY) + ":" + Math.round(e.getBoundingClientRect().height)).join(",")'
LREST = ['Pick a layer', 'The AI stack']
# which parts of the picture are lit: the picked plate or ring, the posts on either side of it, and the lines to the ring for the top plate
LLIT = '() => [[...document.querySelectorAll("[data-mark].is-on")].map(m => m.getAttribute("data-mark")).join("+"), [...document.querySelectorAll(".lgap.is-live")].map(g => g.dataset.gap).join("+"), document.querySelector(".lring").classList.contains("is-near")]'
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
    # going back with the keyboard: from the map to the control before it on the page, and from the first control on the page
    # to the slim bar, not to the page header out of sight at the top
    pg.keyboard.press('Shift+Tab'); pg.keyboard.press('Shift+Tab'); pg.focus('.tbtn[data-lens="public"]'); pg.keyboard.press('Shift+Tab'); pg.wait_for_timeout(200)
    back = pg.evaluate('() => document.activeElement.textContent')
    print('shift+tab from the map lands on', back, ok(back == 'See the AI stack in our portfolio'))
    pg.focus('[data-layer]'); pg.wait_for_timeout(600); pg.keyboard.press('Shift+Tab'); pg.wait_for_timeout(300)
    back = pg.evaluate('() => [!!document.activeElement.closest("[data-topbar]"), document.activeElement.textContent, Math.round(scrollY) > 600]')
    print('shift+tab from the first control on the page lands on', back, ok(back == [True, 'InnoBridge', True]))
    to(pg, '#portfolio .map'); pg.wait_for_timeout(300)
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

    # ---- thesis picture on the desktop: it builds itself, answers the pointer and the keyboard, and its link opens the map
    c = b.new_context(viewport={'width': 1280, 'height': 900}); pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
    early = pg.evaluate('() => [document.querySelector(".layers-pic").classList.contains("is-in"), getComputedStyle(document.querySelector(".plate")).opacity]')
    to(pg, '.layers-pic', 200); pg.wait_for_timeout(2300)
    built = pg.evaluate('() => [document.querySelector(".layers-pic").classList.contains("is-in"), [...document.querySelectorAll(".plate, .lring, .lrow, .lgap, .lkey")].filter(e => getComputedStyle(e).opacity != "1").length]')
    print('layers build', early, built, ok(early == [False, '0'] and built == [True, 0]))
    s = pg.evaluate(LCAP); print('layers at rest', s, ok(s[:2] == LREST))
    pg.hover('[data-layer="chips"]'); pg.wait_for_timeout(300); s = pg.evaluate(LCAP); lit = pg.evaluate(LLIT)
    print('layers hover chips', s, lit, ok(s[:2] == ['Those who build it', 'Chips'] and lit == ['chips', '0+1', False]))
    pg.hover('[data-layer="apps"]'); pg.wait_for_timeout(300); lit = pg.evaluate(LLIT)
    print('layers hover the top layer: one gap and the lines to the ring', lit, ok(lit == ['apps', '3', True]))
    pg.mouse.move(900, 300); pg.wait_for_timeout(200); s = pg.evaluate(LCAP); lit = pg.evaluate(LLIT); print('layers pointer away', ok(s[:2] == LREST and lit == ['', '', False]))
    pg.click('[data-layer="energy"]'); pg.wait_for_timeout(250)
    pulse = pg.evaluate('() => document.querySelector(".layers-pic").getAnimations({ subtree: true }).filter(a => !a.animationName && a.playState == "running").length')
    pg.mouse.move(900, 300); pg.wait_for_timeout(200); s = pg.evaluate(LCAP); lit = pg.evaluate(LLIT)
    print('layers click energy', s, lit, 'pulse', pulse, ok(s[1] == 'Energy' and lit == ['energy', '0', False] and pulse > 4 and pg.get_attribute('[data-layer="energy"]', 'aria-pressed') == 'true'))
    pg.keyboard.press('Shift+Tab'); pg.wait_for_timeout(150); s = pg.evaluate(LCAP); print('layers keyboard: one row up', s[1], ok(s[1] == 'Chips'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150); s = pg.evaluate(LCAP); print('layers escape', ok(s[:2] == LREST))
    pg.keyboard.press('Enter'); pg.wait_for_timeout(150); pg.mouse.move(900, 300)
    pg.click('[data-layers-link]'); pg.wait_for_timeout(1200)
    MAP = '() => [location.hash, document.querySelector(".cap-name").textContent, document.querySelector(".pf-wide .ai-btn").getAttribute("aria-pressed"), document.querySelectorAll(".mnode.is-lit").length, document.querySelectorAll(".mnode.is-hot").length, Math.abs(Math.round(document.querySelector("#portfolio").getBoundingClientRect().top)) < 120]'
    there = pg.evaluate(MAP)
    print('layers link with chips picked: the AI stack view, no industry singled out', there, ok(there == ['#portfolio', 'The AI stack', 'true', 5, 0, True]))
    pg.click('.pf-wide .ai-btn'); pg.wait_for_timeout(200)   # view off again
    to(pg, '.layers-pic', 200); pg.wait_for_timeout(200); pg.click('[data-layer="ring"]'); pg.wait_for_timeout(200); s = pg.evaluate(LCAP); lit = pg.evaluate(LLIT)
    pulse = pg.evaluate('() => document.querySelector(".layers-pic").getAnimations({ subtree: true }).filter(a => !a.animationName && a.playState == "running").length')
    pg.click('[data-layers-link]'); pg.wait_for_timeout(1200); there = pg.evaluate(MAP)
    print('layers ring, then link', s[1], lit, 'pulse', pulse, there, ok(s[1] == 'Every industry' and lit == ['ring', '', False] and pulse > 4 and there == ['#portfolio', 'The AI stack', 'true', 5, 0, True]))
    print('errors layers', errs, FLAG if errs else ''); c.close()

    # ---- thesis picture on a phone: taps pick and unpick, the rows are big enough for a finger, the names stay on screen
    c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True); pg = c.new_page(); pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
    to(pg, '.layers-pic', 70); pg.wait_for_timeout(2300)
    pg.tap('[data-layer="infra"]'); pg.wait_for_timeout(300); s1 = pg.evaluate(LCAP)
    pg.tap('[data-layer="infra"]'); pg.wait_for_timeout(300); s2 = pg.evaluate(LCAP)
    pg.tap('[data-layer="ring"]'); pg.wait_for_timeout(300); s3 = pg.evaluate(LCAP)
    rows = pg.evaluate('() => Math.round(Math.min(...[...document.querySelectorAll(".lrow")].map(r => r.getBoundingClientRect().height)))')
    pg.screenshot(path=OUT + 'i-phone-layers.png')
    print('layers taps', s1[1], '|', s2[1], '|', s3[1], 'smallest row', rows, ok(s1[1] == 'Infrastructure' and s2[:2] == LREST and s3[1] == 'Every industry' and rows >= 40))
    pg.tap('[data-layers-link]'); pg.wait_for_timeout(1500)
    there = pg.evaluate('() => [document.querySelector(".oline-label").textContent, document.querySelector(".pf-narrow .ai-btn").getAttribute("aria-pressed")]')
    print('layers link on the phone: the AI stack view', there, ok(there == ['A lens', 'true'])); c.close()

    # ---- thesis picture, steady: at every layout, picking each row in turn moves nothing in the band or below it
    for w in (320, 360, 390, 430, 600, 669, 820, 951, 1024, 1100, 1280, 1920):
        mob = w < 900
        c = b.new_context(viewport={'width': w, 'height': 900}, has_touch=mob, is_mobile=mob, reduced_motion='reduce'); pg = c.new_page(); pg.goto(URL, wait_until='networkidle'); pg.evaluate('document.fonts.ready')
        seen = {pg.evaluate(LTOPS)}
        for key in pg.evaluate('() => [...document.querySelectorAll("[data-layer]")].map(r => r.dataset.layer)'):
            pg.click(f'[data-layer="{key}"]'); pg.wait_for_timeout(40); seen.add(pg.evaluate(LTOPS))
        fit = pg.evaluate('() => { const pic = document.querySelector(".layers-pic").getBoundingClientRect(); const names = [...document.querySelectorAll(".lname")].map(n => n.getBoundingClientRect()); return [Math.round(Math.max(...names.map(n => n.right))), innerWidth, Math.round(pic.width), Math.round(document.querySelector("#thesis").getBoundingClientRect().height)]; }')
        print('steady layers', w, 'OK' if len(seen) == 1 else f'MOVES ({len(seen)} layouts){FLAG}', 'names end at', fit[0], 'of', fit[1], '' if fit[0] <= fit[1] - 8 else FLAG, 'picture', fit[2], 'band', fit[3])
        c.close()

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
    print('no script', plain, ok(plain[0] == plain[1] and plain[2] == 0 and plain[3] == 'none' and plain[4] == 'hidden'))
    # the thesis picture is all there, and its caption does not ask for a pick that cannot happen
    still = pg.evaluate('() => [document.querySelector(".lcap-label").textContent, [...document.querySelectorAll(".plate, .lring, .lrow, .lgap, .lkey")].filter(e => getComputedStyle(e).opacity != "1").length, document.querySelector("[data-layers-link]").getAttribute("href")]')
    print('no script, layers', still, ok(still == ['Built in layers', 0, '#portfolio']))
    FOOT = '() => document.querySelector(".foot-legal p:last-child").textContent'
    built = pg.evaluate(FOOT); c.close()

    # ---- the footer year follows the calendar, and never goes back behind the year the page was built in
    years = [built]
    for when in ('2031-07-01T12:00:00', '2019-07-01T12:00:00'):
        c = b.new_context(viewport={'width': 1280, 'height': 900}); pg = c.new_page(); pg.clock.set_fixed_time(when); pg.goto(URL, wait_until='networkidle')
        years.append(pg.evaluate(FOOT)); c.close()
    print('footer year: no script, a visit in 2031, a clock set to 2019', years, ok(bool(re.fullmatch(r'© 20\d\d XG Investments LLC', built)) and years == [built, '© 2031 XG Investments LLC', built]))

    # ---- reduced motion: nothing animates, nothing is held back, the map does not tour
    c = b.new_context(viewport={'width': 1280, 'height': 900}, reduced_motion='reduce'); pg = c.new_page(); pg.goto(URL, wait_until='networkidle')
    print('reduced', pg.evaluate('() => [getComputedStyle(document.querySelector(".net-flow")).animationName, getComputedStyle(document.querySelector(".float")).animationName, getComputedStyle(document.querySelector(".hand")).animationName]'))
    to(pg, '#portfolio .map'); pg.wait_for_timeout(3000)
    calm = pg.evaluate('() => [document.documentElement.classList.contains("js-motion"), [...document.querySelectorAll("[data-reveal]")].filter(e => getComputedStyle(e).opacity != "1").length, document.querySelectorAll("#portfolio .is-hot").length, document.getAnimations().filter(a => !a.animationName && a.playState == "running").length]')
    print('reduced: motion class, held back, tour, pulses', calm, ok(calm == [False, 0, 0, 0]))
    to(pg, '.layers-pic', 200); pg.click('[data-layer="energy"]'); pg.wait_for_timeout(300)
    calm = pg.evaluate('() => [document.querySelector(".layers-pic").getAnimations({ subtree: true }).length, [...document.querySelectorAll(".plate, .lring, .lrow, .lgap, .lkey")].filter(e => getComputedStyle(e).opacity != "1").length, document.querySelector(".lcap-name").textContent]')
    print('reduced, layers: animations, held back, pick still works', calm, ok(calm == [0, 0, 'Energy']))
    c.close()

    # ---- 404
    c = b.new_context(viewport={'width': 1280, 'height': 700}); pg = c.new_page(); pg.goto(URL + '404.html', wait_until='networkidle'); pg.screenshot(path=OUT + 'i-404.png'); c.close()
    b.close()
srv.shutdown()
tot = 0
for root, _, fs in os.walk(SITE):
    for f in fs: tot += os.path.getsize(os.path.join(root, f))
print('site bytes', tot)
