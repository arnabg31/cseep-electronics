# -*- coding: utf-8 -*-
"""বিষয়ভিত্তিক কার্টুন অ্যানিমেশন — ৯২০×৫২০ মঞ্চ।
scene(tag) → (পটভূমি svg, [(অংশের নাম, svg, অ্যানিমেশন)]) অথবা None
অ্যানিমেশন: ('none',) ('bob',A,P,ph) ('sway',A,P,ph) ('rock',deg,P,ph) ('spin',P) ('blink',P,a,b,ph)
            ('pop',T) ('shoot',dx,dy,P,d) ('steps',dx,dy,n,P) ('flow',dx,dy,P,ph)"""

SW, SH = 920, 520
SK = '#e8b48c'; SKD = '#c98f68'

DEFS = ('<defs>'
        '<linearGradient id="kWall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6faf1"/><stop offset="1" stop-color="#e3ecd8"/></linearGradient>'
        '<linearGradient id="kFloor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9c3a0"/><stop offset="1" stop-color="#bf9f74"/></linearGradient>'
        '<linearGradient id="kSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fd3ee"/><stop offset="1" stop-color="#dff1fa"/></linearGradient>'
        '<linearGradient id="kWood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c58a3c"/><stop offset="1" stop-color="#8a5523"/></linearGradient>'
        '<linearGradient id="kWoodD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a4a1d"/><stop offset="1" stop-color="#5a3412"/></linearGradient>'
        '<linearGradient id="kBez" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#374151"/><stop offset="1" stop-color="#111827"/></linearGradient>'
        '<linearGradient id="kGlare" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<radialGradient id="kSkin" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#f6cfab"/><stop offset=".7" stop-color="#e8b48c"/><stop offset="1" stop-color="#cf9670"/></radialGradient>'
        '<linearGradient id="kShade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".18"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset=".65" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient>'
        '<linearGradient id="kHair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a3020"/><stop offset="1" stop-color="#1a100a"/></linearGradient>'
        '<radialGradient id="kLight" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        '<filter id="kDS" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#1f2d1a" flood-opacity=".28"/></filter>'
        '<filter id="kBl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8"/></filter>'
        '</defs>')

def svg(inner, pivot=None, shadow=True):
    piv = ''
    if pivot:   # ঘোরার কেন্দ্র ঠিক রাখতে প্রায়-অদৃশ্য বৃত্ত
        x, y, r = pivot
        piv = f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity=".006"/>'
    if '<!--OBJ-->' in inner:          # পটভূমির উপরের জিনিসগুলোয় নরম ছায়া
        a, b = inner.split('<!--OBJ-->', 1)
        inner = a + f'<g filter="url(#kDS)">{b}</g>'
    elif shadow:
        inner = f'<g filter="url(#kDS)">{inner}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SW} {SH}" width="{SW}" height="{SH}">{DEFS}{piv}{inner}</svg>'

def room(wall='#eef4e6', floor='#d5e2c3', window=True):
    w = (f'<rect x="632" y="38" width="216" height="166" rx="12" fill="#fff"/><rect x="644" y="50" width="192" height="142" rx="6" fill="url(#kSky)"/>'
         f'<circle cx="800" cy="88" r="18" fill="#fde68a"/><circle cx="800" cy="88" r="30" fill="#fde68a" opacity=".35"/>'
         f'<path d="M660 160q30-24 60 0t60 0 56 0" fill="none" stroke="#fff" stroke-width="10" opacity=".8"/>'
         f'<path d="M740 50V192M644 121H836" stroke="#fff" stroke-width="7"/>'
         f'<path d="M624 32h232" stroke="#a16207" stroke-width="7" stroke-linecap="round"/>'
         f'<path d="M626 36q14 90 2 178h-14q-10-90 2-178z" fill="#ca8a04" opacity=".85"/><path d="M854 36q-14 90-2 178h14q10-90-2-178z" fill="#ca8a04" opacity=".85"/>') if window else ''
    planks = ''.join(f'<path d="M{x} 404L{x - 60 + x*0.12:.0f} 520" stroke="#a9875c" stroke-width="2" opacity=".45"/>' for x in range(60, 920, 110))
    return (f'<rect width="{SW}" height="{SH}" fill="url(#kWall)"/>'
            f'<ellipse cx="300" cy="150" rx="360" ry="200" fill="url(#kLight)"/>'
            f'<rect y="330" width="{SW}" height="66" fill="#dfe9d2"/><rect y="328" width="{SW}" height="5" fill="#cbd9bd"/>'
            f'<rect y="400" width="{SW}" height="120" fill="url(#kFloor)"/>{planks}'
            f'<rect y="392" width="{SW}" height="12" fill="#a9b79a"/><rect y="404" width="{SW}" height="6" fill="#000" opacity=".08"/>'
            f'{w}<!--OBJ-->')

def head(x, y, hair='#2b1a12', female=False, r=34, smile=True, glasses=False):
    h = (f'<path d="M{x-r-6} {y+4}q-6-{r+20} {r+6}-{r+26}t{r+6} {r+26}q4 {r+30}-8 {r+44}H{x-r+2}q-12-14-8-{r+44}z" fill="{hair}"/>'
         f'<path d="M{x-r-6} {y+4}q-6-{r+20} {r+6}-{r+26}t{r+6} {r+26}q4 {r+30}-8 {r+44}H{x-r+2}q-12-14-8-{r+44}z" fill="#000" opacity=".15"/>' if female else '')
    g = (f'<circle cx="{x-12}" cy="{y-2}" r="10" fill="none" stroke="#1f2937" stroke-width="3"/><circle cx="{x+12}" cy="{y-2}" r="10" fill="none" stroke="#1f2937" stroke-width="3"/>' if glasses else '')
    m = f'<path d="M{x-10} {y+14}q10 9 20 0" fill="none" stroke="#7a2e2e" stroke-width="3.5" stroke-linecap="round"/>' if smile else f'<path d="M{x-8} {y+16}h16" stroke="#7a2e2e" stroke-width="3.5" stroke-linecap="round"/>'
    top = (f'<path d="M{x-r} {y-4}q2-{r+4} {r}-{r+4}t{r} {r+4}q-14-14-{r}-16t-{r} 16z" fill="{hair}"/>')
    ears = f'<ellipse cx="{x-r+1}" cy="{y+2}" rx="7" ry="10" fill="#dca07a"/><ellipse cx="{x+r-1}" cy="{y+2}" rx="7" ry="10" fill="#d4966f"/>'
    shade = f'<path d="M{x+r*0.2} {y-r}A{r} {r} 0 0 1 {x+r*0.2} {y+r}A{r*0.85} {r} 0 0 0 {x+r*0.2} {y-r}z" fill="#b97b56" opacity=".25"/>'
    feat = (f'<path d="M{x-19} {y-12}q7-5 14 0M{x+5} {y-12}q7-5 14 0" fill="none" stroke="#3b2619" stroke-width="2.6" stroke-linecap="round"/>'
            f'<circle cx="{x-12}" cy="{y-2}" r="4.6" fill="#1f1611"/><circle cx="{x+12}" cy="{y-2}" r="4.6" fill="#1f1611"/>'
            f'<circle cx="{x-10.5}" cy="{y-3.5}" r="1.5" fill="#fff"/><circle cx="{x+13.5}" cy="{y-3.5}" r="1.5" fill="#fff"/>'
            f'<path d="M{x+1} {y+2}q4 6-2 9" fill="none" stroke="#b97b56" stroke-width="2.4" stroke-linecap="round"/>'
            f'<circle cx="{x-20}" cy="{y+10}" r="6.5" fill="#f2a08f" opacity=".45"/><circle cx="{x+20}" cy="{y+10}" r="6.5" fill="#f2a08f" opacity=".45"/>')
    sheen = f'<path d="M{x-r*0.55} {y-r*0.75}q{r*0.4} -{r*0.35} {r*0.9} -{r*0.2}" fill="none" stroke="#fff" stroke-width="3" opacity=".22" stroke-linecap="round"/>'
    return (f'{h}{ears}<rect x="{x-9}" y="{y+r-8}" width="18" height="14" fill="#d9a07a"/><circle cx="{x}" cy="{y}" r="{r}" fill="url(#kSkin)"/>{shade}{top}{sheen}'
            f'{feat}{g}{m}')

def torso(x, y, shirt, w=96, h=130):
    body = f'M{x-w/2} {y+h}V{y+30}q0-30 {w/2}-30t{w/2} 30V{y+h}z'
    return (f'<path d="{body}" fill="{shirt}"/><path d="{body}" fill="url(#kShade)"/>'
            f'<path d="M{x-16} {y-1}l16 20 16-20z" fill="#fff" opacity=".92"/><path d="M{x-16} {y-1}l16 20 16-20" fill="none" stroke="#000" stroke-width="1.5" opacity=".15"/>'
            f'<path d="M{x} {y+20}V{y+h}" stroke="#000" stroke-width="2" opacity=".12"/>')

def bubble(x, y, w, h, color='#fff', tail='l', dots=True, lines=0, icon=''):
    tl = (f'<path d="M{x+24} {y+h-2}l-18 26 40-24z" fill="{color}"/>' if tail == 'l' else f'<path d="M{x+w-24} {y+h-2}l18 26-40-24z" fill="{color}"/>')
    d = ''.join(f'<circle cx="{x+w/2-22+i*22}" cy="{y+h/2}" r="7" fill="#15803d"/>' for i in range(3)) if dots else ''
    ln = ''.join(f'<rect x="{x+18}" y="{y+16+i*18}" width="{w-36-(i%2)*30}" height="8" rx="4" fill="#9fb38c"/>' for i in range(lines))
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="{color}" stroke="#b8c9a6" stroke-width="3"/>{tl}'
            f'<rect x="{x+8}" y="{y+6}" width="{w-16}" height="{h*0.35:.0f}" rx="16" fill="#fff" opacity=".45"/>{d}{ln}'
            + (f'<text x="{x+w/2}" y="{y+h/2+14}" font-size="40" text-anchor="middle">{icon}</text>' if icon else ''))

def desk(x, y, w):
    return (f'<ellipse cx="{x+w/2}" cy="{y+100}" rx="{w/2+10}" ry="12" fill="#000" opacity=".15"/>'
            f'<rect x="{x+14}" y="{y+18}" width="{w-28}" height="80" fill="url(#kWoodD)"/>'
            f'<rect x="{x+28}" y="{y+30}" width="{w-56}" height="56" rx="4" fill="none" stroke="#000" stroke-width="2" opacity=".15"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="20" rx="6" fill="url(#kWood)"/><rect x="{x}" y="{y}" width="{w}" height="5" rx="3" fill="#fff" opacity=".3"/>')

def monitor(x, y, w=230, h=150, screen='#e0f2fe'):
    return (f'<rect x="{x+w/2-14}" y="{y+h}" width="28" height="26" fill="#4b5563"/><rect x="{x+w/2-50}" y="{y+h+24}" width="100" height="10" rx="5" fill="#374151"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="url(#kBez)"/><rect x="{x+10}" y="{y+10}" width="{w-20}" height="{h-26}" rx="6" fill="{screen}"/>'
            f'<path d="M{x+10} {y+10}h{(w-20)*0.55:.0f}l-{(w-20)*0.3:.0f} {h-26}h-{(w-20)*0.25:.0f}z" fill="url(#kGlare)"/>'
            f'<circle cx="{x+w/2}" cy="{y+h-8}" r="3" fill="#6b7280"/>')

def star(cx, cy, r, color='#f59e0b'):
    import math
    pts = ' '.join(f'{cx + (r if i % 2 == 0 else r*0.45)*math.sin(math.pi*i/5):.1f},{cy - (r if i % 2 == 0 else r*0.45)*math.cos(math.pi*i/5):.1f}' for i in range(10))
    return f'<polygon points="{pts}" fill="{color}"/>'

# ---------------------------------------------------------------- দৃশ্যগুলো
def sc_agent():
    bg = (room() + desk(60, 330, 470) + monitor(300, 168) +
          f'<rect x="320" y="190" width="190" height="20" rx="4" fill="#15803d"/><rect x="320" y="220" width="120" height="10" rx="5" fill="#9fb38c"/><rect x="320" y="240" width="150" height="10" rx="5" fill="#9fb38c"/>' +
          torso(180, 230, '#15803d', 110, 110) +
          f'<path d="M140 300q-10 30 20 34h60" fill="none" stroke="{SK}" stroke-width="20" stroke-linecap="round"/>' +
          f'<circle cx="680" cy="250" r="118" fill="#fff" stroke="#b8c9a6" stroke-width="4"/>' + head(680, 230, '#3b2619', True, 40) + torso(680, 272, '#be185d', 100, 90).replace('M632', 'M632') +
          f'<rect x="712" y="214" width="24" height="44" rx="8" fill="#1f2937" transform="rotate(18 724 236)"/>')
    agent_head = head(180, 190, '#241811', False, 38) + (f'<path d="M140 186q0-56 40-56t40 56" fill="none" stroke="#1f2937" stroke-width="7"/><rect x="134" y="178" width="14" height="26" rx="6" fill="#1f2937"/>'
                                                       f'<rect x="212" y="178" width="14" height="26" rx="6" fill="#1f2937"/><path d="M140 202q4 30 36 28" fill="none" stroke="#1f2937" stroke-width="4"/>')
    waves = ''.join(f'<path d="M{780+i*18} {150-i*14}q{22+i*10} {40+i*8} 0 {80+i*16}" fill="none" stroke="#15803d" stroke-width="6" stroke-linecap="round" transform="translate(0 {-i*0})"/>' for i in range(3))
    return bg, [('k_ah', svg(agent_head, (180, 190, 60)), ('rock', 4, 2.6, 0)),
                ('k_b1', svg(bubble(220, 40, 200, 96)), ('blink', 4.0, 0.2, 1.9, 0)),
                ('k_b2', svg(bubble(470, 40, 180, 96, '#fdf2f8', 'r')), ('blink', 4.0, 2.2, 3.9, 0)),
                ('k_wv', svg(waves), ('blink', 0.8, 0, 0.45, 0))]

def sc_target():
    rings = ''.join(f'<circle cx="640" cy="250" r="{r}" fill="{c}"/>' for r, c in ((150, '#be185d'), (118, '#fff'), (86, '#be185d'), (54, '#fff'), (24, '#ca8a04')))
    bg = room(window=False) + f'<path d="M600 390L640 250L680 390" stroke="#7a4a1d" stroke-width="14"/>' + rings
    arrow = f'<path d="M420 250H612" stroke="#7a4a1d" stroke-width="9" stroke-linecap="round"/><path d="M612 250l-26-14v28z" fill="#374151"/><path d="M420 250l-30-20h22l26 20-26 20h-22z" fill="#15803d"/>'
    spark = ''.join(star(640 + dx, 250 + dy, 16) for dx, dy in ((-60, -80), (70, -70), (80, 60), (-70, 70)))
    kid = head(170, 260, '#241811', False, 36) + torso(170, 298, '#a16207', 96, 100)
    return bg, [('k_kid', svg(kid), ('bob', 4, 2.2, 0)),
                ('k_ar', svg(arrow), ('shoot', -340, 0, 3.0, 0.7)),
                ('k_sp', svg(spark), ('blink', 3.0, 0.75, 1.6, 0))]

def sc_career():
    steps = ''.join(f'<rect x="{150+i*120}" y="{390-i*62}" width="{770-150-i*120}" height="{62}" fill="{c}"/>' for i, c in enumerate(['#bbd3a6', '#a3c48a', '#8db673', '#76a85d']))
    labels = ''.join(f'<rect x="{170+i*120}" y="{404-i*62}" width="60" height="12" rx="6" fill="#fff" opacity=".7"/>' for i in range(4))
    bg = room(window=False) + steps + labels + f'<path d="M700 140V86" stroke="#7a4a1d" stroke-width="6"/>'
    flag = f'<path d="M700 88l70 18-70 20z" fill="#be185d"/>'
    walker = (head(190, 250, '#241811', False, 30) + torso(190, 282, '#15803d', 70, 76) +
              f'<path d="M176 358v28M204 358v28" stroke="#1f2937" stroke-width="12" stroke-linecap="round"/><rect x="216" y="300" width="34" height="26" rx="5" fill="#7a4a1d"/>')
    return bg, [('k_fl', svg(flag, (700, 107, 75)), ('rock', 8, 1.6, 0)),
                ('k_wk', svg(walker), ('steps', 120, -62, 4, 1.1)),
                ('k_st', svg(star(780, 70, 22) + star(620, 60, 14)), ('blink', 1.2, 0, 0.7, 0))]

def gear(cx, cy, r, color, teeth=10):
    import math
    t = ''.join(f'<rect x="{cx-7}" y="{cy-r-14}" width="14" height="22" rx="3" fill="{color}" transform="rotate({i*360/teeth} {cx} {cy})"/>' for i in range(teeth))
    return f'{t}<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/><circle cx="{cx}" cy="{cy}" r="{r*0.38}" fill="#eef4e6"/>'

def sc_repair():
    bg = (room() + desk(80, 360, 640) +
          f'<path d="M260 360L300 230H560L600 360Z" fill="#374151"/><path d="M280 350L312 244H548L580 350Z" fill="#93c5fd"/>'
          f'<rect x="230" y="356" width="400" height="16" rx="6" fill="#4b5563"/>'
          f'<rect x="330" y="270" width="80" height="50" rx="4" fill="#16a34a" opacity=".8"/><path d="M340 282h60M340 296h40M340 308h50" stroke="#dcfce7" stroke-width="4"/>'
          + head(760, 240, '#241811', False, 38, glasses=True) + torso(760, 280, '#0e7490', 110, 120))
    tool = f'<path d="M620 300L470 300" stroke="#9ca3af" stroke-width="10" stroke-linecap="round"/><rect x="610" y="288" width="70" height="24" rx="10" fill="#ca8a04"/><path d="M680 300h30" stroke="{SK}" stroke-width="22" stroke-linecap="round"/>'
    return bg, [('k_g1', svg(gear(150, 130, 46, '#15803d'), (150, 130, 64)), ('spin', 5.0)),
                ('k_g2', svg(gear(236, 196, 30, '#ca8a04', 8), (236, 196, 46)), ('spin', -3.4)),
                ('k_tl', svg(tool), ('sway', 16, 0.9, 0)),
                ('k_sk', svg(star(470, 270, 14, '#fde047') + star(450, 320, 10, '#fde047')), ('blink', 0.6, 0, 0.3, 0))]

def sc_erp():
    bg = (room(window=False) + desk(70, 380, 780) + monitor(230, 60, 460, 300, '#f8fafc') +
          f'<rect x="250" y="80" width="420" height="34" rx="4" fill="#15803d"/><circle cx="270" cy="97" r="7" fill="#fff"/><rect x="290" y="91" width="120" height="12" rx="6" fill="#dcfce7"/>'
          f'<rect x="250" y="124" width="120" height="208" rx="6" fill="#ecfdf5"/>' + ''.join(f'<rect x="262" y="{138+i*30}" width="96" height="14" rx="7" fill="#a7f3d0"/>' for i in range(6)) +
          f'<rect x="330" y="398" width="260" height="40" rx="8" fill="#374151"/>')
    rows = [svg(f'<rect x="386" y="{136+i*36}" width="{150+(i*37)%110}" height="20" rx="6" fill="#9fb38c"/><circle cx="{560+(i*37)%110}" cy="{146+i*36}" r="9" fill="#15803d"/>') for i in range(5)]
    parts = [(f'k_r{i}', r, ('blink', 5.0, 0.4 + i*0.5, 4.8, 0)) for i, r in enumerate(rows)]
    bars = svg(''.join(f'<rect x="{600+i*22}" y="{250-h}" width="16" height="{h}" rx="3" fill="{c}"/>' for i, (h, c) in enumerate(((50, '#ca8a04'), (80, '#15803d'), (64, '#be185d')))))
    parts.append(('k_bars', bars, ('bob', 5, 1.8, 0)))
    parts.append(('k_cur', svg('<rect x="540" y="316" width="4" height="20" fill="#111827"/>'), ('blink', 0.9, 0, 0.45, 0)))
    hands = f'<ellipse cx="400" cy="412" rx="24" ry="12" fill="{SK}"/><ellipse cx="520" cy="412" rx="24" ry="12" fill="{SK}"/>'
    parts.append(('k_hd', svg(hands), ('bob', 3, 0.35, 0)))
    return bg, parts

def sc_speech():
    bg = (room() + f'<rect x="80" y="70" width="430" height="260" rx="12" fill="#fff" stroke="#7a4a1d" stroke-width="10"/>'
          + ''.join(f'<rect x="{110}" y="{106+i*44}" width="{300-(i%2)*80}" height="16" rx="8" fill="#c7d7b6"/>' for i in range(5))
          + head(640, 210, '#3b2619', True, 38) + torso(640, 250, '#be185d', 110, 140))
    arm = f'<path d="M596 290L520 230" stroke="#be185d" stroke-width="26" stroke-linecap="round"/><path d="M520 230L486 196" stroke="{SK}" stroke-width="18" stroke-linecap="round"/>'
    ticks = [svg(f'<path d="M420 {108+i*44}l10 10 20-22" fill="none" stroke="#15803d" stroke-width="7" stroke-linecap="round"/>') for i in range(4)]
    parts = [('k_arm', svg(arm, (596, 290, 120)), ('rock', 10, 2.0, 0))]
    parts += [(f'k_t{i}', tk, ('blink', 6.0, 0.6 + i*0.9, 5.8, 0)) for i, tk in enumerate(ticks)]
    parts.append(('k_bb', svg(bubble(700, 40, 170, 90)), ('blink', 3.0, 0.3, 2.4, 0)))
    return bg, parts

def sc_question():
    bg = (room() + head(230, 230, '#3b2619', True, 40) + torso(230, 272, '#a16207', 110, 128)
          + head(680, 230, '#241811', False, 40) + torso(680, 272, '#15803d', 110, 128)
          + f'<rect x="652" y="300" width="56" height="10" rx="4" fill="#fff" opacity=".6"/>')
    q = f'<text x="230" y="150" font-size="130" font-weight="800" text-anchor="middle" fill="#be185d" font-family="sans-serif">?</text>'
    bulb = (f'<circle cx="680" cy="110" r="38" fill="#fde047"/><rect x="664" y="144" width="32" height="22" rx="5" fill="#9ca3af"/>'
            + ''.join(f'<path d="M680 110L{680+int(70*__import__("math").cos(a))} {110+int(70*__import__("math").sin(a))}" stroke="#facc15" stroke-width="6" stroke-linecap="round"/>' for a in (-2.6, -2.0, -1.57, -1.1, -0.5)))
    bulb_off = f'<circle cx="680" cy="110" r="38" fill="#e5e7eb" stroke="#9ca3af" stroke-width="3"/><rect x="664" y="144" width="32" height="22" rx="5" fill="#9ca3af"/>'
    return bg, [('k_q', svg(q, (230, 105, 70)), ('rock', 12, 1.6, 0)),
                ('k_bo', svg(bulb_off), ('blink', 3.0, 0, 1.5, 0)),
                ('k_bl', svg(bulb), ('blink', 3.0, 1.5, 3.0, 0))]

def sc_team():
    bg = (room() + f'<ellipse cx="460" cy="400" rx="300" ry="60" fill="#a16207"/><ellipse cx="460" cy="392" rx="290" ry="52" fill="#ca8a04"/>'
          + ''.join(f'<rect x="{x}" y="380" width="60" height="10" rx="4" fill="#fff" opacity=".7"/>' for x in (300, 430, 560)))
    ppl = [(230, '#15803d', '#241811', False), (460, '#be185d', '#3b2619', True), (690, '#0e7490', '#241811', False)]
    parts = []
    for i, (x, sh, hr, fe) in enumerate(ppl):
        parts.append((f'k_p{i}', svg(torso(x, 250, sh, 100, 110) + head(x, 210, hr, fe, 36)), ('bob', 4, 2.2, i*0.7)))
        parts.append((f'k_b{i}', svg(bubble(x - 70, 40, 150, 84, '#fff', 'l' if i < 2 else 'r')), ('blink', 4.5, i*1.5, i*1.5 + 1.4, 0)))
    return bg, parts

def sc_feedback():
    bg = (room() + f'<rect x="300" y="40" width="320" height="340" rx="28" fill="#1f2937"/><rect x="316" y="64" width="288" height="292" rx="12" fill="#fff"/>'
          f'<rect x="340" y="90" width="240" height="22" rx="10" fill="#15803d"/><rect x="340" y="250" width="240" height="14" rx="7" fill="#d6dccb"/><rect x="340" y="276" width="180" height="14" rx="7" fill="#d6dccb"/>'
          + ''.join(star(356 + i*52, 180, 22, '#e5e7eb') for i in range(5)))
    parts = [(f'k_s{i}', svg(star(356 + i*52, 180, 22)), ('blink', 5.0, 0.4 + i*0.45, 4.8, 0)) for i in range(5)]
    thumb = f'<rect x="700" y="230" width="90" height="100" rx="20" fill="{SK}"/><rect x="716" y="170" width="34" height="80" rx="16" fill="{SK}"/><rect x="680" y="240" width="30" height="96" rx="10" fill="#15803d"/>'
    parts.append(('k_th', svg(thumb, (730, 260, 90)), ('rock', 8, 1.4, 0)))
    parts.append(('k_ht', svg('<path d="M160 230c-30-30-80 0-40 40l40 36 40-36c40-40-10-70-40-40z" fill="#be185d"/>'), ('bob', 10, 1.6, 0)))
    return bg, parts

def sc_components():
    import math
    bg = (f'<rect width="{SW}" height="{SH}" fill="#14532d"/>' +
          ''.join(f'<path d="{d}" fill="none" stroke="#ca8a04" stroke-width="6" stroke-linecap="round"/>' for d in
                  ('M60 120H300V260H560', 'M60 400H240V300H440', 'M560 260H860', 'M440 300H700V120H860', 'M700 300V440H860')) +
          ''.join(f'<circle cx="{x}" cy="{y}" r="12" fill="#ca8a04"/>' for x, y in ((300, 120), (300, 260), (240, 400), (240, 300), (700, 120), (700, 300), (700, 440))) +
          f'<rect x="380" y="200" width="160" height="120" rx="10" fill="#111827"/>' + ''.join(f'<rect x="{392+i*24}" y="186" width="10" height="16" fill="#9ca3af"/><rect x="{392+i*24}" y="318" width="10" height="16" fill="#9ca3af"/>' for i in range(6)) +
          f'<rect x="150" y="160" width="70" height="40" rx="8" fill="#0e7490"/><rect x="600" y="360" width="80" height="44" rx="8" fill="#be185d"/>')
    parts = []
    for i, (dx, dy, x, y) in enumerate(((240, 0, 60, 120), (200, 0, 560, 260), (0, -180, 700, 300), (180, 0, 60, 400), (-200, 0, 440, 300))):
        e = svg(f'<circle cx="{x}" cy="{y}" r="11" fill="#fde047"/><circle cx="{x}" cy="{y}" r="20" fill="#fde047" opacity=".3"/>')
        parts.append((f'k_e{i}', e, ('flow', dx, dy, 1.6 + i*0.2, i*0.4)))
    parts.append(('k_led', svg('<circle cx="800" cy="200" r="22" fill="#ef4444"/><circle cx="800" cy="200" r="40" fill="#ef4444" opacity=".3"/>'), ('blink', 1.0, 0, 0.5, 0)))
    parts.append(('k_chip', svg('<rect x="410" y="228" width="100" height="64" rx="6" fill="#15803d" opacity=".55"/>'), ('blink', 1.6, 0, 0.8, 0)))
    return bg, parts

SCENES = {'agent': sc_agent, 'phone': sc_agent, 'target': sc_target, 'career': sc_career, 'repair': sc_repair, 'erp': sc_erp,
          'speech': sc_speech, 'question': sc_question, 'team': sc_team, 'feedback': sc_feedback, 'components': sc_components}

# ---------------------------------------------------------------- আরও দৃশ্য
def person(x, y, shirt, hair='#241811', female=False, r=34, glasses=False, legs=True):
    sh = f'<ellipse cx="{x}" cy="{y+r+176}" rx="{r*1.6}" ry="9" fill="#000" opacity=".16"/>' if legs else ''
    lg = sh + f'<path d="M{x-16} {y+r+120}v52M{x+16} {y+r+120}v52" stroke="#1f2937" stroke-width="16" stroke-linecap="round"/>' if legs else ''
    return lg + torso(x, y + r + 4, shirt, r * 2.9, 120) + head(x, y, hair, female, r, glasses=glasses)

def sc_warning():
    bg = room() + f'<rect x="120" y="300" width="300" height="20" fill="#ca8a04"/>' + ''.join(f'<rect x="{130+i*60}" y="300" width="30" height="20" fill="#1f2937"/>' for i in range(5)) + \
         f'<path d="M150 320v80M390 320v80" stroke="#9ca3af" stroke-width="10"/>' + person(660, 150, '#15803d')
    sign = f'<path d="M270 60L400 280H140Z" fill="#facc15" stroke="#1f2937" stroke-width="10" stroke-linejoin="round"/><rect x="261" y="120" width="18" height="90" rx="8" fill="#1f2937"/><circle cx="270" cy="240" r="12" fill="#1f2937"/>'
    glow = f'<path d="M270 30L430 300H110Z" fill="none" stroke="#f97316" stroke-width="8" stroke-linejoin="round" opacity=".7"/>'
    hand = f'<path d="M610 230L540 200" stroke="#15803d" stroke-width="26" stroke-linecap="round"/><rect x="500" y="160" width="50" height="62" rx="14" fill="{SK}"/>'
    light = f'<circle cx="820" cy="90" r="30" fill="#ef4444"/><circle cx="820" cy="90" r="50" fill="#ef4444" opacity=".3"/>'
    return bg, [('k_sg', svg(sign, (270, 170, 150)), ('rock', 3, 1.2, 0)), ('k_gl', svg(glow), ('blink', 0.8, 0, 0.4, 0)),
                ('k_hd', svg(hand, (610, 230, 120)), ('rock', 6, 0.9, 0)), ('k_lt', svg(light), ('blink', 0.6, 0, 0.3, 0))]

def sc_checklist():
    bg = room() + f'<rect x="260" y="40" width="400" height="440" rx="20" fill="#7a4a1d"/><rect x="284" y="80" width="352" height="380" rx="10" fill="#fff"/><rect x="390" y="26" width="140" height="44" rx="12" fill="#9ca3af"/>' + \
         ''.join(f'<rect x="310" y="{112+i*68}" width="34" height="34" rx="6" fill="none" stroke="#15803d" stroke-width="4"/><rect x="366" y="{122+i*68}" width="{220-(i%2)*60}" height="14" rx="7" fill="#c7d7b6"/>' for i in range(5))
    parts = [(f'k_c{i}', svg(f'<path d="M314 {128+i*68}l12 12 24-28" fill="none" stroke="#be185d" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'), ('blink', 6.0, 0.5 + i*0.9, 5.8, 0)) for i in range(5)]
    parts.append(('k_pn', svg(f'<path d="M720 380L800 140" stroke="#ca8a04" stroke-width="22" stroke-linecap="round"/><path d="M712 404l2-30 18 6z" fill="#1f2937"/>', (760, 270, 150)), ('rock', 10, 1.0, 0)))
    return bg, parts

def sc_digital():
    bg = room() + desk(60, 380, 800) + f'<path d="M180 380L210 210H450L480 380Z" fill="#374151"/><path d="M198 370L222 222H438L462 370Z" fill="#bfdbfe"/><rect x="150" y="372" width="360" height="14" rx="6" fill="#4b5563"/>' + \
         f'<rect x="600" y="210" width="110" height="180" rx="16" fill="#1f2937"/><rect x="610" y="226" width="90" height="146" rx="6" fill="#dcfce7"/>' + \
         ''.join(f'<rect x="{622+(i%2)*40}" y="{240+(i//2)*40}" width="28" height="28" rx="7" fill="{c}"/>' for i, c in enumerate(['#15803d', '#be185d', '#ca8a04', '#0e7490', '#7c3aed', '#ef4444']))
    wifi = ''.join(f'<path d="M{760-i*26} {150-i*4}a{30+i*26} {30+i*26} 0 0 1 {60+i*52} 0" fill="none" stroke="#15803d" stroke-width="7" stroke-linecap="round"/>' for i in range(3))
    dots = [(f'k_d{i}', svg(f'<rect x="590" y="280" width="26" height="20" rx="5" fill="#ca8a04"/>'), ('flow', -200, -10, 1.8, i*0.6)) for i in range(3)]
    return bg, [('k_wf', svg(wifi), ('blink', 1.2, 0, 0.8, 0))] + dots + [('k_sc', svg('<rect x="240" y="250" width="120" height="16" rx="8" fill="#15803d"/><rect x="240" y="280" width="170" height="12" rx="6" fill="#93c5fd"/>'), ('blink', 2.0, 0.3, 1.9, 0))]

def sc_electric():
    bg = room(window=False) + f'<rect x="160" y="140" width="200" height="240" rx="24" fill="#fff" stroke="#d1d5db" stroke-width="6"/><rect x="232" y="200" width="16" height="50" rx="5" fill="#1f2937"/><rect x="272" y="200" width="16" height="50" rx="5" fill="#1f2937"/><circle cx="260" cy="300" r="14" fill="#1f2937"/>' + \
         f'<path d="M520 380q60-120 200-120" fill="none" stroke="#1f2937" stroke-width="14"/><rect x="430" y="200" width="100" height="70" rx="12" fill="#374151"/>' + \
         person(760, 170, '#0e7490', glasses=True)
    bolt = f'<path d="M640 40L590 150H640L600 260L700 120H646L690 40Z" fill="#facc15" stroke="#ca8a04" stroke-width="5"/>'
    sp = ''.join(f'<path d="M{380+dx} {230+dy}l{14} {-14}" stroke="#f97316" stroke-width="6" stroke-linecap="round"/>' for dx, dy in ((0, 0), (10, 30), (-6, -30)))
    plug = f'<rect x="372" y="208" width="60" height="50" rx="10" fill="#4b5563"/><rect x="352" y="216" width="22" height="10" fill="#9ca3af"/><rect x="352" y="238" width="22" height="10" fill="#9ca3af"/>'
    return bg, [('k_bt', svg(bolt), ('blink', 1.0, 0, 0.55, 0)), ('k_sp', svg(sp), ('blink', 0.4, 0, 0.2, 0)), ('k_pl', svg(plug), ('sway', 14, 2.0, 0))]

def sc_clock():
    bg = room(window=False) + f'<circle cx="320" cy="250" r="170" fill="#fff" stroke="#15803d" stroke-width="16"/>' + \
         ''.join(f'<rect x="316" y="94" width="8" height="26" rx="4" fill="#1f2937" transform="rotate({i*30} 320 250)"/>' for i in range(12)) + \
         f'<rect x="580" y="120" width="220" height="230" rx="18" fill="#fff" stroke="#b8c9a6" stroke-width="5"/><rect x="580" y="120" width="220" height="56" rx="18" fill="#be185d"/>' + \
         ''.join(f'<rect x="{604+(i%5)*38}" y="{200+(i//5)*40}" width="26" height="26" rx="5" fill="#d6dccb"/>' for i in range(15))
    mn = svg(f'<rect x="314" y="110" width="12" height="150" rx="6" fill="#1f2937"/>', (320, 250, 150)); hr = svg(f'<rect x="313" y="160" width="14" height="100" rx="7" fill="#be185d"/>', (320, 250, 100))
    return bg, [('k_mn', mn, ('spin', 4.0)), ('k_hr', hr, ('spin', 48.0)), ('k_dt', svg('<circle cx="320" cy="250" r="14" fill="#ca8a04"/>'), ('none',)),
                ('k_cl', svg('<rect x="642" y="240" width="26" height="26" rx="5" fill="#15803d"/>'), ('blink', 1.2, 0, 0.7, 0))]

def sc_privacy():
    bg = room() + f'<path d="M460 40L640 100V250Q640 380 460 460Q280 380 280 250V100Z" fill="#15803d"/><path d="M460 76L604 124V250Q604 350 460 418Q316 350 316 250V124Z" fill="#16a34a"/>' + \
         f'<rect x="400" y="230" width="120" height="100" rx="16" fill="#facc15"/><circle cx="460" cy="272" r="14" fill="#1f2937"/><rect x="454" y="276" width="12" height="30" fill="#1f2937"/>'
    sh = svg(f'<path d="M420 236V190a40 40 0 0 1 80 0v46" fill="none" stroke="#e5e7eb" stroke-width="16"/>')
    data = [(f'k_d{i}', svg(f'<rect x="90" y="{180+i*60}" width="40" height="28" rx="6" fill="#0e7490"/><path d="M98 {190+i*60}h24M98 {198+i*60}h16" stroke="#fff" stroke-width="3"/>'), ('flow', 230, 0, 2.2, i*0.7)) for i in range(3)]
    return bg, [('k_sh', sh, ('bob', 8, 2.0, 0))] + data + [('k_st', svg(star(640, 80, 18, '#fde047')), ('blink', 1.4, 0, 0.7, 0))]

def flames(cx, cy, s, alt):
    a = '#f97316' if not alt else '#fb923c'; b = '#facc15' if not alt else '#fde047'
    k = 1 if not alt else -1
    return (f'<path d="M{cx-60*s} {cy}Q{cx-70*s} {cy-80*s} {cx-20*s*k} {cy-150*s}Q{cx} {cy-90*s} {cx+30*s} {cy-170*s}Q{cx+80*s} {cy-80*s} {cx+60*s} {cy}Z" fill="{a}"/>'
            f'<path d="M{cx-30*s} {cy}Q{cx-36*s} {cy-50*s} {cx} {cy-100*s*(1.1 if alt else 1)}Q{cx+40*s} {cy-50*s} {cx+30*s} {cy}Z" fill="{b}"/>')

def sc_fire():
    bg = room() + f'<path d="M150 400L170 300H330L350 400Z" fill="#6b7280"/>' + person(700, 150, '#ca8a04', glasses=False)
    ext = f'<rect x="560" y="230" width="60" height="140" rx="22" fill="#dc2626"/><rect x="574" y="206" width="32" height="30" fill="#1f2937"/><path d="M590 212Q520 190 470 226" fill="none" stroke="#1f2937" stroke-width="10"/><path d="M640 260L600 270" stroke="{SK}" stroke-width="22" stroke-linecap="round"/>'
    spray = [(f'k_s{i}', svg(f'<circle cx="460" cy="{230+i*8}" r="{10+i*3}" fill="#e5e7eb" opacity=".9"/>'), ('flow', -170, 50, 0.9, i*0.3)) for i in range(3)]
    return bg, [('k_f1', svg(flames(250, 305, 0.9, False)), ('blink', 0.36, 0, 0.18, 0)), ('k_f2', svg(flames(250, 305, 0.9, True)), ('blink', 0.36, 0.18, 0.36, 0)),
                ('k_ex', svg(ext), ('bob', 3, 0.5, 0))] + spray

def sc_office():
    bg = room() + desk(60, 340, 360) + desk(500, 340, 360) + monitor(150, 210, 170, 110) + monitor(590, 210, 170, 110) + \
         f'<rect x="420" y="300" width="40" height="40" rx="6" fill="#a16207"/><path d="M440 300q-30-60 0-90q30 30 0 90" fill="#15803d"/>'
    fan = svg(''.join(f'<ellipse cx="460" cy="60" rx="80" ry="14" fill="#9ca3af" transform="rotate({a} 460 60)"/>' for a in (0, 120, 240)) + '<circle cx="460" cy="60" r="14" fill="#4b5563"/>', (460, 60, 82))
    return bg, [('k_fn', fan, ('spin', 1.2)),
                ('k_p1', svg(head(110, 260, '#3b2619', True, 30)), ('bob', 3, 1.8, 0)), ('k_p2', svg(head(870, 260, '#241811', False, 30)), ('bob', 3, 2.2, 0.6)),
                ('k_s1', svg('<rect x="168" y="236" width="90" height="12" rx="6" fill="#15803d"/>'), ('blink', 1.6, 0, 1.0, 0)),
                ('k_s2', svg('<rect x="610" y="250" width="110" height="12" rx="6" fill="#be185d"/>'), ('blink', 1.6, 0.6, 1.5, 0))]

def sc_eco():
    bg = room(wall='#e6f2dc', window=False) + f'<path d="M0 400Q230 330 460 400T920 400V520H0Z" fill="#86c26a"/>' + \
         f'<circle cx="420" cy="200" r="100" fill="#fef9c3" stroke="#ca8a04" stroke-width="8"/><rect x="384" y="296" width="72" height="50" rx="10" fill="#9ca3af"/><path d="M420 280V200q-40-30-10-70 30 40 10 70" fill="#16a34a"/>'
    sun = svg('<circle cx="780" cy="110" r="44" fill="#facc15"/>' + ''.join(f'<rect x="776" y="30" width="8" height="26" rx="4" fill="#facc15" transform="rotate({a} 780 110)"/>' for a in range(0, 360, 45)), (780, 110, 84))
    leaves = [(f'k_l{i}', svg(f'<path d="M{100+i*60} 120q30-30 60 0q-30 30-60 0z" fill="#22c55e"/>'), ('flow', 120, 260, 4.0, i*1.3)) for i in range(3)]
    return bg, [('k_sn', sun, ('spin', 10.0)), ('k_gl', svg('<circle cx="420" cy="200" r="130" fill="#fde047" opacity=".35"/>'), ('blink', 2.0, 0, 1.2, 0))] + leaves

def sc_escalation():
    lv = [(150, 380, '#bbd3a6', '#15803d'), (420, 300, '#a3c48a', '#ca8a04'), (690, 220, '#8db673', '#be185d')]
    bg = room(window=False) + ''.join(f'<rect x="{x-90}" y="{y}" width="180" height="{520-y}" fill="{c}"/>' for x, y, c, _ in lv) + \
         ''.join(head(x, y - 120, '#241811', i == 1, 30) + torso(x, y - 86, sh, 80, 86) for i, (x, y, _, sh) in enumerate(lv)) + \
         f'<path d="M250 250Q300 190 350 230M520 170Q570 110 620 150" fill="none" stroke="#1f2937" stroke-width="6" stroke-dasharray="10 10"/>'
    tk = svg('<rect x="190" y="200" width="56" height="40" rx="6" fill="#fff" stroke="#be185d" stroke-width="4"/><path d="M200 214h36M200 226h24" stroke="#be185d" stroke-width="3"/>')
    return bg, [('k_tk', tk, ('steps', 270, -80, 3, 1.6)), ('k_ar', svg('<path d="M840 260V80l-30 30m30-30 30 30" fill="none" stroke="#be185d" stroke-width="10" stroke-linecap="round"/>'), ('bob', 10, 1.2, 0))]

def sc_ppe():
    bg = room() + person(300, 150, '#f97316')
    items = [('<path d="M262 128q38-60 76 0z" fill="#facc15"/><rect x="254" y="124" width="92" height="12" rx="6" fill="#ca8a04"/>', 0.4),
             ('<rect x="270" y="142" width="60" height="18" rx="8" fill="#93c5fd" stroke="#1f2937" stroke-width="3"/>', 1.2),
             ('<rect x="240" y="300" width="30" height="34" rx="10" fill="#1d4ed8"/><rect x="330" y="300" width="30" height="34" rx="10" fill="#1d4ed8"/>', 2.0),
             ('<rect x="262" y="350" width="34" height="20" rx="8" fill="#374151"/><rect x="304" y="350" width="34" height="20" rx="8" fill="#374151"/>', 2.8)]
    parts = [(f'k_i{i}', svg(sv), ('blink', 6.0, t, 5.9, 0)) for i, (sv, t) in enumerate(items)]
    chk = ''.join(f'<rect x="560" y="{110+i*80}" width="44" height="44" rx="8" fill="#fff" stroke="#15803d" stroke-width="4"/><rect x="624" y="{124+i*80}" width="180" height="16" rx="8" fill="#c7d7b6"/>' for i in range(4))
    parts.append(('k_list', svg(chk), ('none',)))
    parts += [(f'k_t{i}', svg(f'<path d="M566 {132+i*80}l12 12 22-26" fill="none" stroke="#be185d" stroke-width="7" stroke-linecap="round"/>'), ('blink', 6.0, items[i][1] + 0.2, 5.9, 0)) for i in range(4)]
    return bg, parts

def sc_printer():
    bg = room() + desk(180, 380, 560) + f'<rect x="290" y="210" width="340" height="150" rx="20" fill="#4b5563"/><rect x="330" y="180" width="260" height="40" rx="8" fill="#9ca3af"/><rect x="320" y="300" width="280" height="14" rx="6" fill="#1f2937"/>'
    paper = svg('<rect x="350" y="300" width="220" height="120" fill="#fff" stroke="#d1d5db" stroke-width="3"/><path d="M370 330h150M370 352h120M370 374h140" stroke="#9fb38c" stroke-width="6"/>')
    cover = svg('<rect x="290" y="250" width="340" height="56" rx="10" fill="#4b5563"/><circle cx="590" cy="276" r="10" fill="#22c55e"/>')
    return bg, [('k_pp', paper, ('flow', 0, 60, 2.4, 0)), ('k_cv', cover, ('none',)), ('k_lt', svg('<circle cx="560" cy="276" r="10" fill="#f97316"/>'), ('blink', 0.6, 0, 0.3, 0))]

def sc_recycle():
    bg = room() + f'<path d="M560 230H760L740 420H580Z" fill="#15803d"/><rect x="545" y="210" width="230" height="30" rx="10" fill="#166534"/>'
    arrows = svg(''.join(f'<path d="M660 280a50 50 0 0 1 43 25" fill="none" stroke="#fff" stroke-width="12" transform="rotate({a} 660 325)"/><path d="M700 296l12 16-20 4z" fill="#fff" transform="rotate({a} 660 325)"/>' for a in (0, 120, 240)), (660, 325, 60))
    items = [(f'k_w{i}', svg(sv), ('flow', 380, 60, 2.6, i*0.85)) for i, sv in enumerate([
        '<rect x="150" y="160" width="40" height="70" rx="8" fill="#1f2937"/><rect x="156" y="168" width="28" height="48" fill="#93c5fd"/>',
        '<rect x="150" y="170" width="70" height="40" rx="6" fill="#ca8a04"/><rect x="220" y="182" width="8" height="16" fill="#ca8a04"/>',
        '<path d="M150 200h60" stroke="#374151" stroke-width="10"/><rect x="200" y="186" width="30" height="28" rx="5" fill="#be185d"/>'])]
    return bg, [('k_rc', arrows, ('spin', 3.0))] + items

def sc_justice():
    bg = room() + f'<rect x="452" y="100" width="16" height="290" fill="#7a4a1d"/><rect x="380" y="380" width="160" height="24" rx="8" fill="#7a4a1d"/>' + \
         person(150, 160, '#15803d') + person(780, 160, '#be185d', '#3b2619', True)
    beam = svg('<rect x="270" y="96" width="380" height="14" rx="7" fill="#ca8a04"/><circle cx="460" cy="103" r="16" fill="#ca8a04"/>'
               '<path d="M290 110L260 200H330ZM630 110L590 200H660Z" fill="none" stroke="#ca8a04" stroke-width="4"/>'
               '<path d="M250 200h90q-45 34-90 0zM580 200h90q-45 34-90 0z" fill="#facc15"/>', (460, 103, 200))
    return bg, [('k_bm', beam, ('rock', 6, 2.6, 0)), ('k_h', svg('<path d="M460 300c-20-20-54 0-27 27l27 24 27-24c27-27-7-47-27-27z" fill="#be185d"/>'), ('bob', 6, 1.4, 0))]

def sc_handshake():
    bg = room() + torso(250, 200, '#15803d', 120, 200) + head(250, 160, '#241811', False, 40) + torso(670, 200, '#0e7490', 120, 200) + head(670, 160, '#3b2619', True, 40) + \
         f'<path d="M300 260L430 290M620 260L490 290" stroke="#15803d" stroke-width="30" stroke-linecap="round"/>'
    hands = svg(f'<rect x="420" y="270" width="80" height="44" rx="20" fill="{SK}"/><path d="M430 282h60M432 296h56" stroke="{SKD}" stroke-width="3"/>')
    return bg, [('k_hs', hands, ('bob', 6, 0.5, 0)), ('k_sp', svg(star(460, 220, 20, '#facc15') + star(400, 200, 12, '#facc15') + star(520, 196, 12, '#facc15')), ('blink', 1.0, 0, 0.6, 0))]

def sc_resume():
    bg = room() + f'<rect x="250" y="40" width="340" height="440" rx="14" fill="#fff" stroke="#b8c9a6" stroke-width="5"/><rect x="280" y="70" width="90" height="100" rx="10" fill="#d6dccb"/>' + head(325, 110, '#241811', False, 28)
    lines = [(f'k_l{i}', svg(f'<rect x="{390 if i < 2 else 280}" y="{86+i*44 if i < 2 else 200+(i-2)*44}" width="{170 if i < 2 else 280-(i%2)*60}" height="16" rx="8" fill="{"#15803d" if i == 0 else "#c7d7b6"}"/>'), ('blink', 6.0, 0.3 + i*0.5, 5.8, 0)) for i in range(7)]
    mag = svg('<circle cx="700" cy="230" r="70" fill="#dbeafe" opacity=".6" stroke="#374151" stroke-width="14"/><path d="M750 280L820 350" stroke="#374151" stroke-width="22" stroke-linecap="round"/>')
    return bg, lines + [('k_mg', mag, ('sway', 40, 3.0, 0))]

def sc_industry():
    bg = room(wall='#e8f0df', window=False) + f'<path d="M80 400V220L230 160V220L380 160V220L530 160V400Z" fill="#9ca3af"/><rect x="560" y="120" width="60" height="280" fill="#6b7280"/>' + \
         ''.join(f'<rect x="{120+i*130}" y="270" width="60" height="50" fill="#fde68a"/>' for i in range(3)) + f'<rect x="80" y="420" width="760" height="22" rx="11" fill="#374151"/>'
    smoke = [(f'k_sm{i}', svg(f'<circle cx="590" cy="110" r="{26+i*6}" fill="#d1d5db" opacity=".9"/>'), ('flow', 60, -100, 2.4, i*0.8)) for i in range(3)]
    boxes = [(f'k_bx{i}', svg('<rect x="80" y="380" width="56" height="40" rx="5" fill="#ca8a04"/><path d="M80 396h56" stroke="#a16207" stroke-width="3"/>'), ('flow', 700, 0, 4.5, i*1.5)) for i in range(3)]
    return bg, smoke + boxes + [('k_g', svg(gear(760, 250, 50, '#15803d'), (760, 250, 70)), ('spin', 4.0))]

def sc_exit():
    bg = room(window=False) + f'<rect x="620" y="140" width="200" height="270" rx="8" fill="#7a4a1d"/><rect x="636" y="156" width="168" height="254" fill="#a16207"/><circle cx="780" cy="290" r="9" fill="#facc15"/>'
    sign = svg('<rect x="600" y="40" width="240" height="80" rx="12" fill="#16a34a"/><text x="720" y="96" font-size="48" font-weight="800" fill="#fff" text-anchor="middle" font-family="sans-serif">EXIT</text>')
    runner = svg(f'<circle cx="160" cy="210" r="28" fill="{SK}"/><path d="M160 240L150 320M150 320L120 380M150 320L190 370M156 260L120 290M156 260L200 270" stroke="#ca8a04" stroke-width="18" stroke-linecap="round"/>')
    return bg, [('k_sg', sign, ('blink', 1.0, 0, 0.7, 0)), ('k_rn', runner, ('flow', 380, 0, 3.0, 0)),
                ('k_ar', svg('<path d="M380 470H540l-30-24m30 24-30 24" fill="none" stroke="#16a34a" stroke-width="12" stroke-linecap="round"/>'), ('sway', 20, 1.0, 0))]

def sc_lifting():
    bg = room() + f'<path d="M300 200L300 330M300 330L260 400M300 330L340 400" stroke="#0e7490" stroke-width="30" stroke-linecap="round"/>' + head(300, 160, '#241811', False, 34) + \
         f'<path d="M250 250V340" stroke="#16a34a" stroke-width="8" stroke-dasharray="14 10"/>' + \
         f'<rect x="600" y="120" width="250" height="250" rx="16" fill="#fff" stroke="#b8c9a6" stroke-width="5"/><path d="M640 220l30 30 60-70" fill="none" stroke="#16a34a" stroke-width="14" stroke-linecap="round"/><rect x="640" y="300" width="170" height="14" rx="7" fill="#c7d7b6"/>'
    box = svg(f'<rect x="340" y="250" width="120" height="100" rx="8" fill="#ca8a04"/><path d="M340 290h120" stroke="#a16207" stroke-width="4"/><path d="M300 260L360 270M300 280L360 300" stroke="{SK}" stroke-width="18" stroke-linecap="round"/>')
    return bg, [('k_bx', box, ('bob', 30, 2.4, 0))]

def sc_logbook():
    bg = room() + desk(80, 380, 760) + f'<path d="M220 360L460 330L700 360L700 140L460 110L220 140Z" fill="#fff" stroke="#b8c9a6" stroke-width="5"/><path d="M460 110V330" stroke="#b8c9a6" stroke-width="4"/>'
    lines = [(f'k_l{i}', svg(f'<path d="M{250 if i < 4 else 490} {170+(i%4)*40}L{430 if i < 4 else 670} {166+(i%4)*40}" stroke="#15803d" stroke-width="7" stroke-linecap="round"/>'), ('blink', 6.0, 0.4 + i*0.6, 5.8, 0)) for i in range(8)]
    pen = svg('<path d="M600 300L700 180" stroke="#1e3a8a" stroke-width="16" stroke-linecap="round"/><path d="M594 310l2-20 14 10z" fill="#1f2937"/>', (650, 245, 90))
    return bg, lines + [('k_pn', pen, ('rock', 8, 0.6, 0))]

def sc_firstaid():
    bg = room() + f'<rect x="260" y="160" width="400" height="240" rx="26" fill="#dc2626"/><rect x="400" y="120" width="120" height="50" rx="14" fill="none" stroke="#991b1b" stroke-width="14"/>'
    cross = svg('<rect x="430" y="200" width="60" height="160" rx="8" fill="#fff"/><rect x="380" y="250" width="160" height="60" rx="8" fill="#fff"/>')
    band = svg('<rect x="690" y="280" width="160" height="50" rx="25" fill="#fcd9b6" transform="rotate(-20 770 305)"/><rect x="740" y="285" width="60" height="40" fill="#f5b88a" transform="rotate(-20 770 305)"/>', (770, 305, 90))
    return bg, [('k_cr', cross, ('blink', 1.4, 0, 1.0, 0)), ('k_bd', band, ('rock', 10, 1.8, 0)), ('k_ht', svg('<path d="M140 220c-24-24-64 0-32 32l32 28 32-28c32-32-8-56-32-32z" fill="#be185d"/>'), ('bob', 8, 0.8, 0))]

def sc_heart():
    bg = room(window=False) + f'<ellipse cx="360" cy="390" rx="230" ry="30" fill="#93c5fd"/><circle cx="170" cy="350" r="40" fill="{SK}"/><rect x="200" y="330" width="320" height="60" rx="26" fill="#0e7490"/>' + head(600, 170, '#3b2619', True, 34) + torso(600, 208, '#be185d', 100, 100)
    hands = svg(f'<path d="M560 260L420 300" stroke="#be185d" stroke-width="26" stroke-linecap="round"/><rect x="380" y="290" width="70" height="40" rx="16" fill="{SK}"/>')
    ecg = svg('<path d="M640 90h60l20-40 24 80 20-40h70" fill="none" stroke="#dc2626" stroke-width="7" stroke-linejoin="round"/>')
    return bg, [('k_hd', hands, ('bob', 10, 0.55, 0)), ('k_ecg', ecg, ('blink', 0.55, 0, 0.3, 0)), ('k_hr', svg('<path d="M800 220c-20-20-54 0-27 27l27 24 27-24c27-27-7-47-27-27z" fill="#dc2626"/>'), ('blink', 0.55, 0, 0.28, 0))]

def sc_trainer():
    bg = room() + f'<rect x="80" y="60" width="420" height="230" rx="12" fill="#14532d" stroke="#7a4a1d" stroke-width="10"/>' + \
         ''.join(f'<rect x="110" y="{96+i*48}" width="{300-(i%2)*90}" height="14" rx="7" fill="#dcfce7" opacity=".8"/>' for i in range(4)) + person(620, 140, '#15803d', '#3b2619', True)
    stu = [(f'k_s{i}', svg(head(160 + i*200, 400, ['#241811', '#3b2619', '#241811'][i], i == 1, 30) + f'<path d="M{110+i*200} 450h100v70H{110+i*200}z" fill="{["#ca8a04", "#be185d", "#0e7490"][i]}"/>'), ('bob', 4, 2.0, i*0.6)) for i in range(3)]
    ptr = svg('<path d="M580 230L470 160" stroke="#7a4a1d" stroke-width="7" stroke-linecap="round"/>', (580, 230, 130))
    return bg, stu + [('k_pt', ptr, ('rock', 10, 2.2, 0)), ('k_tk', svg('<path d="M430 100l10 10 20-24" fill="none" stroke="#facc15" stroke-width="7"/>'), ('blink', 2.2, 0.5, 2.1, 0))]

def piece(x, y, c):
    return f'<path d="M{x} {y}h50a20 20 0 1 1 40 0h50v50a20 20 0 1 1 0 40v50h-140v-50a20 20 0 1 0 0-40z" fill="{c}"/>'

def sc_puzzle():
    bg = room() + piece(250, 120, '#15803d') + piece(390, 120, '#ca8a04') + piece(250, 260, '#0e7490')
    return bg, [('k_pc', svg(piece(390, 260, '#be185d')), ('shoot', 260, 120, 3.2, 1.2)),
                ('k_sp', svg(star(560, 250, 22, '#facc15') + star(240, 110, 14, '#facc15')), ('blink', 3.2, 1.3, 2.4, 0))]

SCENES.update({'warning': sc_warning, 'checklist': sc_checklist, 'digital': sc_digital, 'electric': sc_electric, 'clock': sc_clock,
               'privacy': sc_privacy, 'fire': sc_fire, 'office': sc_office, 'eco': sc_eco, 'escalation': sc_escalation, 'ppe': sc_ppe,
               'printer': sc_printer, 'recycle': sc_recycle, 'justice': sc_justice, 'handshake': sc_handshake, 'resume': sc_resume,
               'industry': sc_industry, 'exit': sc_exit, 'lifting': sc_lifting, 'logbook': sc_logbook, 'firstaid': sc_firstaid,
               'heart': sc_heart, 'trainer': sc_trainer, 'puzzle': sc_puzzle})

# ---------------------------------------------------------------- এই কোর্সের নির্দিষ্ট বিষয়
def face_mood(x, y, mood, hair='#241811', female=False, r=36):
    """রাগী/খুশি মুখ (অভিযোগের দৃশ্যে)"""
    base = head(x, y, hair, female, r, smile=(mood == 'happy'))
    if mood == 'angry':
        base += (f'<path d="M{x-22} {y-16}l14 6M{x+22} {y-16}l-14 6" stroke="#1f1611" stroke-width="5" stroke-linecap="round"/>'
                 f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ef4444" opacity=".28"/><path d="M{x-10} {y+20}q10-9 20 0" fill="none" stroke="#7a2e2e" stroke-width="4" stroke-linecap="round"/>')
    return base

def sc_complaint():
    bg = room() + desk(500, 340, 360) + monitor(640, 200, 160, 110) + torso(560, 250, '#15803d', 100, 100) + \
         head(560, 210, '#241811', False, 36) + f'<path d="M522 206q0-56 38-56t38 56" fill="none" stroke="#1f2937" stroke-width="7"/><rect x="516" y="198" width="14" height="26" rx="6" fill="#1f2937"/>' + \
         torso(200, 250, '#a16207', 110, 150)
    angry = svg(face_mood(200, 210, 'angry', '#3b2619', True, 40) + '<path d="M150 150q-10-24 6-40M250 150q10-24-6-40" fill="none" stroke="#9ca3af" stroke-width="6" stroke-linecap="round"/>')
    happy = svg(face_mood(200, 210, 'happy', '#3b2619', True, 40) + star(260, 150, 14, '#facc15'))
    return bg, [('k_an', angry, ('blink', 6.0, 0, 3.0, 0)), ('k_hp', happy, ('blink', 6.0, 3.0, 6.0, 0)),
                ('k_b1', svg(bubble(250, 40, 170, 86, '#fee2e2', 'l', True)), ('blink', 6.0, 0.3, 2.6, 0)),
                ('k_b2', svg(bubble(400, 60, 150, 80, '#dcfce7', 'r', False, icon='🤝')), ('blink', 6.0, 2.6, 5.6, 0)),
                ('k_ear', svg('<path d="M640 150q20-30 40 0t-20 50" fill="none" stroke="#15803d" stroke-width="6" stroke-linecap="round"/>'), ('blink', 1.0, 0, 0.6, 0))]

def sc_warranty():
    bg = room() + f'<rect x="120" y="120" width="300" height="220" rx="14" fill="#1f2937"/><rect x="134" y="134" width="272" height="170" rx="6" fill="#60a5fa"/><rect x="250" y="340" width="40" height="40" fill="#374151"/><rect x="190" y="378" width="160" height="12" rx="6" fill="#374151"/>' + \
         f'<rect x="300" y="282" width="96" height="16" rx="3" fill="#fff"/>' + ''.join(f'<rect x="{304+i*7}" y="285" width="{2+(i%3)}" height="10" fill="#111"/>' for i in range(12)) + \
         f'<rect x="520" y="90" width="300" height="320" rx="18" fill="#fff" stroke="#ca8a04" stroke-width="8"/><rect x="520" y="90" width="300" height="70" rx="18" fill="#ca8a04"/><text x="670" y="138" font-size="34" font-weight="800" fill="#fff" text-anchor="middle" font-family="sans-serif">WARRANTY</text>' + \
         ''.join(f'<rect x="552" y="{190+i*42}" width="{230-(i%2)*60}" height="14" rx="7" fill="#d6dccb"/>' for i in range(4))
    seal = svg(star(760, 360, 46, '#15803d') + '<path d="M742 360l12 12 24-26" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>', (760, 360, 50))
    scan = svg('<rect x="280" y="276" width="136" height="4" fill="#ef4444"/><rect x="280" y="270" width="136" height="16" fill="#ef4444" opacity=".2"/>')
    return bg, [('k_seal', seal, ('rock', 8, 2.0, 0)), ('k_scan', scan, ('blink', 1.0, 0, 0.6, 0)),
                ('k_ln', svg('<rect x="552" y="190" width="230" height="14" rx="7" fill="#15803d"/>'), ('steps', 0, 42, 4, 0.9))]

def sc_listen():
    bg = room() + torso(300, 250, '#15803d', 120, 160) + head(300, 200, '#241811', False, 44) + \
         f'<path d="M256 196q0-66 44-66t44 66" fill="none" stroke="#1f2937" stroke-width="8"/><rect x="248" y="186" width="16" height="30" rx="7" fill="#1f2937"/><rect x="336" y="186" width="16" height="30" rx="7" fill="#1f2937"/>'
    waves = [(f'k_w{i}', svg(f'<path d="M{430+i*50} {150-i*20}q{40+i*12} {70+i*20} 0 {140+i*40}" fill="none" stroke="#15803d" stroke-width="8" stroke-linecap="round" opacity="{1-i*.25}"/>'), ('blink', 1.8, i*0.3, 1.2 + i*0.2, 0)) for i in range(3)]
    ear = svg('<path d="M720 160q60-40 90 30t-40 120q-30 20-40-10" fill="#e8b48c" stroke="#c98f68" stroke-width="6"/><path d="M748 190q30-10 36 30" fill="none" stroke="#c98f68" stroke-width="6"/>', (760, 230, 90))
    return bg, waves + [('k_ear', ear, ('rock', 5, 1.4, 0)), ('k_nod', svg('<path d="M300 120v-30" stroke="#ca8a04" stroke-width="6" stroke-linecap="round"/>'), ('bob', 6, 0.9, 0))]

def sc_verify():
    bg = room() + f'<rect x="140" y="110" width="400" height="250" rx="22" fill="#fff" stroke="#0e7490" stroke-width="8"/><rect x="140" y="110" width="400" height="56" rx="22" fill="#0e7490"/>' + \
         f'<rect x="170" y="190" width="110" height="130" rx="10" fill="#e0f2fe"/>' + head(225, 240, '#241811', False, 32) + \
         ''.join(f'<rect x="304" y="{200+i*36}" width="{200-(i%2)*50}" height="14" rx="7" fill="#c7d7b6"/>' for i in range(4))
    mag = svg('<circle cx="430" cy="250" r="66" fill="#dbeafe" opacity=".45" stroke="#374151" stroke-width="12"/><path d="M478 298L540 360" stroke="#374151" stroke-width="20" stroke-linecap="round"/>')
    ticks = [(f'k_t{i}', svg(f'<path d="M{600} {150+i*80}l14 14 28-32" fill="none" stroke="#16a34a" stroke-width="10" stroke-linecap="round"/><rect x="660" y="{152+i*80}" width="150" height="16" rx="8" fill="#c7d7b6"/>'), ('blink', 6.0, 1.0 + i*1.1, 5.8, 0)) for i in range(3)]
    return bg, [('k_mg', mag, ('sway', 70, 3.0, 0))] + ticks

def phone_frame(x, y):
    return f'<rect x="{x}" y="{y}" width="200" height="360" rx="30" fill="#1f2937"/><rect x="{x+14}" y="{y+40}" width="172" height="290" rx="10" fill="#f0fdf4"/><rect x="{x+76}" y="{y+16}" width="48" height="8" rx="4" fill="#4b5563"/>'

def sc_notify():
    bg = room() + phone_frame(360, 70) + person(160, 160, '#be185d', '#3b2619', True)
    msgs = [(f'k_m{i}', svg(f'<rect x="384" y="{130+i*70}" width="152" height="54" rx="14" fill="{["#dcfce7", "#e0f2fe", "#fef3c7"][i]}"/><circle cx="410" cy="{157+i*70}" r="12" fill="{["#16a34a", "#0284c7", "#ca8a04"][i]}"/><rect x="430" y="{146+i*70}" width="90" height="10" rx="5" fill="#9ca3af"/><rect x="430" y="{162+i*70}" width="60" height="8" rx="4" fill="#cbd5e1"/>'), ('blink', 6.0, 0.4 + i*1.2, 5.8, 0)) for i in range(3)]
    bell = svg('<path d="M720 120q40 0 44 60v40l14 20H662l14-20v-40q4-60 44-60z" fill="#facc15"/><circle cx="720" cy="254" r="12" fill="#ca8a04"/>', (720, 190, 80))
    env = svg('<rect x="640" y="300" width="160" height="104" rx="10" fill="#fff" stroke="#be185d" stroke-width="6"/><path d="M640 304l80 56 80-56" fill="none" stroke="#be185d" stroke-width="6"/>')
    return bg, msgs + [('k_bell', bell, ('rock', 14, 0.7, 0)), ('k_env', env, ('bob', 8, 1.6, 0))]

def sc_roleplay():
    bg = room() + torso(240, 250, '#15803d', 110, 150) + torso(680, 250, '#ca8a04', 110, 150) + \
         f'<rect x="380" y="60" width="160" height="90" rx="14" fill="#fff" stroke="#b8c9a6" stroke-width="4"/><text x="460" y="120" font-size="44" text-anchor="middle">🎭</text>'
    h1 = svg(head(240, 210, '#241811', False, 40) + '<rect x="276" y="196" width="22" height="44" rx="8" fill="#1f2937" transform="rotate(16 287 218)"/>', (240, 210, 60))
    h2 = svg(head(680, 210, '#3b2619', True, 40) + '<rect x="620" y="196" width="22" height="44" rx="8" fill="#1f2937" transform="rotate(-16 631 218)"/>', (680, 210, 60))
    return bg, [('k_h1', h1, ('rock', 5, 2.0, 0)), ('k_h2', h2, ('rock', 5, 2.0, 1.0)),
                ('k_b1', svg(bubble(250, 100, 150, 80)), ('blink', 4.0, 0, 1.9, 0)), ('k_b2', svg(bubble(520, 100, 150, 80, '#fdf2f8', 'r')), ('blink', 4.0, 2.0, 3.9, 0)),
                ('k_star', svg(star(460, 200, 20, '#facc15')), ('blink', 1.2, 0, 0.6, 0))]

def sc_troubleshoot():
    nodes = [(160, 120, '#0e7490', '১'), (460, 120, '#ca8a04', '২'), (760, 120, '#be185d', '৩'), (460, 330, '#15803d', '✓')]
    bg = room(window=False) + '<path d="M240 120H380M540 120H680M760 160V330H540M380 330H200V160" fill="none" stroke="#9ca3af" stroke-width="8" stroke-dasharray="16 12"/>' + \
         ''.join(f'<rect x="{x-80}" y="{y-44}" width="160" height="88" rx="18" fill="#fff" stroke="{c}" stroke-width="6"/>' for x, y, c, t in nodes)
    parts = [(f'k_n{i}', svg(f'<rect x="{x-80}" y="{y-44}" width="160" height="88" rx="18" fill="{c}"/><text x="{x}" y="{y+16}" font-size="46" font-weight="800" fill="#fff" text-anchor="middle" font-family="Hind Siliguri, sans-serif">{t}</text>'), ('blink', 6.0, i*1.3, i*1.3 + 1.6 if i < 3 else 5.9, 0)) for i, (x, y, c, t) in enumerate(nodes)]
    wrench = svg('<path d="M820 400L880 460" stroke="#6b7280" stroke-width="22" stroke-linecap="round"/><circle cx="806" cy="386" r="30" fill="none" stroke="#6b7280" stroke-width="16"/>', (840, 420, 70))
    return bg, parts + [('k_wr', wrench, ('rock', 18, 1.0, 0))]

def appliance(kind, x, y):
    if kind == 'tv': return f'<rect x="{x}" y="{y}" width="170" height="110" rx="8" fill="#1f2937"/><rect x="{x+8}" y="{y+8}" width="154" height="88" fill="#60a5fa"/><rect x="{x+70}" y="{y+110}" width="30" height="20" fill="#374151"/>'
    if kind == 'fridge': return f'<rect x="{x}" y="{y}" width="110" height="230" rx="12" fill="#e5e7eb" stroke="#9ca3af" stroke-width="4"/><path d="M{x} {y+80}h110" stroke="#9ca3af" stroke-width="4"/><rect x="{x+88}" y="{y+20}" width="8" height="40" rx="4" fill="#6b7280"/><rect x="{x+88}" y="{y+100}" width="8" height="60" rx="4" fill="#6b7280"/>'
    if kind == 'wm': return f'<rect x="{x}" y="{y}" width="140" height="160" rx="12" fill="#f3f4f6" stroke="#9ca3af" stroke-width="4"/><rect x="{x}" y="{y}" width="140" height="30" rx="10" fill="#d1d5db"/><circle cx="{x+70}" cy="{y+95}" r="46" fill="#bfdbfe" stroke="#6b7280" stroke-width="8"/>'
    return f'<rect x="{x}" y="{y}" width="200" height="60" rx="14" fill="#f9fafb" stroke="#9ca3af" stroke-width="4"/><path d="M{x+20} {y+42}h160" stroke="#d1d5db" stroke-width="6"/>'

def sc_appliances():
    bg = room() + appliance('fridge', 90, 170) + appliance('wm', 250, 240) + appliance('tv', 440, 220) + appliance('ac', 640, 70) + \
         f'<rect x="420" y="350" width="210" height="20" rx="6" fill="#a16207"/>'
    air = [(f'k_a{i}', svg(f'<path d="M{660+i*50} 140q10 30 0 60" fill="none" stroke="#93c5fd" stroke-width="6" stroke-linecap="round"/>'), ('flow', 0, 60, 1.4, i*0.4)) for i in range(3)]
    drum = svg('<path d="M298 335a22 22 0 1 1 44 0" fill="none" stroke="#2563eb" stroke-width="7"/><circle cx="320" cy="335" r="6" fill="#2563eb"/>', (320, 335, 30))
    tvp = svg('<rect x="448" y="228" width="154" height="88" fill="#fde68a"/>' + star(525, 272, 24, '#be185d'))
    return bg, air + [('k_dr', drum, ('spin', 0.8)), ('k_tv', tvp, ('blink', 2.0, 0, 1.0, 0)),
                      ('k_tag', svg('<rect x="770" y="230" width="110" height="60" rx="10" fill="#15803d"/><text x="825" y="272" font-size="32" fill="#fff" text-anchor="middle" font-family="sans-serif">NEW</text>', (825, 260, 70)), ('rock', 10, 1.4, 0))]

def sc_courtesy():
    bg = room() + desk(80, 360, 760) + person(300, 150, '#15803d') + person(640, 150, '#ca8a04', '#3b2619', True)
    hands = svg(f'<path d="M290 260l16-40 16 40z" fill="{SK}"/><path d="M630 260l16-40 16 40z" fill="{SK}"/>')
    hearts = [(f'k_h{i}', svg('<path d="M470 240c-16-16-44 0-22 22l22 20 22-20c22-22-6-38-22-22z" fill="#be185d"/>'), ('flow', 20 - i*30, -180, 2.6, i*0.9)) for i in range(3)]
    return bg, [('k_nm', hands, ('bob', 4, 1.2, 0)), ('k_sm', svg(bubble(360, 30, 200, 90, '#fff', 'l', False, icon='🙏')), ('blink', 3.0, 0.3, 2.6, 0))] + hearts

def sc_ticket():
    cols = [('Open', '#0284c7', 160), ('Process', '#ca8a04', 460), ('Closed', '#16a34a', 760)]
    bg = room(window=False) + ''.join(f'<rect x="{x-130}" y="60" width="260" height="380" rx="16" fill="#fff" stroke="#d6dccb" stroke-width="4"/><rect x="{x-130}" y="60" width="260" height="56" rx="16" fill="{c}"/>'
                                      f'<text x="{x}" y="98" font-size="28" font-weight="800" fill="#fff" text-anchor="middle" font-family="sans-serif">{t}</text>' for t, c, x in cols) + \
         ''.join(f'<rect x="{x-110}" y="{140+k*80}" width="220" height="60" rx="10" fill="#f3f4f6"/>' for _, _, x in cols for k in (1, 2, 3))
    card = svg('<rect x="50" y="140" width="220" height="60" rx="10" fill="#fef3c7" stroke="#be185d" stroke-width="4"/><rect x="66" y="156" width="120" height="10" rx="5" fill="#be185d"/><rect x="66" y="176" width="80" height="8" rx="4" fill="#d1a3b8"/>')
    return bg, [('k_card', card, ('steps', 300, 0, 3, 1.5)), ('k_ok', svg('<circle cx="860" cy="150" r="24" fill="#16a34a"/><path d="M848 150l8 8 16-18" fill="none" stroke="#fff" stroke-width="5"/>'), ('blink', 4.5, 3.0, 4.5, 0))]

def sc_servicecenter():
    bg = room(wall='#e6f2dc', window=False) + f'<rect x="420" y="120" width="420" height="280" fill="#f8fafc" stroke="#15803d" stroke-width="6"/><rect x="420" y="80" width="420" height="60" rx="8" fill="#15803d"/>' + \
         f'<text x="630" y="122" font-size="30" font-weight="800" fill="#fff" text-anchor="middle" font-family="sans-serif">SERVICE CENTRE</text>' + \
         f'<rect x="590" y="260" width="90" height="140" fill="#93c5fd"/><rect x="460" y="180" width="100" height="70" fill="#bfdbfe"/><rect x="710" y="180" width="100" height="70" fill="#bfdbfe"/>'
    van = svg('<rect x="40" y="300" width="200" height="90" rx="14" fill="#fff" stroke="#15803d" stroke-width="5"/><path d="M240 320h50l30 40v30h-80z" fill="#15803d"/><circle cx="90" cy="394" r="20" fill="#1f2937"/><circle cx="270" cy="394" r="20" fill="#1f2937"/><path d="M70 340h120" stroke="#15803d" stroke-width="8"/>')
    return bg, [('k_van', van, ('flow', 220, 0, 4.0, 0)), ('k_tool', svg('<path d="M500 210l40 30" stroke="#ca8a04" stroke-width="10" stroke-linecap="round"/><circle cx="496" cy="206" r="12" fill="none" stroke="#ca8a04" stroke-width="6"/>', (520, 225, 40)), ('rock', 14, 1.0, 0)),
                ('k_open', svg('<rect x="610" y="200" width="50" height="30" rx="6" fill="#16a34a"/>'), ('blink', 1.4, 0, 0.9, 0))]

def sc_qtypes():
    bg = room() + person(460, 150, '#15803d')
    o = svg('<rect x="80" y="80" width="260" height="140" rx="24" fill="#e0f2fe" stroke="#0284c7" stroke-width="6"/><text x="210" y="140" font-size="64" font-weight="800" fill="#0284c7" text-anchor="middle" font-family="sans-serif">?</text><rect x="120" y="170" width="180" height="12" rx="6" fill="#7dd3fc"/><rect x="120" y="192" width="120" height="10" rx="5" fill="#7dd3fc"/>')
    c = svg('<rect x="580" y="80" width="260" height="140" rx="24" fill="#fef3c7" stroke="#ca8a04" stroke-width="6"/><rect x="606" y="130" width="96" height="56" rx="12" fill="#16a34a"/><text x="654" y="168" font-size="30" font-weight="800" fill="#fff" text-anchor="middle" font-family="sans-serif">YES</text><rect x="718" y="130" width="96" height="56" rx="12" fill="#dc2626"/><text x="766" y="168" font-size="30" font-weight="800" fill="#fff" text-anchor="middle" font-family="sans-serif">NO</text>')
    return bg, [('k_o', o, ('blink', 5.0, 0.2, 2.6, 0)), ('k_c', c, ('blink', 5.0, 2.6, 4.9, 0)), ('k_q', svg('<text x="460" y="110" font-size="70" font-weight="800" fill="#be185d" text-anchor="middle" font-family="sans-serif">?</text>', (460, 85, 40)), ('rock', 14, 1.2, 0))]

SCENES.update({'complaint': sc_complaint, 'warranty': sc_warranty, 'listen': sc_listen, 'verify': sc_verify, 'notify': sc_notify,
               'roleplay': sc_roleplay, 'troubleshoot': sc_troubleshoot, 'appliances': sc_appliances, 'courtesy': sc_courtesy,
               'ticket': sc_ticket, 'servicecenter': sc_servicecenter, 'qtypes': sc_qtypes})

# ---------------------------------------------------------------- লেখা পড়ে সবচেয়ে মানানসই কার্টুন বাছাই
# (শব্দ, ওজন) — নির্দিষ্ট শব্দের ওজন বেশি, সাধারণ শব্দের কম
KEYS = {
    'complaint':  [('অভিযোগ', 3), ('অসন্তুষ্ট', 4), ('রাগান্বিত', 4), ('রাগ', 2), ('বিরক্ত', 3), ('ক্ষুব্ধ', 4), ('শান্ত', 2), ('সহানুভূতি', 3), ('দুঃখ প্রকাশ', 3)],
    'warranty':   [('ওয়ারেন্টি', 5), ('গ্যারান্টি', 4), ('সিরিয়াল', 4), ('মডেল নম্বর', 4), ('ইনভয়েস', 4), ('বিল', 2), ('ক্রয়ের তারিখ', 4), ('AMC', 4), ('এএমসি', 4), ('চুক্তি', 2)],
    'listen':     [('মনোযোগ দিয়ে শোনা', 5), ('শোনা', 3), ('শুনতে', 3), ('শ্রবণ', 4), ('মনোযোগ', 2), ('বাধা না', 3), ('বুঝতে', 1), ('সক্রিয়', 2)],
    'verify':     [('যাচাই', 4), ('পরিচয়', 3), ('ঠিকানা', 3), ('মোবাইল নম্বর', 3), ('সঠিকতা', 3), ('মিলিয়ে', 3), ('নিশ্চিত', 1), ('তথ্য সংগ্রহ', 3)],
    'notify':     [('এসএমএস', 5), ('SMS', 5), ('ইমেল', 4), ('ই-মেইল', 4), ('হোয়াটসঅ্যাপ', 4), ('ফলো-আপ', 4), ('আপডেট', 2), ('জানানো', 2), ('জানাতে', 2), ('বার্তা', 3), ('পাঠাতে', 2), ('নোটিফিকেশন', 4)],
    'roleplay':   [('রোল-প্লে', 6), ('অভিনয়', 4), ('মহড়া', 4), ('জোড়ায়', 3), ('অনুশীলন', 1)],
    'troubleshoot': [('সমস্যা সমাধান', 4), ('সমাধান', 2), ('ত্রুটি', 3), ('উপসর্গ', 3), ('লক্ষণ', 3), ('ধাপে ধাপে', 4), ('রিস্টার্ট', 4), ('ট্রাবলশুট', 5), ('প্রাথমিক সমাধান', 4), ('কারণ খুঁজে', 3)],
    'appliances': [('অ্যাপ্লায়েন্স', 6), ('টিভি', 4), ('ফ্রিজ', 4), ('রেফ্রিজারেটর', 4), ('ওয়াশিং মেশিন', 4), ('এসি', 4), ('এয়ার কন্ডিশনার', 4), ('মাইক্রোওয়েভ', 4), ('গৃহস্থালি', 4), ('কনজিউমার ইলেকট্রনিক্স', 3), ('পণ্যের', 1), ('পণ্য', 1)],
    'courtesy':   [('ভদ্র', 3), ('শিষ্টাচার', 4), ('অভিবাদন', 4), ('নমস্কার', 4), ('ধন্যবাদ', 3), ('বিনয়', 4), ('হাসিমুখ', 4), ('সম্মান', 2), ('আন্তরিক', 3)],
    'ticket':     [('টিকিট', 5), ('কেস', 3), ('স্ট্যাটাস', 4), ('ওপেন', 2), ('ক্লোজ', 3), ('রেফারেন্স নম্বর', 4), ('অনুরোধ নথিভুক্ত', 3), ('সার্ভিস রিকোয়েস্ট', 4)],
    'servicecenter': [('সার্ভিস সেন্টার', 5), ('অনুমোদিত', 3), ('সার্ভিস সেন্টারে', 5), ('হোম ভিজিট', 4), ('পিক-আপ', 4), ('ইঞ্জিনিয়ার', 3), ('ফিল্ড', 2)],
    'qtypes':     [('ওপেন-এন্ডেড', 6), ('ক্লোজড-এন্ডেড', 6), ('হ্যাঁ/না', 5), ('প্রশ্নের ধরন', 5), ('প্রোবিং', 5)],
    'agent':      [('কাস্টমার কেয়ার এক্সিকিউটিভ', 3), ('এক্সিকিউটিভ', 2), ('হেল্পডেস্ক', 3), ('কল সেন্টার', 4), ('গ্রাহক', 1), ('কাস্টমার', 1)],
    'phone':      [('ফোন', 3), ('কল', 2), ('টেলিফোন', 4), ('ইনবাউন্ড', 4), ('আউটবাউন্ড', 4), ('হোল্ড', 3), ('কল ট্রান্সফার', 4), ('স্ক্রিপ্ট', 3)],
    'target':     [('লক্ষ্য', 3), ('উদ্দেশ্য', 3), ('কেপিআই', 4), ('KPI', 4), ('টার্গেট', 4), ('ফলাফল', 2)],
    'career':     [('কর্মজীবন', 4), ('ক্যারিয়ার', 4), ('চাকরি', 3), ('পদোন্নতি', 4), ('কাজের সুযোগ', 4), ('নিয়োগ', 3), ('অ্যাপ্রেন্টিস', 4), ('স্বনিযুক্তি', 4), ('জব', 2)],
    'repair':     [('মেরামত', 4), ('রিপেয়ার', 4), ('টেকনিশিয়ান', 4), ('সারানো', 4), ('যন্ত্রপাতি', 2), ('খুলে', 2)],
    'erp':        [('ইআরপি', 5), ('ERP', 5), ('সিআরএম', 5), ('CRM', 5), ('ডেটাবেস', 4), ('নথিভুক্ত', 3), ('রেকর্ড', 2), ('এন্ট্রি', 3), ('সফটওয়্যারে', 3), ('কম্পিউটারে', 2), ('তথ্য', 1)],
    'speech':     [('উপস্থাপনা', 4), ('উচ্চারণ', 4), ('কণ্ঠস্বর', 4), ('ভাষা', 2), ('ইংরেজি', 3), ('বাক্য', 2), ('বলার', 2), ('ব্যাখ্যা', 2), ('কথোপকথন', 2), ('যোগাযোগ', 1)],
    'question':   [('প্রশ্ন', 2), ('জিজ্ঞাসা', 3), ('জানতে চাওয়া', 3), ('কৌতূহল', 4), ('উত্তর', 1), ('QRC', 4), ('কিউআরসি', 4), ('অনুসন্ধান', 3)],
    'team':       [('দলগত', 4), ('টিম', 4), ('সহকর্মী', 3), ('আলোচনা', 2), ('সহযোগিতা', 3), ('সমন্বয়', 2)],
    'feedback':   [('ফিডব্যাক', 5), ('মতামত', 4), ('সন্তুষ্টি', 4), ('রেটিং', 4), ('রিভিউ', 4), ('স্কোরকার্ড', 4), ('গুণমান', 3), ('কোয়ালিটি', 3)],
    'components': [('কম্পোনেন্ট', 4), ('যন্ত্রাংশ', 4), ('সার্কিট', 4), ('রেজিস্টর', 5), ('ক্যাপাসিটর', 5), ('চিপ', 4), ('বোর্ড', 3), ('হার্ডওয়্যার', 3), ('উপাদান', 2)],
    'warning':    [('বিপদ', 3), ('ঝুঁকি', 3), ('সতর্ক', 3), ('দুর্ঘটনা', 3), ('বিপজ্জনক', 4), ('হ্যাজার্ড', 4), ('নিরাপত্তা', 1), ('সাবধান', 3)],
    'checklist':  [('চেকলিস্ট', 5), ('তালিকা', 2), ('SOP', 4), ('মূল্যায়ন', 2), ('ধাপ', 1), ('প্রক্রিয়া', 1), ('ফর্ম', 3)],
    'digital':    [('ডিজিটাল', 4), ('অনলাইন', 3), ('ইন্টারনেট', 4), ('স্মার্টফোন', 4), ('অ্যাপ', 3), ('ভিডিও মিটিং', 4), ('ভার্চুয়াল', 4), ('সাইবার', 3)],
    'electric':   [('বিদ্যুৎ', 3), ('বৈদ্যুতিক', 4), ('শক', 4), ('ভোল্টেজ', 3), ('সকেট', 4), ('তার', 1), ('আর্থিং', 5), ('শর্ট সার্কিট', 5)],
    'clock':      [('সময়', 1), ('টি-এ-টি', 5), ('TAT', 5), ('এস-এল-এ', 5), ('SLA', 5), ('সময়সীমা', 4), ('দেরি', 3), ('সময়মতো', 3), ('সময় ব্যবস্থাপনা', 5)],
    'privacy':    [('গোপনীয়', 5), ('প্রাইভেসি', 5), ('পাসওয়ার্ড', 5), ('ওটিপি', 5), ('OTP', 5), ('ব্যক্তিগত তথ্য', 5), ('সুরক্ষিত', 3), ('ডেটা সুরক্ষা', 5)],
    'fire':       [('আগুন', 5), ('অগ্নি', 5), ('এক্সটিংগুইশার', 6), ('ফায়ার', 5), ('ধোঁয়া', 4), ('PASS', 5)],
    'office':     [('অফিস', 3), ('প্রতিষ্ঠান', 2), ('কর্মক্ষেত্র', 2), ('হোস্ট', 3), ('নীতি', 2), ('ডেস্ক', 3)],
    'eco':        [('পরিবেশ', 4), ('শক্তি সাশ্রয়', 5), ('অপচয়', 3), ('টেকসই', 4), ('দূষণ', 4), ('সবুজ', 3)],
    'escalation': [('এস্ক্যালেশন', 6), ('এসক্যালেশন', 6), ('এসকেলেশন', 6), ('এস্ক্যালেট', 6), ('সুপারভাইজার', 3), ('উচ্চতর', 3), ('ঊর্ধ্বতন', 3)],
    'ppe':        [('পিপিই', 6), ('PPE', 6), ('হেলমেট', 5), ('গ্লাভস', 5), ('দস্তানা', 5), ('সুরক্ষা সরঞ্জাম', 5), ('মাস্ক', 3), ('সেফটি', 2)],
    'printer':    [('প্রিন্টার', 6), ('প্রিন্ট', 3), ('কার্ট্রিজ', 5), ('পেপার জ্যাম', 6), ('স্ক্যানার', 4)],
    'recycle':    [('ই-বর্জ্য', 6), ('বর্জ্য', 4), ('রিসাইকেল', 5), ('পুনর্ব্যবহার', 5), ('ব্যাটারি', 3), ('ই-ওয়েস্ট', 6)],
    'justice':    [('সমতা', 5), ('অধিকার', 3), ('বৈষম্য', 5), ('লিঙ্গ', 4), ('প্রতিবন্ধী', 4), ('ন্যায্য', 4), ('সাংবিধান', 4), ('সংবেদনশীল', 3)],
    'handshake':  [('চুক্তি', 2), ('সম্পর্ক', 2), ('বিশ্বাস', 3), ('কর্পোরেট', 3), ('ব্যবসা', 2), ('জনসংযোগ', 4), ('ইনসেনটিভ', 3)],
    'resume':     [('বায়োডাটা', 6), ('বায়োডেটা', 6), ('রেজিউমে', 6), ('CV', 5), ('ইন্টারভিউ', 5), ('সাক্ষাৎকার', 5)],
    'industry':   [('শিল্প', 3), ('সেক্টর', 3), ('খাত', 3), ('কারখানা', 5), ('উৎপাদন', 4), ('অর্থনীতি', 3)],
    'exit':       [('জরুরি নির্গমন', 6), ('এক্সিট', 5), ('ইভাকুয়েশন', 6), ('সরিয়ে নেওয়া', 4), ('অ্যালার্ম', 4), ('সমাবেশস্থল', 5), ('মক ড্রিল', 5)],
    'lifting':    [('ভারী', 4), ('তোলা', 3), ('তোলার', 3), ('বহন', 3), ('কোমর', 4), ('ভঙ্গি', 3)],
    'logbook':    [('লগবুক', 6), ('ডায়েরি', 5), ('দৈনিক', 2), ('সাপ্তাহিক', 2), ('লিখে রাখ', 4), ('রিপোর্ট লেখা', 4), ('উপস্থিতি', 3)],
    'firstaid':   [('প্রাথমিক চিকিৎসা', 6), ('ফার্স্ট এইড', 6), ('ব্যান্ডেজ', 5), ('আঘাত', 3), ('কাটা', 2), ('পোড়া', 3), ('মচকানো', 5)],
    'heart':      [('সিপিআর', 6), ('CPR', 6), ('হৃদ', 4), ('শ্বাস', 3), ('অজ্ঞান', 4), ('বুকে চাপ', 6)],
    'trainer':    [('প্রশিক্ষক', 3), ('প্রশিক্ষণ', 2), ('ক্লাস', 3), ('শেখানো', 3), ('শ্রেণিকক্ষ', 4), ('মেন্টর', 3)],
    'puzzle':     [('দক্ষতা', 1), ('সমস্যা', 1), ('সমাধানের উপায়', 3), ('চিন্তা', 2), ('বিশ্লেষণ', 3), ('সিদ্ধান্ত', 3)],
}

import re as _re
_RX = {}
def _count(kw, text):
    """শব্দের শুরু থেকে মিল (যেমন 'রেটিং' যেন 'অপারেটিং'-এর ভেতরে না মেলে)"""
    r = _RX.get(kw)
    if r is None: r = _RX[kw] = _re.compile(r'(?<![\u0980-\u09FFA-Za-z])' + _re.escape(kw))
    return len(r.findall(text))

def pick(text, context='', prev=None, prev2=None):
    """লেখা ও প্রসঙ্গ (সেশনের শিরোনাম) পড়ে সবচেয়ে মানানসই কার্টুন; পরপর একই কার্টুন এড়ানো"""
    sc = {}
    for tag, kws in KEYS.items():
        v = 0.0
        for kw, w in kws:
            n = _count(kw, text)
            if n: v += w * (1 + 0.3 * (n - 1))
            if context and _count(kw, context): v += w * 0.6
        if v: sc[tag] = v
    if not sc: return None
    for t in list(sc):
        if t == prev: sc[t] *= 0.55
        elif t == prev2: sc[t] *= 0.8
    return max(sc, key=sc.get)

def best_kw(tag, text):
    """কথায় যে শব্দটির জন্য এই কার্টুন এসেছে (চিপে দেখানোর জন্য)"""
    best = None; bw = 0
    for kw, w in KEYS.get(tag, []):
        if w >= 3 and _count(kw, text) and (w > bw or (w == bw and len(kw) > len(best or ''))): best, bw = kw, w
    return best

def scene(tag):
    f = SCENES.get(tag)
    if not f: return None
    bg, parts = f()
    return svg(bg), parts
