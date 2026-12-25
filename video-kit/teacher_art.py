#!/usr/bin/env python3
"""কার্টুন শিক্ষক-চরিত্র (মহিলা ও পুরুষ) — নিজস্ব আঁকা SVG।
প্রতিটি চরিত্রের ভঙ্গি (pose): rest / point / wave, মুখ (mouth): 0 বন্ধ / 1 অল্প খোলা / 2 খোলা, চোখ: 0 খোলা / 1 পলক।"""

VW, VH = 560, 820
SKIN, SKIN_D, CHEEK = '#eab98d', '#d49a6c', '#f2a0a0'
INK, WHITE = '#2a1d14', '#ffffff'
LIP, TONGUE, MOUTH = '#b5484f', '#e07a7a', '#5a1f22'

PALETTE = {
    'female': {'hair': '#2b1a12', 'top': '#15803d', 'top_d': '#116632', 'accent': '#ca8a04', 'sleeve': '#15803d'},
    'male':   {'hair': '#1f1611', 'top': '#fbf6e9', 'top_d': '#e8dfc8', 'accent': '#a16207', 'sleeve': '#fbf6e9', 'vest': '#166534'},
}

def eyes(blink):
    if blink:
        return (f'<path d="M226 300q18 12 36 0M298 300q18 12 36 0" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    e = ''
    for cx in (244, 316):
        e += (f'<ellipse cx="{cx}" cy="298" rx="19" ry="23" fill="{WHITE}"/>'
              f'<circle cx="{cx+2}" cy="301" r="12" fill="{INK}"/><circle cx="{cx+6}" cy="295" r="4.5" fill="{WHITE}"/>')
    return e

def mouth(m):
    if m == 0:
        return f'<path d="M256 362q24 18 48 0" fill="none" stroke="{LIP}" stroke-width="7" stroke-linecap="round"/>'
    if m == 1:
        return (f'<path d="M256 358q24 6 48 0q-4 24-24 24t-24-24z" fill="{MOUTH}" stroke="{LIP}" stroke-width="5" stroke-linejoin="round"/>'
                f'<path d="M266 374q14-8 28 0q-6 6-14 6t-14-6z" fill="{TONGUE}"/>')
    return (f'<path d="M252 354q28 6 56 0q0 44-28 44t-28-44z" fill="{MOUTH}" stroke="{LIP}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M258 357q22 5 44 0v7q-22 5-44 0z" fill="{WHITE}"/>'
            f'<path d="M264 386q16-10 32 0q-6 10-16 10t-16-10z" fill="{TONGUE}"/>')

def arm(side, pose, c):
    """side: 'L' (ছবির বাঁ দিকের হাত) বা 'R'; pose অনুযায়ী অবস্থান"""
    sl, sk = c['sleeve'], SKIN
    if side == 'L':
        if pose == 'point':   # বোর্ডের দিকে নির্দেশ
            return (f'<path d="M180 500q-70 20-108-40" fill="none" stroke="{sl}" stroke-width="54" stroke-linecap="round"/>'
                    f'<path d="M66 452l-58-92" stroke="#7c5a2e" stroke-width="9" stroke-linecap="round"/><circle cx="8" cy="360" r="7" fill="#ca8a04"/>'
                    f'<circle cx="68" cy="452" r="24" fill="{sk}"/><path d="M52 440q10-14 26-8" fill="none" stroke="{SKIN_D}" stroke-width="5" stroke-linecap="round"/>')
        return (f'<path d="M180 500q-36 80-30 190" fill="none" stroke="{sl}" stroke-width="54" stroke-linecap="round"/>'
                f'<circle cx="152" cy="700" r="25" fill="{sk}"/>')
    if pose == 'wave':
        return (f'<path d="M380 500q80 0 96-110" fill="none" stroke="{sl}" stroke-width="54" stroke-linecap="round"/>'
                f'<g transform="rotate(-12 478 360)"><rect x="452" y="318" width="52" height="58" rx="22" fill="{sk}"/>'
                + ''.join(f'<rect x="{454+i*13}" y="{292 if i in (1,2) else 298}" width="11" height="40" rx="5.5" fill="{sk}"/>' for i in range(4)) +
                f'<rect x="432" y="338" width="34" height="12" rx="6" fill="{sk}" transform="rotate(-30 448 344)"/></g>')
    return (f'<path d="M380 500q36 80 30 190" fill="none" stroke="{sl}" stroke-width="54" stroke-linecap="round"/>'
            f'<circle cx="408" cy="700" r="25" fill="{sk}"/>')

def podium():
    return ('<path d="M70 712q0-22 22-22h376q22 0 22 22v108H70z" fill="#14532d"/>'
            '<rect x="70" y="716" width="420" height="14" fill="#ca8a04"/>'
            '<circle cx="280" cy="780" r="30" fill="#166534" stroke="#fde68a" stroke-width="4"/>'
            '<path d="M264 784a16 16 0 0 1 32 0" fill="none" stroke="#fde68a" stroke-width="5"/>'
            '<rect x="259" y="782" width="8" height="12" rx="3" fill="#fde68a"/><rect x="293" y="782" width="8" height="12" rx="3" fill="#fde68a"/>')

def teacher(kind, pose='rest', m=0, blink=0):
    c = PALETTE[kind]
    s = []
    # পেছনের চুল
    if kind == 'female':
        s.append(f'<path d="M150 300q-10-170 130-170t130 170q12 120-30 220H180q-42-100-30-220z" fill="{c["hair"]}"/>')
    # দেহ
    if kind == 'female':
        s.append(f'<path d="M150 520q10-50 70-60h120q60 10 70 60l20 300H130z" fill="{c["top"]}"/>'
                 f'<path d="M232 462l48 66 48-66" fill="{c["top_d"]}"/>'
                 f'<path d="M200 470q40 90 10 350h-50q20-200 40-350z" fill="{c["accent"]}"/>'   # ওড়না
                 f'<path d="M340 462q40 4 58 30" fill="none" stroke="{c["accent"]}" stroke-width="18" stroke-linecap="round"/>')
    else:
        s.append(f'<path d="M150 520q10-50 70-60h120q60 10 70 60l20 300H130z" fill="{c["top"]}"/>'
                 f'<path d="M176 500q4-28 44-36l60 70 60-70q40 8 44 36l16 320H160z" fill="{c["vest"]}"/>'
                 f'<path d="M240 458l40 54 40-54-8-8-32 38-32-38z" fill="{WHITE}"/>'
                 f'<path d="M272 512h16l8 120-16 22-16-22z" fill="{c["accent"]}"/>'
                 f'<circle cx="280" cy="680" r="5" fill="#fde68a"/><circle cx="280" cy="720" r="5" fill="#fde68a"/>')
    # গলা
    s.append(f'<path d="M248 400h64v66q-32 18-64 0z" fill="{SKIN_D}"/>')
    # হাত (মাথার আগে, যাতে wave হাত মাথার পাশে থাকে)
    s.append(arm('L', pose, c)); s.append(arm('R', pose, c))
    # কান
    s.append(f'<ellipse cx="166" cy="310" rx="20" ry="28" fill="{SKIN}"/><ellipse cx="394" cy="310" rx="20" ry="28" fill="{SKIN}"/>')
    if kind == 'female':
        s.append(f'<circle cx="166" cy="344" r="9" fill="{c["accent"]}"/><circle cx="394" cy="344" r="9" fill="{c["accent"]}"/>')
    # মাথা
    s.append(f'<path d="M168 290q0-128 112-128t112 128q0 96-58 120-26 10-54 10t-54-10q-58-24-58-120z" fill="{SKIN}"/>')
    # সামনের চুল
    if kind == 'female':
        s.append(f'<path d="M164 292q-4-150 116-150t116 150q-40-60-118-84-38 46-114 84z" fill="{c["hair"]}"/>'
                 f'<circle cx="280" cy="128" r="44" fill="{c["hair"]}"/>'
                 f'<path d="M244 120q36-20 72 0" fill="none" stroke="{c["accent"]}" stroke-width="8" stroke-linecap="round"/>')
    else:
        s.append(f'<path d="M166 270q-6-124 114-124 104 0 116 110-30-50-84-54 6 22-18 32-30-40-92-10-30 16-36 46z" fill="{c["hair"]}"/>')
    # ভ্রু
    s.append(f'<path d="M222 262q22-12 42-2M296 260q20-10 42 2" fill="none" stroke="{c["hair"]}" stroke-width="8" stroke-linecap="round"/>')
    s.append(eyes(blink))
    if kind == 'male':   # চশমা
        s.append(f'<g fill="none" stroke="{INK}" stroke-width="6"><circle cx="244" cy="300" r="32"/><circle cx="316" cy="300" r="32"/>'
                 f'<path d="M276 300h8M212 296l-40-8M348 296l40-8"/></g>')
    # নাক, গাল, মুখ
    s.append(f'<path d="M280 312q-8 22 0 30" fill="none" stroke="{SKIN_D}" stroke-width="6" stroke-linecap="round"/>')
    s.append(f'<circle cx="214" cy="344" r="16" fill="{CHEEK}" opacity=".55"/><circle cx="346" cy="344" r="16" fill="{CHEEK}" opacity=".55"/>')
    s.append(mouth(m))
    s.append(podium())
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="{VW}" height="{VH}">{"".join(s)}</svg>'

POSES = ('rest', 'point', 'wave')
STATES = [(p, m, b) for p in POSES for m in (0, 1, 2) for b in (0, 1)]

def sheet_html(kind):
    """সব অবস্থা এক পাতায় গ্রিডে (৬ কলাম) — একবারের স্ক্রিনশটে সব ফ্রেম"""
    cells = ''.join(f'<div style="width:{VW}px;height:{VH}px">{teacher(kind, p, m, b)}</div>' for p, m, b in STATES)
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{margin:0;padding:0}}html,body{{background:transparent}}'
            f'body{{display:grid;grid-template-columns:repeat(6,{VW}px);width:{VW*6}px}}</style></head><body>{cells}</body></html>')

# ---------------------------------------------------------------- শিক্ষার্থী-চরিত্র (ডেস্কে বসা, ল্যাপটপসহ)
SPAL = {
    'female': {'hair': '#2b1a12', 'top': '#be185d', 'top_d': '#9d174d', 'band': '#fde68a', 'sleeve': '#be185d'},
    'male':   {'hair': '#241811', 'top': '#a16207', 'top_d': '#854d0e', 'band': '#fde68a', 'sleeve': '#a16207'},
}
SNAME = {'female': 'রিয়া', 'male': 'অর্ক'}

def s_arm(side, pose, c):
    sl = c['sleeve']
    if side == 'R' and pose == 'raise':     # হাত তুলে প্রশ্ন
        return (f'<path d="M380 500q78-6 84-150" fill="none" stroke="{sl}" stroke-width="50" stroke-linecap="round"/>'
                f'<g transform="rotate(-6 466 320)"><rect x="440" y="290" width="50" height="56" rx="22" fill="{SKIN}"/>'
                + ''.join(f'<rect x="{442+i*12}" y="{258 if i in (1,2) else 266}" width="11" height="42" rx="5.5" fill="{SKIN}"/>' for i in range(4)) +
                f'<rect x="420" y="312" width="32" height="12" rx="6" fill="{SKIN}" transform="rotate(-35 436 318)"/></g>')
    if side == 'L': return f'<path d="M180 500q-34 80 30 160" fill="none" stroke="{sl}" stroke-width="50" stroke-linecap="round"/>'
    return f'<path d="M380 500q34 80-30 160" fill="none" stroke="{sl}" stroke-width="50" stroke-linecap="round"/>'

def desk():
    return ('<rect x="30" y="652" width="500" height="168" rx="10" fill="#7a4a1d"/>'
            '<rect x="20" y="640" width="520" height="26" rx="8" fill="#a16207"/>'
            '<rect x="64" y="540" width="190" height="108" rx="10" fill="#d6dccb" stroke="#4b5a45" stroke-width="5"/>'
            '<circle cx="159" cy="592" r="20" fill="#15803d"/><path d="M147 596a12 12 0 0 1 24 0" fill="none" stroke="#fff" stroke-width="4"/>'
            '<rect x="40" y="644" width="238" height="10" rx="4" fill="#4b5a45"/>'
            '<rect x="340" y="610" width="120" height="34" rx="6" fill="#fff" stroke="#b8c9a6" stroke-width="3"/>'
            '<path d="M352 622h96M352 632h70" stroke="#9fb38c" stroke-width="4"/>')

def student(kind, pose='rest', m=0, blink=0):
    c = SPAL[kind]; s = []
    if kind == 'female':
        s.append(f'<path d="M156 300q-8-160 124-160t124 160q8 130-24 200H180q-32-70-24-200z" fill="{c["hair"]}"/>')
    s.append(f'<path d="M164 520q10-48 66-58h100q56 10 66 58l14 300H150z" fill="{c["top"]}"/>'
             f'<path d="M236 462l44 58 44-58" fill="#fff"/><path d="M250 466l30 40 30-40" fill="{c["top_d"]}"/>'
             f'<path d="M244 468l36 92 36-92" fill="none" stroke="#166534" stroke-width="6"/>'
             f'<rect x="256" y="556" width="48" height="62" rx="7" fill="#fff" stroke="#166534" stroke-width="4"/>'
             f'<rect x="256" y="556" width="48" height="16" rx="5" fill="#15803d"/><circle cx="280" cy="590" r="9" fill="{c["top"]}"/>')
    s.append(f'<path d="M250 400h60v64q-30 16-60 0z" fill="{SKIN_D}"/>')
    s.append(s_arm('L', pose, c)); s.append(s_arm('R', pose, c))
    s.append(f'<ellipse cx="168" cy="310" rx="19" ry="27" fill="{SKIN}"/><ellipse cx="392" cy="310" rx="19" ry="27" fill="{SKIN}"/>')
    s.append(f'<path d="M170 292q0-124 110-124t110 124q0 94-56 118-26 10-54 10t-54-10q-56-24-56-118z" fill="{SKIN}"/>')
    if kind == 'female':
        s.append(f'<path d="M166 296q-2-146 114-146t114 146q-30-70-114-92-80 22-114 92z" fill="{c["hair"]}"/>'
                 f'<path d="M184 214q96-62 192 0" fill="none" stroke="{c["band"]}" stroke-width="12" stroke-linecap="round"/>'
                 f'<circle cx="166" cy="346" r="7" fill="{c["band"]}"/><circle cx="394" cy="346" r="7" fill="{c["band"]}"/>')
    else:
        s.append(f'<path d="M168 280q-10-128 112-130 60-2 90 26l14-18 6 34q16 26 12 72-22-58-70-64l-6 20-18-26-24 26-12-22-30 24-10-20q-40 30-64 78z" fill="{c["hair"]}"/>')
    s.append(f'<path d="M222 264q22-12 42-2M296 262q20-10 42 2" fill="none" stroke="{c["hair"]}" stroke-width="8" stroke-linecap="round"/>')
    s.append(eyes(blink))
    s.append(f'<path d="M280 314q-8 20 0 28" fill="none" stroke="{SKIN_D}" stroke-width="6" stroke-linecap="round"/>')
    s.append(f'<circle cx="214" cy="346" r="16" fill="{CHEEK}" opacity=".6"/><circle cx="346" cy="346" r="16" fill="{CHEEK}" opacity=".6"/>')
    s.append(mouth(m))
    s.append(desk())
    s.append(f'<circle cx="214" cy="652" r="23" fill="{SKIN}"/>')
    if pose != 'raise': s.append(f'<circle cx="346" cy="652" r="23" fill="{SKIN}"/>')
    else: s.append(f'<path d="M380 500" />')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="{VW}" height="{VH}">{"".join(s)}</svg>'

S_POSES = ('rest', 'raise')
S_STATES = [(p, m, b) for p in S_POSES for m in (0, 1, 2) for b in (0, 1)]

def student_sheet_html(kind):
    cells = ''.join(f'<div style="width:{VW}px;height:{VH}px">{student(kind, p, m, b)}</div>' for p, m, b in S_STATES)
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{margin:0;padding:0}}html,body{{background:transparent}}'
            f'body{{display:grid;grid-template-columns:repeat(6,{VW}px);width:{VW*6}px}}</style></head><body>{cells}</body></html>')
