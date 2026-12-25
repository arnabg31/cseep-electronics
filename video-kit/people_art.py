# -*- coding: utf-8 -*-
"""আধা-রিয়েলিস্টিক শিক্ষক ও শিক্ষার্থী (SVG) — teacher_art.py-এর মতোই ব্যবহার:
teacher(kind, pose, m, blink), student(kind, pose, m, blink)
kind: 'female' / 'male';  m: মুখ ০ (বন্ধ) ১ (একটু খোলা) ২ (খোলা);  blink: ১ = চোখ বন্ধ"""

VW, VH = 560, 820
POSES = ('rest', 'point', 'wave')
STATES = [(p, m, b) for p in POSES for m in (0, 1, 2) for b in (0, 1)]
S_POSES = ('rest', 'raise')
S_STATES = [(p, m, b) for p in S_POSES for m in (0, 1, 2) for b in (0, 1)]
SNAME = {'female': 'রিয়া', 'male': 'অর্ক'}

# ---------------------------------------------------------------- রঙ
PEOPLE = {
    't_female': dict(sk=('#f2c9a3', '#dea57d', '#bf8160'), skd='#a8694a', hair=('#3b2619', '#160d08'), hl='#6b4630',
                     lip=('#a8454f', '#c4646b'), iris=('#6a4426', '#2a170c')),
    't_male':   dict(sk=('#e9b88f', '#cf9670', '#ad7352'), skd='#94583c', hair=('#2f2118', '#120b07'), hl='#7d6a5e',
                     lip=('#9a5552', '#b06a65'), iris=('#5a3a22', '#21120a')),
    's_female': dict(sk=('#f4cfab', '#e2ac85', '#c58866'), skd='#ad6f50', hair=('#2e1d13', '#120a06'), hl='#5e3d28',
                     lip=('#b5505c', '#d07580'), iris=('#5f3c21', '#24140a')),
    's_male':   dict(sk=('#ecbd94', '#d49c76', '#b27a58'), skd='#9a5e42', hair=('#261911', '#0e0805'), hl='#4d3424',
                     lip=('#a05e58', '#b9766f'), iris=('#583921', '#1f1109')),
}

def defs(p, c):
    return (f'<defs>'
            f'<radialGradient id="{p}sk" cx=".42" cy=".38" r=".75"><stop offset="0" stop-color="{c["sk"][0]}"/><stop offset=".62" stop-color="{c["sk"][1]}"/><stop offset="1" stop-color="{c["sk"][2]}"/></radialGradient>'
            f'<linearGradient id="{p}nk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["sk"][2]}"/><stop offset="1" stop-color="{c["sk"][1]}"/></linearGradient>'
            f'<linearGradient id="{p}arm" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c["sk"][2]}"/><stop offset=".5" stop-color="{c["sk"][1]}"/><stop offset="1" stop-color="{c["sk"][2]}"/></linearGradient>'
            f'<linearGradient id="{p}hr" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="{c["hair"][0]}"/><stop offset="1" stop-color="{c["hair"][1]}"/></linearGradient>'
            f'<radialGradient id="{p}ir" cx=".45" cy=".4" r=".6"><stop offset="0" stop-color="{c["iris"][0]}"/><stop offset="1" stop-color="{c["iris"][1]}"/></radialGradient>'
            f'<radialGradient id="{p}bl" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#e4806f" stop-opacity=".38"/><stop offset="1" stop-color="#e4806f" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="{p}gr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1c9150"/><stop offset=".55" stop-color="#15803d"/><stop offset="1" stop-color="#0f5130"/></linearGradient>'
            f'<linearGradient id="{p}gd" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#b9850f"/><stop offset=".5" stop-color="#f1c24b"/><stop offset="1" stop-color="#b9850f"/></linearGradient>'
            f'<linearGradient id="{p}pd" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0f3d22"/><stop offset=".45" stop-color="#1b6b3a"/><stop offset="1" stop-color="#0c331c"/></linearGradient>'
            f'<linearGradient id="{p}wd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b98a4e"/><stop offset="1" stop-color="#7a5128"/></linearGradient>'
            f'<linearGradient id="{p}sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".22"/><stop offset=".35" stop-color="#000" stop-opacity="0"/><stop offset=".7" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></linearGradient>'
            f'<linearGradient id="{p}fs" x1="0" y1="0" x2="1" y2=".25"><stop offset=".5" stop-color="{c["skd"]}" stop-opacity="0"/><stop offset="1" stop-color="{c["skd"]}" stop-opacity=".45"/></linearGradient>'
            f'<filter id="{p}b3" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>'
            f'<filter id="{p}b7" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="7"/></filter>'
            f'<filter id="{p}b14" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>'
            f'<linearGradient id="{p}lp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["lip"][0]}"/><stop offset="1" stop-color="{c["lip"][1]}"/></linearGradient>'
            f'<clipPath id="{p}eL"><path d="M233 215Q241 205 251 205Q262 206 268 214Q259 222 249 222Q239 221 233 215Z"/></clipPath>'
            f'</defs>')

# ---------------------------------------------------------------- মুখ
def eye(p, c, blink, mirror=False):
    tr = ' transform="translate(560 0) scale(-1 1)"' if mirror else ''
    if blink:
        return (f'<g{tr}><path d="M233 215Q241 205 251 205Q262 206 268 214Q259 222 249 222Q239 221 233 215Z" fill="url(#{p}sk)"/>'
                f'<path d="M233 214Q250 222 268 213" fill="none" stroke="#24150d" stroke-width="3" stroke-linecap="round"/>'
                f'<path d="M238 217l-2 4M245 219l-1 4M252 219l0 4" stroke="#24150d" stroke-width="1.4" stroke-linecap="round"/>'
                f'<path d="M236 207Q250 199 266 207" fill="none" stroke="{c["skd"]}" stroke-width="1.4" opacity=".5"/></g>')
    ix = 249 if mirror else 251
    return (f'<g{tr}><path d="M233 215Q241 205 251 205Q262 206 268 214Q259 222 249 222Q239 221 233 215Z" fill="#f7f1ea"/>'
            f'<g clip-path="url(#{p}eL)"><circle cx="{ix}" cy="213.5" r="7.8" fill="url(#{p}ir)"/><circle cx="{ix}" cy="213.5" r="3.5" fill="#0d0705"/>'
            f'<path d="M233 209Q250 203 268 210L268 205L233 205Z" fill="#000" opacity=".12"/></g>'
            f'<circle cx="{ix + 2.6}" cy="210.6" r="1.9" fill="#fff"/>'
            f'<path d="M231 215Q241 203 251 203.5Q263 204.5 269.5 213" fill="none" stroke="#21130b" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M233 214.5l-5-3.5M236.5 210.5l-4-4" stroke="#21130b" stroke-width="1.6" stroke-linecap="round"/>'
            f'<path d="M236 217.5Q249 223.5 266 215.5" fill="none" stroke="#7d4e36" stroke-width="1" opacity=".55"/>'
            f'<path d="M236 207Q250 198 266 206.5" fill="none" stroke="{c["skd"]}" stroke-width="1.4" opacity=".45"/></g>')

def mouth(p, c, m, male=False):
    up, lo = c['lip']
    if m == 0:
        return (f'<path d="M258 279Q269 272.5 280 275.5Q291 272.5 302 279Q291 281.5 280 281Q269 281.5 258 279Z" fill="{up}"/>'
                f'<path d="M260 280Q280 292 300 280Q280 285.5 260 280Z" fill="{lo}"/>'
                f'<path d="M256.5 279Q280 284.5 303.5 279" fill="none" stroke="#6e2b30" stroke-width="1.6" stroke-linecap="round"/>'
                f'<ellipse cx="282" cy="285" rx="7" ry="1.6" fill="#fff" opacity=".22"/>')
    if m == 1:
        return (f'<path d="M259 279Q280 275 301 279Q280 294 259 279Z" fill="#4a1a1e"/>'
                f'<path d="M265 279.6Q280 277.2 295 279.6L293.5 283Q280 281.2 266.5 283Z" fill="#f5efe8"/>'
                f'<path d="M257 279Q269 271 280 274Q291 271 303 279Q280 276.5 257 279Z" fill="{up}"/>'
                f'<path d="M260 281.5Q280 297 300 281.5Q280 291.5 260 281.5Z" fill="{lo}"/>')
    return (f'<path d="M258 279Q280 273 302 279Q281 305 258 279Z" fill="#3f1418"/>'
            f'<ellipse cx="280" cy="294" rx="11" ry="4.5" fill="#c35a62"/>'
            f'<path d="M265 279.4Q280 276.6 295 279.4L293.5 284Q280 281.8 266.5 284Z" fill="#f5efe8"/>'
            f'<path d="M256.5 279Q269 270.5 280 273.5Q291 270.5 303.5 279Q280 276 256.5 279Z" fill="{up}"/>'
            f'<path d="M261 286Q280 307 299 286Q280 300 261 286Z" fill="{lo}"/>')

def face(p, c, m, blink, male=False, young=False):
    s = []
    if male:
        shape = 'M280 116C334 116 362 160 360 214C359 252 350 282 326 302C312 313 296 318 280 318C264 318 248 313 234 302C210 282 201 252 200 214C198 160 226 116 280 116Z'
    else:
        shape = 'M280 118C330 118 358 160 356 215C354 262 330 300 296 312C288 315 272 315 264 312C230 300 206 262 204 215C202 160 230 118 280 118Z'
    s.append(f'<ellipse cx="{198 if male else 202}" cy="226" rx="12" ry="22" fill="{c["sk"][1]}"/><ellipse cx="{362 if male else 358}" cy="226" rx="12" ry="22" fill="{c["sk"][2]}"/>')
    s.append(f'<path d="{shape}" fill="url(#{p}sk)"/>')
    s.append(f'<path d="{shape}" fill="url(#{p}fs)"/>')
    d = c['skd']
    s.append(f'<clipPath id="{p}fc"><path d="{shape}"/></clipPath><g clip-path="url(#{p}fc)">'
             f'<ellipse cx="200" cy="230" rx="26" ry="90" fill="{d}" opacity=".45" filter="url(#{p}b14)"/>'
             f'<ellipse cx="362" cy="230" rx="30" ry="95" fill="{d}" opacity=".55" filter="url(#{p}b14)"/>'
             f'<ellipse cx="250" cy="214" rx="28" ry="15" fill="{d}" opacity=".28" filter="url(#{p}b7)"/>'
             f'<ellipse cx="310" cy="214" rx="28" ry="15" fill="{d}" opacity=".3" filter="url(#{p}b7)"/>'
             f'<ellipse cx="278" cy="152" rx="46" ry="22" fill="#fff" opacity=".2" filter="url(#{p}b14)"/>'
             f'<ellipse cx="236" cy="246" rx="22" ry="12" fill="#fff" opacity=".2" filter="url(#{p}b7)"/>'
             f'<ellipse cx="324" cy="246" rx="20" ry="11" fill="#fff" opacity=".12" filter="url(#{p}b7)"/>'
             f'<ellipse cx="292" cy="{318 if male else 314}" rx="80" ry="22" fill="{d}" opacity=".45" filter="url(#{p}b7)"/>'
             f'<ellipse cx="294" cy="240" rx="8" ry="22" fill="{d}" opacity=".35" filter="url(#{p}b3)"/>'
             f'<ellipse cx="280" cy="300" rx="18" ry="7" fill="#fff" opacity=".14" filter="url(#{p}b3)"/>'
             + (f'<ellipse cx="280" cy="292" rx="52" ry="26" fill="#3a2a22" opacity=".16" filter="url(#{p}b7)"/>' if male else '') +
             f'</g>')
    s.append(f'<ellipse cx="238" cy="252" rx="22" ry="14" fill="url(#{p}bl)"/><ellipse cx="322" cy="252" rx="22" ry="14" fill="url(#{p}bl)"/>')
    # ভুরু
    bw = 1.45 if male else 1.0
    s.append(f'<path d="M227 {197 - 2*bw}Q244 {183 - 3*bw} 268 189Q247 {188 + 2*bw} 229 {200 + bw}Z" fill="{c["hair"][0]}"/>'
             f'<path d="M333 {197 - 2*bw}Q316 {183 - 3*bw} 292 189Q313 {188 + 2*bw} 331 {200 + bw}Z" fill="{c["hair"][0]}"/>')
    if not male:
        s.append(f'<ellipse cx="250" cy="205" rx="20" ry="7" fill="#8a5a3c" opacity=".35" filter="url(#{p}b3)"/><ellipse cx="310" cy="205" rx="20" ry="7" fill="#8a5a3c" opacity=".35" filter="url(#{p}b3)"/>')
    brow = ''.join(f'<path d="M{230+i*4} {196-i*0.9 + (i>6)*(i-6)*1.2}l{3} {-3}" stroke="{c["hl"]}" stroke-width="1" opacity=".6"/>' for i in range(9))
    s.append(brow + f'<g transform="translate(560 0) scale(-1 1)">{brow}</g>')
    s.append(eye(p, c, blink)); s.append(eye(p, c, blink, mirror=True))
    if not blink and not male:
        lash = ''.join(f'<path d="M{x} {y}l{dx} {dy}" stroke="#1a0f09" stroke-width="1.1" stroke-linecap="round" opacity=".8"/>' for x, y, dx, dy in ((243, 204.5, -0.5, -2.8), (252, 203.8, 0.5, -3), (260, 205.5, 1.5, -2.6)))
        s.append(lash + f'<g transform="translate(560 0) scale(-1 1)">{lash}</g>')
    # নাক
    s.append(f'<path d="M285 214Q289 238 293 251" fill="none" stroke="{c["skd"]}" stroke-width="2.6" opacity=".35" stroke-linecap="round"/>'
             f'<ellipse cx="279" cy="244" rx="3" ry="9" fill="#fff" opacity=".16"/>'
             f'<path d="M267 255Q273 263 280 262Q287 263 293 255" fill="none" stroke="{c["skd"]}" stroke-width="2.2" stroke-linecap="round" opacity=".8"/>'
             f'<ellipse cx="272.5" cy="257.5" rx="3.6" ry="2" fill="#5a2c1c" opacity=".5"/><ellipse cx="287.5" cy="257.5" rx="3.6" ry="2" fill="#5a2c1c" opacity=".5"/>')
    if male and not young:   # পরিপাটি গোঁফ
        s.append(f'<path d="M258 270Q268 263 280 266Q292 263 302 270Q291 268.5 280 271Q269 268.5 258 270Z" fill="{c["hair"][0]}" opacity=".92"/>')
    if not young:
        s.append(f'<path d="M253 266Q249 276 255 284M307 266Q311 276 305 284" fill="none" stroke="{c["skd"]}" stroke-width="1.2" opacity=".18"/>')
    s.append(mouth(p, c, m, male))
    s.append(f'<ellipse cx="255" cy="280" rx="4" ry="3" fill="{d}" opacity=".45" filter="url(#{p}b3)"/><ellipse cx="305" cy="280" rx="4" ry="3" fill="{d}" opacity=".45" filter="url(#{p}b3)"/>')
    if m == 0: s.append(f'<ellipse cx="284" cy="285.5" rx="9" ry="2.2" fill="#fff" opacity=".35" filter="url(#{p}b3)"/>')
    return ''.join(s)

def neck(p, c, male=False):
    w = 30 if male else 27
    return (f'<path d="M{280-w} 288L{280-w} 352Q280 368 {280+w} 352L{280+w} 288Z" fill="url(#{p}nk)"/>'
            f'<path d="M{280-w} 296Q280 334 {280+w} 296L{280+w} 320Q280 350 {280-w} 320Z" fill="{c["skd"]}" opacity=".4"/>'
            f'<clipPath id="{p}nc"><path d="M{280-w} 288L{280-w} 352Q280 368 {280+w} 352L{280+w} 288Z"/></clipPath>'
            f'<g clip-path="url(#{p}nc)"><ellipse cx="280" cy="312" rx="{w+6}" ry="22" fill="{c["skd"]}" opacity=".55" filter="url(#{p}b7)"/>'
            f'<ellipse cx="{280+w-6}" cy="330" rx="8" ry="26" fill="{c["skd"]}" opacity=".4" filter="url(#{p}b3)"/></g>')

# ---------------------------------------------------------------- হাত
def hand(p, c, x, y, open_=False, flip=False, fist=False):
    sk = c['sk'][1]; d = c['skd']; sx = -1 if flip else 1
    if fist:
        return (f'<g transform="translate({x} {y}) scale({sx} 1)"><ellipse cx="0" cy="0" rx="17" ry="15" fill="{sk}"/>'
                f'<path d="M-12-5h22M-12 2h22M-11 9h19" stroke="{d}" stroke-width="1.5" opacity=".5"/><ellipse cx="-13" cy="-3" rx="7" ry="10" fill="{sk}"/></g>')
    if open_:
        fingers = ''.join(f'<rect x="{-15 + i*8}" y="{-44 + abs(i-1.5)*5}" width="8" height="{32 - abs(i-1.5)*4}" rx="4" fill="{sk}"/>' for i in range(4))
        return (f'<g transform="translate({x} {y}) scale({sx} 1)">{fingers}<path d="M-17-16Q-18 12 0 16Q16 12 17-16Z" fill="{sk}"/>'
                f'<path d="M-15-2Q-30-6-34-22" stroke="{sk}" stroke-width="9" stroke-linecap="round" fill="none"/>'
                f'<path d="M-9 6Q0 10 9 4" stroke="{d}" stroke-width="1.4" fill="none" opacity=".5"/></g>')
    # টেবিলে রাখা হাত
    return (f'<g transform="translate({x} {y}) scale({sx} 1)"><path d="M-22-8Q-24 10-6 12L20 10Q26 4 20-6Q6-14-22-8Z" fill="{sk}"/>'
            f'<path d="M-2-6L-2 10M6-6L7 10M13-5L14 9" stroke="{d}" stroke-width="1.3" opacity=".45"/>'
            f'<path d="M-22-6Q-30-2-28 6" stroke="{sk}" stroke-width="8" stroke-linecap="round" fill="none"/></g>')

def _seg(a, b, wa, wb):
    """সরু হয়ে আসা অংশ — দুই মাথায় গোল"""
    import math
    (x0, y0), (x1, y1) = a, b; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    return (f'M{x0+nx*wa/2:.1f} {y0+ny*wa/2:.1f}L{x1+nx*wb/2:.1f} {y1+ny*wb/2:.1f}L{x1-nx*wb/2:.1f} {y1-ny*wb/2:.1f}L{x0-nx*wa/2:.1f} {y0-ny*wa/2:.1f}Z'
            f'M{x0-wa/2:.1f} {y0:.1f}a{wa/2:.1f} {wa/2:.1f} 0 1 0 {wa:.1f} 0a{wa/2:.1f} {wa/2:.1f} 0 1 0 {-wa:.1f} 0Z'
            f'M{x1-wb/2:.1f} {y1:.1f}a{wb/2:.1f} {wb/2:.1f} 0 1 0 {wb:.1f} 0a{wb/2:.1f} {wb/2:.1f} 0 1 0 {-wb:.1f} 0Z')

def _full_sleeve(a, b, w, sleeve):
    """কনুই থেকে কবজির কাছ পর্যন্ত হাতা + সাদা শার্টের কাফ"""
    (x1, y1), (x2, y2) = a, b
    ex = x1 + (x2 - x1) * 0.8; ey = y1 + (y2 - y1) * 0.8
    cx = x1 + (x2 - x1) * 0.88; cy = y1 + (y2 - y1) * 0.88
    return (f'<path d="{_seg((x1, y1), (ex, ey), w * 0.96, w * 0.82)}" fill="{sleeve}" stroke="#0b1433" stroke-width="2.5" stroke-opacity=".55"/>'
            f'<path d="M{ex:.1f} {ey:.1f}L{cx:.1f} {cy:.1f}" stroke="#f8fafc" stroke-width="{w*0.7:.1f}" stroke-linecap="butt"/>'
            f'<path d="{_seg((x1, y1), (ex, ey), w * 0.96, w * 0.82)}" fill="#000" opacity=".1"/>')

def arm(p, c, pts, sleeve, sleeve_to, w=40):
    """কাঁধ→কনুই→কবজি — সরু হয়ে আসা বাহু, হাতা কাপড়ের মতো"""
    (x0, y0), (x1, y1), (x2, y2) = pts
    sx = x0 + (x1 - x0) * sleeve_to; sy = y0 + (y1 - y0) * sleeve_to
    up = _seg((x0, y0), (x1, y1), w, w * 0.74); fo = _seg((x1, y1), (x2, y2), w * 0.72, w * 0.56)
    sw = w * 1.18; se = (w * 0.98) if sleeve_to >= 0.98 else sw - (sw - w * 0.8) * sleeve_to
    sl = _seg((x0, y0), (sx, sy), sw, se)
    return (f'<g fill="{c["sk"][1]}" fill-rule="nonzero"><path d="{up}"/><path d="{fo}"/></g>'
            f'<path d="{fo}" fill="{c["skd"]}" opacity=".1"/>'
            f'<path d="{sl}" fill="{sleeve}" stroke="#0b1433" stroke-width="2.5" stroke-opacity=".55"/>'
            + (_full_sleeve((x1, y1), (x2, y2), w, sleeve) if sleeve_to >= 0.98 else '') +
            f'<path d="M{sx:.1f} {sy:.1f}" />')
    """কাঁধ→কনুই→কবজি; হাতা কনুই পর্যন্ত (sleeve_to ভগ্নাংশ)"""
    (x0, y0), (x1, y1), (x2, y2) = pts
    sx = x0 + (x1 - x0) * sleeve_to; sy = y0 + (y1 - y0) * sleeve_to

# ---------------------------------------------------------------- শিক্ষিকা (শাড়ি)
NAVY, NAVY_D, NAVY_L = '#1e3a8a', '#172554', '#3b5bb5'

def t_female_body(p, c, pose):
    s = []
    body = 'M252 342Q200 350 160 374Q128 392 124 440L114 640H446L436 440Q432 392 400 374Q360 350 308 342Z'
    s.append(f'<path d="{body}" fill="{NAVY}"/>')
    s.append(f'<path d="M250 342Q280 360 310 342L304 520H256Z" fill="#f8fafc"/><path d="M256 342Q280 372 304 342" fill="none" stroke="#e2e8f0" stroke-width="4"/>')
    s.append(f'<path d="M258 352Q280 380 302 352" fill="none" stroke="#e0b23c" stroke-width="2"/><circle cx="280" cy="374" r="3.5" fill="#e0b23c"/>')
    s.append(f'<path d="M250 342L226 372L262 520L240 410Q230 384 238 360Z" fill="{NAVY_D}"/><path d="M310 342L334 372L298 520L320 410Q330 384 322 360Z" fill="{NAVY_D}"/>')
    s.append(f'<path d="M262 520L280 600L298 520" fill="{NAVY}"/><circle cx="280" cy="560" r="5" fill="#0f1d4a"/><circle cx="280" cy="610" r="5" fill="#0f1d4a"/>')
    s.append(f'<clipPath id="{p}sc"><path d="{body}"/></clipPath><g clip-path="url(#{p}sc)">'
             f'<ellipse cx="170" cy="470" rx="34" ry="130" fill="{NAVY_L}" opacity=".35" filter="url(#{p}b14)"/>'
             f'<ellipse cx="410" cy="480" rx="36" ry="140" fill="#000" opacity=".28" filter="url(#{p}b14)"/>'
             f'<path d="M226 372L262 520" stroke="{NAVY_L}" stroke-width="3" opacity=".7"/><path d="M334 372L298 520" stroke="#0b1433" stroke-width="4" opacity=".6"/>'
             f'<ellipse cx="280" cy="350" rx="44" ry="10" fill="#000" opacity=".25" filter="url(#{p}b3)"/></g>')
    s.append(f'<rect x="338" y="420" width="44" height="28" rx="4" fill="#fff"/><rect x="338" y="420" width="44" height="8" rx="3" fill="#0284c7"/>')
    return ''.join(s)

def t_female_hair_back(p, c):
    return (f'<circle cx="280" cy="104" r="40" fill="url(#{p}hr)"/><path d="M252 92Q280 78 308 92" fill="none" stroke="{c["hl"]}" stroke-width="3" opacity=".6"/>'
            f'<path d="M244 108Q280 124 316 108" fill="none" stroke="#1f2937" stroke-width="4" opacity=".5"/>'
            + ''.join(f'<path d="M{252+i*7} {80+i}q{14} 18 {6} 40" fill="none" stroke="{c["hl"]}" stroke-width="1.3" opacity=".4"/>' for i in range(7)) +

            f'<ellipse cx="280" cy="200" rx="86" ry="100" fill="url(#{p}hr)"/>')

def t_female_hair_front(p, c):
    return (f'<path d="M280 112C238 112 204 140 202 212C214 174 242 152 280 146Z" fill="url(#{p}hr)"/>'
            f'<path d="M280 112C322 112 356 140 358 212C346 174 318 152 280 146Z" fill="url(#{p}hr)"/>'
            f'<path d="M262 120C236 130 216 156 208 192M300 120C326 130 346 156 352 192M270 118C250 128 234 146 224 170" fill="none" stroke="{c["hl"]}" stroke-width="2.4" opacity=".55"/>'
            + ''.join(f'<path d="M{278-i*5} {114+i*1.5}C{250-i*6} {120+i*3} {222-i*3} {146+i*4} {210+i*0.5} {196-i*2}" fill="none" stroke="{c["hl"]}" stroke-width="1.2" opacity="{.25 + (i%3)*.12:.2f}"/>' for i in range(9))
            + ''.join(f'<path d="M{282+i*5} {114+i*1.5}C{310+i*6} {120+i*3} {338+i*3} {146+i*4} {350-i*0.5} {196-i*2}" fill="none" stroke="{c["hl"]}" stroke-width="1.2" opacity="{.2 + (i%3)*.1:.2f}"/>' for i in range(9)) +
            f'<ellipse cx="248" cy="132" rx="26" ry="10" fill="#fff" opacity=".18" filter="url(#{p}b3)" transform="rotate(-25 248 132)"/>'
            f'<path d="M280 112L280 146" stroke="{c["sk"][1]}" stroke-width="2.2" opacity=".7"/>'
            f'<circle cx="202" cy="244" r="4" fill="#e5e7eb"/><circle cx="358" cy="244" r="4" fill="#e5e7eb"/>')

# ---------------------------------------------------------------- শিক্ষক (ব্লেজার)
def t_male_body(p, c, pose):
    s = []
    s.append(f'<path d="M248 344Q196 350 156 372Q124 390 120 440L110 640H450L440 440Q436 390 404 372Q364 350 312 344Z" fill="{NAVY}"/>')
    s.append(f'<path d="M248 344L280 420L312 344Z" fill="#f4f6ef"/>'
             f'<path d="M272 362L288 362L292 376L284 470L280 482L276 470L268 376Z" fill="#60a5fa"/><path d="M272 362L288 362L285 374L275 374Z" fill="#2563eb"/>'
             f'<path d="M270 392L290 380M269 414L291 402M268 436L290 424M270 458L286 448" stroke="#1d4ed8" stroke-width="3" opacity=".6"/>'
             f'<path d="M248 344L266 366L260 344ZM312 344L294 366L300 344Z" fill="#e7eadf"/>')
    s.append(f'<path d="M248 344L236 372L280 488L224 404Q214 380 228 360Z" fill="{NAVY_D}"/><path d="M312 344L324 372L280 488L336 404Q346 380 332 360Z" fill="{NAVY_D}"/>')
    s.append(f'<path d="M110 640L120 440Q124 390 156 372L248 344L280 488L312 344L404 372Q436 390 440 440L450 640" fill="url(#{p}sh)"/>')
    s.append(f'<path d="M236 372L280 488" stroke="{NAVY_L}" stroke-width="4" opacity=".6"/><path d="M324 372L280 488" stroke="#0b1433" stroke-width="5" opacity=".5"/>'
             f'<clipPath id="{p}bc"><path d="M248 344Q196 350 156 372Q124 390 120 440L110 640H450L440 440Q436 390 404 372Q364 350 312 344Z"/></clipPath>'
             f'<g clip-path="url(#{p}bc)"><ellipse cx="180" cy="460" rx="34" ry="120" fill="{NAVY_L}" opacity=".35" filter="url(#{p}b14)"/>'
             f'<ellipse cx="420" cy="470" rx="34" ry="130" fill="#000" opacity=".22" filter="url(#{p}b14)"/>'
             f'<ellipse cx="280" cy="350" rx="40" ry="10" fill="#000" opacity=".3" filter="url(#{p}b3)"/></g>')
    s.append(f'<path d="M334 432l14-10 10 12 8-8v8h-32z" fill="#fff"/><path d="M332 440h40" stroke="#172554" stroke-width="3"/><circle cx="280" cy="560" r="5" fill="#0f1d4a"/><circle cx="280" cy="606" r="5" fill="#0f1d4a"/>')
    return ''.join(s)

def t_male_hair(p, c):
    return (f'<path d="M200 214C196 150 226 108 282 106C334 104 366 146 362 214C356 186 346 166 332 156C300 168 252 166 222 152C210 170 204 190 200 214Z" fill="url(#{p}hr)"/>'
            f'<path d="M226 150C252 132 300 130 336 152" fill="none" stroke="{c["hl"]}" stroke-width="2.4" opacity=".5"/>'
            f'<path d="M248 120C276 112 312 116 336 132" fill="none" stroke="#000" stroke-width="2" opacity=".25"/>'
            + ''.join(f'<path d="M{228+i*9} {148-i*0.8}q{6} -14 {16} -20" fill="none" stroke="{c["hl"]}" stroke-width="1.2" opacity=".3"/>' for i in range(10)) +
            f'<ellipse cx="290" cy="124" rx="34" ry="9" fill="#fff" opacity=".12" filter="url(#{p}b3)"/>'
            f'<path d="M203 200Q206 214 206 226M357 200Q354 214 354 226" stroke="#8a7a6e" stroke-width="5" opacity=".7"/>')

def podium(p):
    return (f'<path d="M92 640H468L458 820H102Z" fill="url(#{p}pd)"/>'
            f'<rect x="76" y="624" width="408" height="24" rx="7" fill="url(#{p}wd)"/><rect x="76" y="624" width="408" height="6" rx="3" fill="#fff" opacity=".25"/>'
            f'<rect x="96" y="660" width="368" height="5" fill="#ca8a04" opacity=".85"/>'
            f'<circle cx="280" cy="736" r="34" fill="none" stroke="#f1d27a" stroke-width="5"/><path d="M262 744a18 18 0 0 1 36 0" fill="none" stroke="#f1d27a" stroke-width="5"/>'
            f'<rect x="257" y="740" width="9" height="15" rx="3" fill="#f1d27a"/><rect x="294" y="740" width="9" height="15" rx="3" fill="#f1d27a"/>')

def teacher(kind, pose='rest', m=0, blink=0):
    key = 't_' + kind; c = PEOPLE[key]; p = key[0] + kind[0]; male = kind == 'male'
    sleeve = NAVY
    s = [defs(p, c)]
    if not male: s.append(t_female_hair_back(p, c))
    s.append(neck(p, c, male))
    s.append(t_male_body(p, c, pose) if male else t_female_body(p, c, pose))
    sl = 0.98
    # বাঁ হাত (দর্শকের বাঁ) — point-এ লাঠি দিয়ে বাঁয়ে দেখায়
    if pose == 'point':
        s.append(arm(p, c, ((166, 396), (104, 452), (66, 392)), sleeve, sl))
        s.append(f'<path d="M64 388L10 300" stroke="#6b4423" stroke-width="6" stroke-linecap="round"/><circle cx="10" cy="300" r="5" fill="#e0b23c"/>')
        s.append(hand(p, c, 64, 390, fist=True))
    else:
        s.append(arm(p, c, ((166, 396), (138, 520), (196, 628)), sleeve, sl))
    if pose == 'wave':
        s.append(arm(p, c, ((394, 396), (450, 452), (468, 352)), sleeve, sl))
        s.append(hand(p, c, 470, 340, open_=True, flip=True))
    else:
        s.append(arm(p, c, ((394, 396), (422, 520), (364, 628)), sleeve, sl))
    s.append(face(p, c, m, blink, male))
    s.append(t_male_hair(p, c) if male else t_female_hair_front(p, c))
    s.append(podium(p))
    if pose != 'point': s.append(hand(p, c, 200, 630))
    if pose != 'wave': s.append(hand(p, c, 360, 630, flip=True))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="{VW}" height="{VH}">{"".join(s)}</svg>'

# ---------------------------------------------------------------- শিক্ষার্থী (ডেস্কে)
def s_hair_back(p, c, kind):
    if kind == 'female':
        return (f'<ellipse cx="280" cy="198" rx="84" ry="98" fill="url(#{p}hr)"/>'
                f'<path d="M340 150Q400 190 384 300Q376 360 348 392Q366 320 352 250Z" fill="url(#{p}hr)"/>')
    return ''

def s_hair_front(p, c, kind):
    if kind == 'female':
        return (f'<path d="M280 112C230 110 200 146 202 214C212 176 236 150 270 140C292 150 330 160 358 212C360 150 326 112 280 112Z" fill="url(#{p}hr)"/>'
                f'<path d="M270 120C240 130 218 154 210 190M286 128C310 140 336 158 348 188" fill="none" stroke="{c["hl"]}" stroke-width="2.4" opacity=".6"/>'
                f'<path d="M344 146Q352 140 362 150" stroke="#be185d" stroke-width="7" stroke-linecap="round"/>'
                f'<circle cx="202" cy="252" r="3.5" fill="#f1c24b"/><circle cx="358" cy="252" r="3.5" fill="#f1c24b"/>')
    return (f'<path d="M202 212C194 146 228 104 284 104C338 104 368 146 358 212C352 184 342 166 326 156C318 168 300 172 288 162C276 174 252 176 238 162C220 172 208 190 202 212Z" fill="url(#{p}hr)"/>'
            f'<path d="M236 126C258 114 300 112 330 128M228 142C250 124 290 120 320 134" fill="none" stroke="{c["hl"]}" stroke-width="2.6" opacity=".6"/>')

def s_body(p, c, kind):
    if kind == 'female':
        top, top_d = '#c2185b', '#8e1043'
        s = (f'<path d="M254 344Q208 350 172 372Q144 390 140 440L132 660H428L420 440Q416 390 388 372Q352 350 306 344Z" fill="{top}"/>'
             f'<path d="M254 344Q280 400 306 344Z" fill="url(#{p}nk)"/><path d="M252 343Q280 404 308 343" fill="none" stroke="#f1c24b" stroke-width="4"/>'
             f'<path d="M300 352Q360 420 300 660H250Q330 440 296 352Z" fill="#f59fbf" opacity=".9"/>'
             f'<path d="M140 440L132 660H428L420 440" fill="url(#{p}sh)"/>')
    else:
        top, top_d = '#d2a33a', '#9b7420'
        s = (f'<path d="M250 344Q202 350 166 372Q138 390 134 440L126 660H434L426 440Q422 390 394 372Q358 350 310 344Z" fill="{top}"/>'
             f'<path d="M250 344L280 398L310 344Z" fill="url(#{p}nk)"/>'
             f'<path d="M250 342L232 370L272 386L280 398ZM310 342L328 370L288 386L280 398Z" fill="{top_d}"/>'
             f'<path d="M280 398V470" stroke="{top_d}" stroke-width="3"/><circle cx="280" cy="420" r="3.5" fill="#fff"/><circle cx="280" cy="448" r="3.5" fill="#fff"/>'
             f'<path d="M134 440L126 660H434L426 440" fill="url(#{p}sh)"/>')
    s += (f'<path d="M256 350L276 470M304 350L284 470" stroke="#15803d" stroke-width="5"/>'
          f'<rect x="254" y="470" width="52" height="66" rx="7" fill="#fff" stroke="#15803d" stroke-width="3"/><rect x="254" y="470" width="52" height="15" rx="5" fill="#15803d"/>'
          f'<circle cx="280" cy="502" r="9" fill="{top}"/><path d="M264 524h32" stroke="#9fb38c" stroke-width="3"/>')
    return s, top

def desk(p):
    return (f'<rect x="20" y="640" width="520" height="28" rx="8" fill="url(#{p}wd)"/><rect x="20" y="640" width="520" height="6" rx="3" fill="#fff" opacity=".28"/>'
            f'<path d="M34 668H526L520 820H40Z" fill="#6e4722"/><path d="M34 668H526L520 820H40Z" fill="url(#{p}sh)"/>'
            f'<path d="M58 538L246 538L252 644L52 644Z" fill="#c9ced3"/><path d="M58 538L246 538L252 644L52 644Z" fill="url(#{p}sh)"/>'
            f'<circle cx="152" cy="590" r="16" fill="#e5e7eb"/><path d="M143 594a9 9 0 0 1 18 0" fill="none" stroke="#9ca3af" stroke-width="3"/>'
            f'<rect x="40" y="640" width="226" height="8" rx="3" fill="#8b9096"/>'
            f'<path d="M334 616L460 610L466 642L340 646Z" fill="#fff" stroke="#d6dccb" stroke-width="2"/><path d="M348 624L446 620M350 632L420 629" stroke="#9fb38c" stroke-width="3"/>'
            f'<path d="M452 600L470 646" stroke="#1e3a8a" stroke-width="5" stroke-linecap="round"/>')

def student(kind, pose='rest', m=0, blink=0):
    key = 's_' + kind; c = PEOPLE[key]; p = 's' + kind[0]
    s = [defs(p, c), s_hair_back(p, c, kind), neck(p, c, kind == 'male')]
    body, top = s_body(p, c, kind); s.append(body)
    s.append(arm(p, c, ((180, 394), (156, 520), (206, 630)), top, 0.5 if kind == 'female' else 0.42))
    if pose == 'raise':
        s.append(arm(p, c, ((380, 394), (444, 410), (462, 300)), top, 0.5 if kind == 'female' else 0.42))
    else:
        s.append(arm(p, c, ((380, 394), (404, 520), (354, 630)), top, 0.5 if kind == 'female' else 0.42))
    s.append(face(p, c, m, blink, kind == 'male', young=True))
    s.append(s_hair_front(p, c, kind))
    if pose == 'raise': s.append(hand(p, c, 464, 288, open_=True, flip=True))
    s.append(desk(p))
    s.append(hand(p, c, 210, 640))
    if pose != 'raise': s.append(hand(p, c, 350, 640, flip=True))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="{VW}" height="{VH}">{"".join(s)}</svg>'

def sheet_html(kind):
    cells = ''.join(f'<div style="width:{VW}px;height:{VH}px">{teacher(kind, p, m, b)}</div>' for p, m, b in STATES)
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{margin:0;padding:0}}html,body{{background:transparent}}'
            f'body{{display:grid;grid-template-columns:repeat(6,{VW}px);width:{VW*6}px}}</style></head><body>{cells}</body></html>')

def student_sheet_html(kind):
    cells = ''.join(f'<div style="width:{VW}px;height:{VH}px">{student(kind, p, m, b)}</div>' for p, m, b in S_STATES)
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{margin:0;padding:0}}html,body{{background:transparent}}'
            f'body{{display:grid;grid-template-columns:repeat(6,{VW}px);width:{VW*6}px}}</style></head><body>{cells}</body></html>')
