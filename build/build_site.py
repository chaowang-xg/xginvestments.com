"""Builds the live XG Investments site into ../site from the approved design (canvas v1796659953)."""
import datetime, json, math, os, re, shutil, html

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'docs') + '/'
FONT_SRC = os.path.join(HERE, 'vendor', 'fonts') + '/'
LOGO_SRC = os.path.join(HERE, 'vendor', 'xg-symbol.svg')
SITE_URL = 'https://www.xginvestments.com/'
VERSION = '7'
# The footer is built with this year. main.js moves it forward to the visitor's calendar year, so it needs no edit each January.
YEAR = datetime.date.today().year
# Turn on once the domain's DNS points at GitHub Pages; until then the site is checked at chaowang-xg.github.io/xginvestments.com/
PUBLISH_CNAME = True

# ---------------------------------------------------------------- data
TYPES = {
    'public': dict(name='Public equities',
                   line='Businesses we own directly and hold for years, with index funds and gold as ballast.',
                   mini='Businesses we own directly and hold for years.', off=-90, R=240, r=255),
    'private': dict(name='Private equity', line='Property and established businesses in the everyday economy, backed alongside managers we know well.',
                    mini='Everyday businesses, alongside managers we know well.', off=-15, R=165, r=185),
    'vc': dict(name='Venture capital', line='Early positions in young technology companies, given the time they need to grow.',
               mini='Early positions in young companies.', off=-90, R=90, r=115),
}
ITEMS = [
    ('semis', 'public', True, 'Semiconductors', 'The chips behind AI and the foundries that make them.'),
    ('cloud', 'public', True, 'Cloud and platforms', 'The software and data centers that carry the computing.'),
    ('space', 'public', True, 'Space and connectivity', 'Launch and satellite networks.'),
    ('auto', 'public', True, 'Autonomy and robotics', 'Where AI becomes a physical product.'),
    ('power', 'public', True, 'Power and equipment', 'The machines and electricity the build-out runs on.'),
    ('brands', 'public', False, 'Consumer brands', 'Names people choose again and again.'),
    ('fin', 'public', False, 'Financial services', 'Insurance, brokerage and digital assets.'),
    ('health', 'public', False, 'Health care', 'Coverage and care at national scale.'),
    ('travel', 'public', False, 'Travel and hospitality', 'Airlines and hotels.'),
    ('other', 'public', False, 'Other assets', 'Index funds, gold and other broad holdings.'),
    ('re', 'private', False, 'Real estate', 'Apartment communities and residential property.'),
    ('cpg', 'private', False, 'Consumer products', 'An established food brand with room to grow.'),
    ('vet', 'private', False, 'Veterinary care', 'A clinic network built through acquisition.'),
    ('rest', 'private', False, 'Restaurants', 'Franchise operators at scale.'),
    ('bio', 'vc', False, 'Agricultural technology', 'Biology that helps farms grow more with less.'),
    ('aisw', 'vc', False, 'AI software', 'Software that shrinks AI models to run on small devices.'),
    ('detect', 'vc', False, 'Detection technology', 'Tools that find hazardous contamination on site.'),
    ('robot', 'vc', False, 'Robotics', 'Collaborative robots for the factory floor, and robot kits that teach children to code.'),
]
# The AI stack as the thesis picture draws it, bottom first: (id, name beside its plate, what the layer is and what it hands to the next).
LAYERS = [
    ('energy', 'Energy', 'The machines and electricity the build-out runs on. Every layer above starts here.'),
    ('chips', 'Chips', 'The chips behind AI and the foundries that make them. They turn power into computing.'),
    ('infra', 'Infrastructure', 'The data centers and networks that carry the computing. They turn chips and power into capacity.'),
    ('models', 'Models', 'The AI models themselves, trained and run on that capacity. Applications are built on them.'),
    ('apps', 'Applications', 'The software and machines that put the models to work. This is where every industry meets AI.'),
]
STACK = ('The AI stack', 'Each layer runs on the one below. What every industry spends on AI flows back down through all five.')
FLOWS = ('Supply moves up', 'Money flows down')       # the two things that pass between neighbouring layers
STACK_LINK = 'See the AI stack in our portfolio'
# the portfolio map's AI stack view: the public industries flagged in ITEMS
AI_LENS = ('A lens', 'The AI stack', 'Power, chips, cloud, space and autonomy: where our portfolio meets the build.')
# the thesis, kept here so that the picture can quote it word for word
THESIS_BUILD = ('Artificial intelligence is becoming infrastructure, built in layers from energy and chips up to models and applications. '
                'Each layer takes enormous capital and decades to mature, and we expect each to produce a handful of businesses the world cannot route around.')
assert all(w in [n.lower() for _, n, _ in LAYERS] for w in ('energy', 'chips', 'models', 'applications')), 'the thesis sentence names layers the picture must have'
THESIS_SPREAD = 'As AI works its way through every industry, the companies that use it best should pull ahead.'
THESIS_BOTH = f'The gains are unlikely to stop with the builders. {THESIS_SPREAD} So we invest in both: those who build it and the businesses it makes stronger.'
e = html.escape
# GitHub Pages sends no custom headers, so the policy also rides in the page (frame-ancestors only works as a header)
CSP = "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; font-src 'self'; base-uri 'none'; form-action 'none'"

def by_type(t):
    return [i for i in ITEMS if i[1] == t]

def pct(v):
    return f'{v:.3f}'.rstrip('0').rstrip('.') + '%'

# ---------------------------------------------------------------- hero art (SVG, scales with its box)
NODES = {'A': (60, 70, 10, 'n1'), 'B': (150, 40, 6, 'n2'), 'C': (250, 80, 13, 'n1'), 'D': (330, 50, 5, 'n3'),
         'E': (96, 164, 12, 'n2'), 'F': (200, 172, 20, 'n0'), 'G': (312, 170, 9, 'n1'), 'H': (66, 262, 7, 'n3'),
         'I': (168, 290, 11, 'n1'), 'J': (284, 272, 8, 'n2'), 'K': (350, 304, 5, 'n1'), 'M': (118, 104, 5, 'n3'),
         'O': (296, 118, 6, 'n2'), 'P': (232, 236, 5, 'n3'), 'Q': (20, 176, 5, 'n1')}
LINKS = ['AB', 'BC', 'CD', 'AE', 'EF', 'BF', 'CF', 'FG', 'CG', 'EH', 'FI', 'HI', 'IJ', 'FJ', 'GJ', 'JK', 'DG', 'AM', 'MF', 'CO', 'OG', 'FP', 'PJ', 'QE', 'QH']

def network():
    s = []
    for a, b in LINKS:
        x1, y1, _, _ = NODES[a]; x2, y2, _, _ = NODES[b]
        s.append(f'<line class="net-base" data-l="{a}{b}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
    for i, (a, b) in enumerate(LINKS):
        x1, y1, _, _ = NODES[a]; x2, y2, _, _ = NODES[b]
        s.append(f'<line class="net-flow" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" style="animation-delay:-{(i * 0.7) % 6:.1f}s"/>')
    s.append('<circle class="spin net-ring1" cx="200" cy="172" r="46"/>')
    s.append('<circle class="spin net-ring2" cx="200" cy="172" r="68"/>')
    s.append('<circle class="pulse net-halo" cx="200" cy="172" r="32" style="animation-delay:-2.5s"/>')
    for i, (k, (x, y, r, c)) in enumerate(NODES.items()):
        s.append(f'<circle class="pulse {c}" data-n="{k}" cx="{x}" cy="{y}" r="{r}" style="animation-delay:-{(i * 0.9) % 5:.1f}s"/>')
    return ''.join(s)

def art(kind):
    """kind 'wide' = desktop geometry (520 x 710); 'tall' = phone geometry (520 x 600)."""
    W = kind == 'wide'
    vb = '0 0 520 710' if W else '0 0 520 600'
    # (cls, x, y, w, h, drift k, float duration, float delay)
    plates = [
        ('p-d', 0, 500 if W else 370, 210, 210 if W else 230, -12, 11, 2),
        ('p-e', 66, 356 if W else 26, 340, 340 if W else 500, -34, 13, 5),
        ('p-a', 40, 330 if W else 0, 340, 340 if W else 500, 16, 9, 0),
        ('p-b', 380, 0, 140, 200 if W else 170, -26, 10, 4),
        ('p-c', 420, 330 if W else 210, 100, 380 if W else 390, 38, 12, 7),
        ('p-f', 338, 628 if W else 468, 82, 82, 56, 8, 3),
    ]
    cid = f'clip-{kind}'
    out = [f'<svg class="art art-{kind}" viewBox="{vb}" role="presentation" focusable="false">']
    for cls, x, y, w, h, k, dur, delay in plates:
        out.append(f'<g class="drift" style="--k:{k}"><g class="float" style="--dur:{dur}s;--delay:-{delay}s">')
        if cls == 'p-a':
            nx, ny, sc = (18, 34, 0.8) if W else (8, 96, 0.85)
            out.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>')
            out.append(f'<rect class="p-a" x="{x}" y="{y}" width="{w}" height="{h}"/>')
            out.append(f'<g clip-path="url(#{cid})"><g class="drift" style="--k:-12"><g transform="translate({x + nx} {y + ny}) scale({sc})">{network()}</g></g></g>')
        else:
            out.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}"/>')
        out.append('</g></g>')
    out.append('</svg>')
    return ''.join(out)

# ---------------------------------------------------------------- thesis: the layers picture
def layers():
    """The thesis as a picture: one plate per layer of the AI stack, set down bottom first, and above them a ring of dots for
    every industry that uses it. Posts join neighbouring plates: supply climbs the left ones, money comes down the right ones.
    Every row is a button; its caption says what the layer is and what it hands to the next."""
    n = len(LAYERS)
    CX, A, B, T, P = 114, 94, 28, 11, 44          # plate: center x, half width, half height, thickness; P = distance between plates
    RX, RY, RING_Y, DOTS = 108, 30, 42, 10        # the ring above the stack
    IN = 9                                        # the posts stand this far in from a plate's left and right corners
    top_y = RING_Y + RY + 26 + B                  # center of the top plate's upper face
    ys = [top_y + (n - 1 - i) * P for i in range(n)]   # index 0 is the bottom plate
    H = ys[0] + B + T + 9
    f = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
    art = [f'<svg class="layers-art" viewBox="0 0 340 {H}" aria-hidden="true" focusable="false">']
    # posts first, so the plates cover their ends and a plate can lift without coming loose
    rise = IN * B / A                             # how far the plate's edge has climbed or dropped at the post
    xl, xr = CX - A + IN, CX + A - IN
    for g in range(n - 1):                        # gap g lies between plate g and plate g + 1
        lo, up = ys[g], ys[g + 1]
        mid = (up + T + rise + lo - rise) / 2
        art.append(f'<g class="lgap" data-gap="{g}" style="--g:{g}">'
                   f'<path class="lpost lp-up" d="M{xl} {up + 6}V{lo + 6}"/><path class="lchev lp-up" d="M{xl - 4.5} {f(mid + 2.5)}l4.5 -5l4.5 5"/>'
                   f'<path class="lpost lp-dn" d="M{xr} {up + 6}V{lo + 6}"/><path class="lchev lp-dn" d="M{xr - 4.5} {f(mid - 2.5)}l4.5 5l4.5 -5"/></g>')
    for i, (iid, _, _) in enumerate(LAYERS):
        y = ys[i]
        art.append(f'<g class="plate" data-mark="{iid}" style="--i:{i}">'
                   f'<path class="pside-l" d="M{CX - A} {y}L{CX} {y + B}V{y + B + T}L{CX - A} {y + T}Z"/>'
                   f'<path class="pside-r" d="M{CX} {y + B}L{CX + A} {y}V{y + T}L{CX} {y + B + T}Z"/>'
                   f'<path class="ptop" d="M{CX - A} {y}L{CX} {y - B}L{CX + A} {y}L{CX} {y + B}Z"/>'
                   f'<path class="ptick" d="M{CX + A + 5} {f(y + T / 2)}h9"/></g>')
    dots = [(CX + RX * math.cos(math.radians((j + 0.5) * 360 / DOTS)), RING_Y + RY * math.sin(math.radians((j + 0.5) * 360 / DOTS))) for j in range(DOTS)]
    fan = lambda cls: ''.join(f'<path class="{cls}" style="--j:{j}" d="M{CX} {ys[-1]}L{f(x)} {f(y)}"/>' for j, (x, y) in enumerate(dots))
    art.append('<g class="lring" data-mark="ring">')
    art.append(fan('lfan') + fan('lpay'))         # the same lines twice: one set lights for supply going up, one for money coming down
    art.append(f'<ellipse class="lorbit" cx="{CX}" cy="{RING_Y}" rx="{RX}" ry="{RY}"/>')
    art.append(''.join(f'<circle class="ldot ld-{j % 3}" style="--j:{j}" cx="{f(x)}" cy="{f(y)}" r="4.5"/>' for j, (x, y) in enumerate(dots)))
    art.append('</g></svg>')

    rest = ('Built in layers',) + STACK          # as the page arrives; main.js changes the label to the hint below
    hint = 'Pick a layer'
    ring = ('The businesses it makes stronger', 'Every industry', THESIS_SPREAD + ' What they spend flows back down the stack.')
    caps = [rest, (hint,) + STACK, ring]
    ly = lambda key, height: f';--ly:{pct(RING_Y / height * 100)}' if key == 'ring' else ''   # the ring's name sits beside the ring
    row = lambda key, cls, top, height, label, cap, i: (
        f'<button type="button" class="lrow {cls}" data-layer="{key}" data-label="{e(cap[0])}" data-name="{e(cap[1])}" data-line="{e(cap[2])}" '
        f'style="top:{pct(top / H * 100)};height:{pct(height / H * 100)};--i:{i}{ly(key, height)}" aria-pressed="false"><span class="lname">{e(label)}</span></button>')
    ring_h = ys[-1] + T / 2 - P / 2
    rows = [row('ring', 'lrow-ring', 0, ring_h, 'Every industry', ring, n)]
    for i in range(n - 1, -1, -1):               # top plate first, as the eye reads the picture
        iid, name, line = LAYERS[i]
        cap = ('Those who build it', name, line)
        caps.append(cap)
        rows.append(row(iid, 'lrow-plate', ys[i] + T / 2 - P / 2, P, name, cap, i))
    # hidden copies of every caption share the live one's grid cell, so the caption is always as tall as the tallest and nothing moves
    sizers = ''.join(f'<div class="lcap-size" aria-hidden="true"><div class="lcap-head"><p class="label">{e(a)}</p><p class="lcap-name">{e(b)}</p></div><p class="lcap-line">{e(c)}</p></div>' for a, b, c in caps)
    arrow = lambda d: f'<svg class="lkey-i" viewBox="0 0 12 14" aria-hidden="true" focusable="false"><path d="{d}"/></svg>'
    key = ('<ul class="lkey">'
           f'<li class="lkey-up">{arrow("M6 13V2M2 6l4 -4l4 4")}{e(FLOWS[0])}</li>'
           f'<li class="lkey-dn">{arrow("M6 1v11M2 8l4 4l4 -4")}{e(FLOWS[1])}</li></ul>')
    pic = (f'<div class="layers-fig"><div class="layers-pic" data-build role="group" aria-label="{e(STACK[0])}, layer by layer">{"".join(art)}{"".join(rows)}</div>'
           f'{key}</div>')
    cap = ('<div class="lcap" data-reveal style="--d:2">'
           f'<div class="lcap-slot"><div class="lcap-live" aria-live="polite"><div class="lcap-head"><p class="label lcap-label" data-hint="{hint}">{rest[0]}</p><p class="lcap-name">{e(rest[1])}</p></div><p class="lcap-line">{e(rest[2])}</p></div>{sizers}</div>'
           f'<a class="llink" href="#portfolio" data-layers-link>{e(STACK_LINK)}</a>'
           '</div>')
    return pic + '\n' + cap

# ---------------------------------------------------------------- card icons
def icon(kind):
    a = 'class="ic"'
    if kind == 'time':
        body = (''.join(f'<circle class="ic ring" style="--i:{i}" cx="80" cy="70" r="{r}"/>' for i, r in enumerate((22, 40, 58)))
                + '<line class="ic" x1="80" y1="70" x2="80" y2="12"/><line class="ic hand" x1="80" y1="70" x2="121" y2="111"/>')
    elif kind == 'compass':
        body = (f'<circle {a} cx="80" cy="70" r="58"/>'
                + ''.join(f'<line {a} x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>' for x1, y1, x2, y2 in ((80, 12, 80, 21), (138, 70, 129, 70), (80, 128, 80, 119), (22, 70, 31, 70)))
                + f'<g class="needle" data-needle><path {a} d="M103 30.2 L87.8 74.5 L57 109.8 L72.2 65.5 Z"/><line {a} x1="72.2" y1="65.5" x2="87.8" y2="74.5"/></g>')
    else:
        body = ('<circle class="ic c-a" cx="60" cy="70" r="54"/><circle class="ic dashed c-b" cx="100" cy="70" r="54"/>'
                '<line class="ic seam" x1="80" y1="19.8" x2="80" y2="120.2"/>'
                + ''.join(f'<circle class="ic seam" cx="80" cy="{y}" r="3.5"/>' for y in (19.8, 120.2))
                + '<circle class="ic ic-solid seam" cx="80" cy="70" r="8"/>')
    return f'<svg class="icon icon-{kind}" width="160" height="140" viewBox="0 0 160 140" aria-hidden="true" focusable="false">{body}</svg>'

# ---------------------------------------------------------------- portfolio: desktop map
def desk_map():
    out = ['<div class="map" data-map>',
           '<div class="map-face" aria-hidden="true"></div>',
           '<svg class="map-orbs" viewBox="0 0 760 620" aria-hidden="true" focusable="false">']
    for t, dur, rev in (('public', 160, False), ('private', 120, True), ('vc', 90, False)):
        R = TYPES[t]['R']
        edge = ' is-edge' if t == 'public' else ''
        out.append(f'<circle class="orb-base" pathLength="1" cx="380" cy="310" r="{R}"/>'
                   f'<circle class="orb-edge spin{edge}" data-t="{t}" cx="380" cy="310" r="{R}" style="animation-duration:{dur}s{";animation-direction:reverse" if rev else ""}"/>')
    out.append('</svg>')
    out.append('<div class="spoke" aria-hidden="true"></div>')
    out.append('<div class="hub" aria-hidden="true">XG</div>')
    for t in ('public', 'private', 'vc'):
        lst = by_type(t); T = TYPES[t]
        for k, (iid, _, ai, name, line) in enumerate(lst):
            deg = T['off'] + 360 / len(lst) * k
            a = math.radians(deg); c, s = math.cos(a), math.sin(a)
            side = 'right' if c > 0.3 else ('left' if c < -0.3 else ('top' if s < 0 else 'bottom'))
            mx, my = 380 + T['R'] * c, 310 + T['R'] * s
            lit = ' is-lit' if t == 'public' else ''
            out.append(f'<button type="button" class="mnode t-{t}{lit}" data-id="{iid}" data-t="{t}"{" data-ai" if ai else ""} data-deg="{round(deg)}" '
                       f'style="left:{pct(mx / 7.6)};top:{pct(my / 6.2)};--i:{k}" aria-label="{e(name)}">'
                       f'<span class="dot" aria-hidden="true"></span><span class="mlabel at-{side}" aria-hidden="true">{e(name)}</span></button>')
    out.append('</div>')
    return '\n'.join(out)

# ---------------------------------------------------------------- portfolio: phone orbit
def orbit():
    out = ['<div class="orbit" data-orbit>', '<div class="orbit-face" aria-hidden="true"></div>']
    for t, dur, rev in (('public', 180, False), ('private', 140, True), ('vc', 100, False)):
        T = TYPES[t]; r = T['r']; lst = by_type(t)
        edge = ' is-edge' if t == 'public' else ''
        out.append(f'<div class="oring spin-slow{edge}" data-t="{t}" style="left:{pct((280 - r) / 5.6)};top:{pct((280 - r) / 5.6)};width:{pct(2 * r / 5.6)};height:{pct(2 * r / 5.6)};animation-duration:{dur}s{";animation-direction:reverse" if rev else ""}">')
        for k, (iid, _, ai, name, line) in enumerate(lst):
            a = math.radians(T['off'] + 360 / len(lst) * k)
            lit = ' is-lit' if t == 'public' else ''
            out.append(f'<button type="button" class="onode t-{t}{lit}" data-id="{iid}" data-t="{t}"{" data-ai" if ai else ""} '
                       f'style="left:{pct(50 + 50 * math.cos(a))};top:{pct(50 + 50 * math.sin(a))};--i:{k}" aria-label="{e(name)}"><span class="dot" aria-hidden="true"></span></button>')
        out.append('</div>')
    T = TYPES['public']
    out.append(f'<div class="ocap" aria-live="polite"><p class="ocap-label">Asset type</p><p class="ocap-name">{T["name"]}</p><p class="ocap-mini">{e(T["mini"])}</p></div>')
    out.append('</div>')
    return '\n'.join(out)

def orbit_line():
    """Phones: the label and line sit under the map, where they can be read. Hidden copies of every text keep the height fixed."""
    T = TYPES['public']
    caps = [('Asset type', TYPES[t]['line']) for t in ('public', 'private', 'vc')]
    caps.append((AI_LENS[0], AI_LENS[2]))
    caps += [(TYPES[t]['name'], line) for _, t, _, _, line in ITEMS]
    sizers = ''.join(f'<div class="oline-size" aria-hidden="true"><p class="label ols-label">{e(a)}</p><p class="ols-line">{e(b)}</p></div>' for a, b in caps)
    return (f'<div class="oline-slot"><div class="oline" aria-live="polite"><p class="label oline-label">Asset type</p><p class="oline-line">{e(T["line"])}</p></div>{sizers}</div>')

def lens_tabs():
    """Phones: the three groups and the AI stack as one block of four choices under the map."""
    out = ['<div class="otabs">']
    for t in ('public', 'private', 'vc'):
        T = TYPES[t]
        out.append(f'<button type="button" class="ghead t-{t}{" is-active" if t == "public" else ""}" data-lens="{t}" data-name="{e(T["name"])}" data-line="{e(T["line"])}" data-mini="{e(T["mini"])}" aria-pressed="{"true" if t == "public" else "false"}"><span class="gdot" aria-hidden="true"></span><span>{T["name"]}</span></button>')
    out.append(f'<button type="button" class="ai-btn" data-label="{AI_LENS[0]}" data-name="{AI_LENS[1]}" data-line="{e(AI_LENS[2])}" aria-pressed="false">Show the AI stack</button>')
    out.append('</div>')
    return '\n'.join(out)

def group_panels():
    """One panel of industries per group. With the script running they share one cell, so the block is as tall as the fullest group
    and nothing below it moves. Without it the three panels stack, each under its own name."""
    out = ['<div class="gpanels">']
    for t in ('public', 'private', 'vc'):
        out.append(f'<div class="gpanel{" is-on" if t == "public" else ""}" data-group="{t}"><p class="label gpanel-name">{TYPES[t]["name"]}</p><div class="chips">')
        for iid, _, ai, name, line in by_type(t):
            out.append(f'<button type="button" class="chip{" is-lit" if t == "public" else ""}" data-id="{iid}" data-t="{t}"{" data-ai" if ai else ""} data-line="{e(line)}" aria-pressed="false">{e(name)}</button>')
        out.append('</div></div>')
    out.append('</div>')
    return '\n'.join(out)

def cap_sizers():
    """Hidden copies of every caption the box can show. They share its grid cell, so its height never changes."""
    caps = [('Asset type', TYPES[t]['name'], TYPES[t]['line']) for t in ('public', 'private', 'vc')]
    caps.append(AI_LENS)
    caps += [(TYPES[t]['name'], name, line) for _, t, _, name, line in ITEMS]
    return ''.join(f'<div class="cap-size" aria-hidden="true"><p class="label cs-label">{e(a)}</p><p class="cs-name">{e(b)}</p><p class="cs-line">{e(c)}</p></div>' for a, b, c in caps)

def panel():
    T = TYPES['public']
    btns = ''.join(f'<button type="button" class="tbtn t-{t}{" is-active" if t == "public" else ""}" data-lens="{t}" aria-pressed="{"true" if t == "public" else "false"}"><span class="gdot" aria-hidden="true"></span><span>{TYPES[t]["name"]}</span></button>' for t in ('public', 'private', 'vc'))
    return ('<div class="panel">'
            f'<div class="panel-btns">{btns}<div class="ai-row"><button type="button" class="ai-btn" aria-pressed="false">Show the AI stack</button></div></div>'
            f'<div class="cap"><div class="cap-live" aria-live="polite"><p class="label cap-label">Asset type</p><p class="cap-name">{T["name"]}</p><p class="cap-line">{e(T["line"])}</p></div>{cap_sizers()}</div>'
            '</div>')

# ---------------------------------------------------------------- InnoBridge circles
def venn_circle(cls, name, line, dashed, dur, delay):
    ring = '<circle class="vring spin-slow" cx="50" cy="50" r="49.6"/>' if dashed else '<circle class="vring" cx="50" cy="50" r="49.6"/>'
    return (f'<div class="vc {cls}"><div class="float" style="--dur:{dur}s;--delay:-{delay}s">'
            f'<div class="vfill"></div><svg viewBox="0 0 100 100" aria-hidden="true" focusable="false">{ring}</svg>'
            f'<div class="vtext"><h3>{e(name)}</h3><p>{e(line)}</p></div></div></div>')

# ---------------------------------------------------------------- page
def page():
    T = TYPES['public']
    cards = [
        ('card-1', 'time', 'Time is our edge.', 'No fund life, no redemptions and no one asking for an exit. We can wait years for the right price, then hold for decades and let compounding do its work.'),
        ('card-2', 'compass', 'Value is our compass.', 'Markets reward attention in the short run and substance in the long run. We look for businesses that do something hard in a way others cannot easily copy, and try to pay a price that leaves room to be wrong.'),
        ('card-3', 'duo', 'Research is our craft.', 'AI helps us read more widely, test our assumptions and find patterns faster. People bring context, skepticism and the willingness to wait when an answer is not yet clear. Our research is built on both.'),
    ]
    cards_html = '\n'.join(f'<article class="card {c}" data-reveal style="--d:{i}">{icon(k)}<div class="card-text"><h3>{t}</h3><p>{e(b)}</p></div></article>' for i, (c, k, t, b) in enumerate(cards))
    desc = ('XG Investments is a private evergreen fund in Boston. We invest our own capital, hold without a deadline and pair human judgment with AI in our research.')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>XG Investments · A private evergreen fund</title>
<meta name="description" content="{e(desc)}">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f4efe8">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#121613">
<link rel="canonical" href="{SITE_URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="XG Investments">
<meta property="og:title" content="XG Investments">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:image" content="{SITE_URL}assets/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="preload" href="fonts/instrument-serif-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/instrument-serif-latin-400-italic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="styles.css?v={VERSION}">
<script src="main.js?v={VERSION}" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>

<div class="topbar" data-topbar inert>
<div class="topbar-in">
<a class="brand" href="#top" aria-label="XG Investments, back to top"><img src="assets/xg-symbol.svg" width="24" height="24" alt=""><span>XG Investments</span></a>
<nav aria-label="Sections, quick bar"><i class="topbar-pill" aria-hidden="true"></i><a href="#thesis">Thesis</a><a href="#approach">Approach</a><a href="#portfolio">Portfolio</a><a href="#innobridge">InnoBridge</a></nav>
<div class="topbar-line" aria-hidden="true"></div>
</div>
</div>

<header class="site-header wrap" id="top" data-header>
<a class="brand" href="#top"><img src="assets/xg-symbol.svg" width="28" height="28" alt=""><span>XG Investments</span></a>
<nav aria-label="Sections"><a href="#thesis">Thesis</a><a href="#approach">Approach</a><a href="#portfolio">Portfolio</a><a href="#innobridge">InnoBridge</a></nav>
</header>

<main id="main">

<section class="hero wrap" aria-labelledby="hero-title" data-hero>
<div class="hero-head">
<p class="label">A private evergreen fund</p>
<h1 id="hero-title"><span class="ln">Patient capital</span> <span class="ln">for the age of</span> <span class="ln"><em>intelligence.</em></span></h1>
</div>
<p class="hero-sub">XG Investments is a private evergreen fund. We invest our own capital, hold without a deadline and pair human judgment with AI in our research.</p>
<div class="hero-art" aria-hidden="true">
{art('wide')}
{art('tall')}
</div>
</section>

<section class="thesis" id="thesis" aria-labelledby="thesis-title">
<div class="wrap">
<h2 class="label" id="thesis-title" data-reveal>Our thesis</h2>
<p class="statement" data-reveal style="--d:1">Once in a generation, the foundations of the economy are rebuilt. We believe this is <em>one of those times.</em></p>
<div class="thesis-body" data-layers>
{layers()}
<div class="thesis-cols">
<p data-reveal style="--d:2">{e(THESIS_BUILD)}</p>
<p data-reveal style="--d:3">{e(THESIS_BOTH)}</p>
</div>
</div>
</div>
</section>

<section class="approach wrap section" id="approach" aria-labelledby="approach-title">
<div class="sec-head" data-reveal><p class="label">How we invest</p><h2 id="approach-title">Three things we hold to.</h2></div>
<div class="cards">
{cards_html}
</div>
</section>

<section class="portfolio wrap section" id="portfolio" aria-labelledby="portfolio-title">
<div class="sec-head" data-reveal><p class="label">Portfolio</p><h2 id="portfolio-title">What we own.</h2>
<p class="intro">Public equities, private equity and venture capital. We care less about what an asset is called than about whether it will last. <span class="hint-wide">Pick a group, then move over the map.</span><span class="hint-narrow">Pick a group or tap an industry.</span></p></div>
<div class="pf-wide" data-reveal>
{panel()}
{desk_map()}
</div>
<div class="pf-narrow" data-reveal>
{orbit()}
{orbit_line()}
{lens_tabs()}
{group_panels()}
</div>
<p class="note">Shown for information only. Includes current and earlier investments. Holdings change without notice, and nothing here is a recommendation.</p>
</section>

<section class="innobridge" id="innobridge" aria-labelledby="ibb-title">
<div class="wrap">
<div class="sec-head" data-reveal><p class="label">InnoBridge</p><h2 id="ibb-title">Where the research happens.</h2></div>
<div class="ibb-body">
<div class="ibb-text" data-reveal>
<p class="ibb-intro">InnoBridge Boston is the research and consulting hub of XG Investments, and home to its human and AI research. It studies industries and markets in depth and develops the methods we invest by.</p>
<p class="ibb-sub">InnoBridge Boston LLC is a wholly owned subsidiary of XG Investments.</p>
</div>
<div class="venn" data-reveal>
{venn_circle('vc-1', 'Industries', 'How AI is reshaping each sector.', False, 11, 0)}
{venn_circle('vc-2', 'Markets', 'Cycles, valuations and where capital is moving.', False, 13, 4)}
{venn_circle('vc-3', 'Research system', 'The human and AI methods we invest by.', True, 12, 7)}
<div class="venn-hub" aria-hidden="true">XG</div>
</div>
</div>
<div class="roles" data-reveal>
<div class="role"><p class="label">Role</p><p>The in-house research and analysis team behind every investment we make.</p></div>
<!-- Writing: unhide this block (remove "hidden") once the first research note is posted. -->
<div class="role" hidden><p class="label">Writing</p><p>Research notes will be published here.</p></div>
</div>
</div>
</section>

</main>

<footer class="site-footer">
<div class="wrap">
<div class="foot-row" data-reveal>
<p class="foot-brand"><img src="assets/xg-symbol.svg" width="24" height="24" alt=""><span>XG Investments LLC</span></p>
<div class="foot-legal">
<p>XG Investments LLC is a private fund and takes no outside investors. Nothing on this site is an offer, a solicitation or investment advice.</p>
<p>© <span data-year>{YEAR}</span> XG Investments LLC</p>
</div>
</div>
</div>
<div class="wrap wordmark-wrap" aria-hidden="true"><p class="wordmark">XG Investments</p></div>
</footer>
</body>
</html>
'''

def not_found():
    return '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Page not found · XG Investments</title>
<meta name="robots" content="noindex">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/styles.css?v=''' + VERSION + '''">
</head>
<body>
<header class="site-header wrap">
<a class="brand" href="/"><img src="/assets/xg-symbol.svg" width="28" height="28" alt=""><span>XG Investments</span></a>
</header>
<main class="wrap nf">
<p class="label">Page not found</p>
<h1>This page does not exist.</h1>
<p><a href="/">Go to the home page</a></p>
</main>
</body>
</html>
'''

def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT + 'assets'); os.makedirs(OUT + 'fonts')
    open(OUT + 'index.html', 'w').write(page())
    open(OUT + '404.html', 'w').write(not_found())
    shutil.copy(os.path.join(HERE, 'styles.css'), OUT + 'styles.css')
    shutil.copy(os.path.join(HERE, 'main.js'), OUT + 'main.js')
    for st in ('normal', 'italic'):
        shutil.copy(FONT_SRC + f'instrument-serif-latin-400-{st}.woff2', OUT + f'fonts/instrument-serif-latin-400-{st}.woff2')
    shutil.copy(FONT_SRC + 'OFL.txt', OUT + 'fonts/OFL.txt')
    # logo: strip editor metadata, keep geometry and colors
    svg = open(LOGO_SRC).read()
    svg = re.sub(r'<\?xml.*?\?>|<!--.*?-->', '', svg, flags=re.S)
    svg = re.sub(r'<metadata.*?</metadata>|<defs[^>]*/>', '', svg, flags=re.S)
    svg = re.sub(r'\s(xmlns:(dc|cc|rdf|svg|inkscape)="[^"]*"|inkscape:[\w-]+="[^"]*"|id="[^"]*"|xml:space="[^"]*"|version="[^"]*")', '', svg)
    svg = re.sub(r'\s+', ' ', svg).strip()
    open(OUT + 'assets/xg-symbol.svg', 'w').write(svg)
    open(OUT + 'assets/favicon.svg', 'w').write(svg)
    import subprocess
    from PIL import Image
    subprocess.run(['rsvg-convert', '-w', '32', '-h', '32', OUT + 'assets/xg-symbol.svg', '-o', OUT + 'assets/favicon-32.png'], check=True)
    subprocess.run(['rsvg-convert', '-w', '132', '-h', '132', OUT + 'assets/xg-symbol.svg', '-o', '/tmp/xg-touch.png'], check=True)
    touch = Image.new('RGB', (180, 180), (244, 239, 232)); mark = Image.open('/tmp/xg-touch.png').convert('RGBA')
    touch.paste(mark, (24, 24), mark); touch.save(OUT + 'assets/apple-touch-icon.png', optimize=True)
    if os.path.exists(os.path.join(HERE, 'og-image.png')):
        shutil.copy(os.path.join(HERE, 'og-image.png'), OUT + 'assets/og-image.png')
    if PUBLISH_CNAME:
        open(OUT + 'CNAME', 'w').write('www.xginvestments.com\n')
    open(OUT + '.nojekyll', 'w').write('')
    open(OUT + 'robots.txt', 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n')
    open(OUT + 'sitemap.xml', 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n<url><loc>{SITE_URL}</loc></url>\n</urlset>\n')
    open(OUT + '_headers', 'w').write(
        '/*\n'
        f"  Content-Security-Policy: {CSP}; frame-ancestors 'none'\n"
        '  Referrer-Policy: strict-origin-when-cross-origin\n'
        '  X-Content-Type-Options: nosniff\n'
        '  Permissions-Policy: camera=(), microphone=(), geolocation=()\n'
        '/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n')
    print('built', sorted(os.listdir(OUT)))



def preview(dest=os.path.join(os.path.dirname(HERE), 'preview') + '/'):
    """Copy of the live site for the private claude.ai preview: no cache-busting query strings, plus the search tag the preview host asks for."""
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    shutil.copytree(OUT, dest, ignore=shutil.ignore_patterns('_headers', 'robots.txt', 'sitemap.xml', '404.html', 'OFL.txt', 'CNAME', '.nojekyll'))
    h = open(dest + 'index.html').read()
    h = h.replace(f'?v={VERSION}', '')
    h = h.replace(f'<meta http-equiv="Content-Security-Policy" content="{CSP}">\n', '')
    h = h.replace('</title>\n', '</title>\n<meta name="claude:search" content="Preview of the XG Investments website: a single-page site for a private evergreen fund in Boston, with a serif headline, a sage and ivory palette, a thesis picture of stacked layers to pick from, an interactive portfolio map by asset type and industry, and a research section for InnoBridge Boston.">\n', 1)
    open(dest + 'index.html', 'w').write(h)
    print('preview', sorted(os.listdir(dest)))


if __name__ == '__main__':
    main()
    preview()
